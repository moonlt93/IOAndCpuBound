from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from queue import Empty, LifoQueue
from threading import Lock
from typing import Generic, TypeVar

T = TypeVar("T")


class SimpleConnectionPool(Generic[T]):
    def __init__(
        self,
        create_connection: Callable[[], T],
        *,
        max_size: int,
        close_connection: Callable[[T], None] | None = None,
    ) -> None:
        self._create_connection = create_connection
        self._max_size = max_size
        self._close_connection = close_connection or (lambda connection: connection.close())
        self._available: LifoQueue[T] = LifoQueue(maxsize=max_size)
        self._lock = Lock()
        self._created = 0
        self._closed = False
        self._connections: list[T] = []

    @contextmanager
    def connection(self) -> Iterator[T]:
        connection = self._acquire()
        try:
            yield connection
        finally:
            self._release(connection)

    def _acquire(self) -> T:
        try:
            return self._available.get_nowait()
        except Empty:
            pass

        with self._lock:
            if self._closed:
                raise RuntimeError("connection pool is closed")
            if self._created < self._max_size:
                connection = self._create_connection()
                self._created += 1
                self._connections.append(connection)
                return connection

        return self._available.get()

    def _release(self, connection: T) -> None:
        with self._lock:
            closed = self._closed

        if closed:
            self._close_connection(connection)
            return

        self._available.put(connection)

    def close(self) -> None:
        with self._lock:
            if self._closed:
                return
            self._closed = True
            connections = list(self._connections)
            self._connections.clear()

        for connection in connections:
            self._close_connection(connection)
