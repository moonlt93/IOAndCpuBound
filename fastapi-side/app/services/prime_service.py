from __future__ import annotations


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2

    return True


def count_primes(start: int, end: int) -> int:
    count = 0

    for n in range(start, end + 1):
        if is_prime(n):
            count += 1

    return count


def build_ranges(n: int, chunks: int) -> list[tuple[int, int]]:
    chunk_size = n // chunks
    ranges: list[tuple[int, int]] = []

    for index in range(chunks):
        start = index * chunk_size + 1
        end = n if index == chunks - 1 else (index + 1) * chunk_size
        ranges.append((start, end))

    return ranges
