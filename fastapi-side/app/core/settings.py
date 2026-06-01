from __future__ import annotations

from dataclasses import dataclass
import os
from urllib.parse import quote_plus


@dataclass(frozen=True)
class Settings:
    default_n: int = int(os.getenv("CPU_BENCHMARK_DEFAULT_N", "3000000"))
    default_chunks: int = int(os.getenv("CPU_BENCHMARK_DEFAULT_CHUNKS", "8"))
    process_pool_workers: int = int(
        os.getenv("CPU_BENCHMARK_PROCESS_WORKERS", str(os.cpu_count() or 1))
    )
    mysql_pool_size: int = int(os.getenv("MYSQL_POOL_SIZE", "10"))
    mysql_max_overflow: int = int(os.getenv("MYSQL_MAX_OVERFLOW", "10"))
    mysql_host: str = os.getenv("MYSQL_HOST", "localhost")
    mysql_port: int = int(os.getenv("MYSQL_PORT", "3306"))
    mysql_user: str = os.getenv("MYSQL_USER", "myuser")
    mysql_password: str = os.getenv("MYSQL_PASSWORD", "secret")
    mysql_db: str = os.getenv("MYSQL_DB", "mydatabase")
    postgres_pool_size: int = int(os.getenv("POSTGRES_POOL_SIZE", "10"))
    postgres_max_overflow: int = int(os.getenv("POSTGRES_MAX_OVERFLOW", "10"))
    postgres_host: str = os.getenv("POSTGRES_HOST", "localhost")
    postgres_port: int = int(os.getenv("POSTGRES_PORT", "5432"))
    postgres_user: str = os.getenv("POSTGRES_USER", "myuser")
    postgres_password: str = os.getenv("POSTGRES_PASSWORD", "secret")
    postgres_db: str = os.getenv("POSTGRES_DB", "mydatabase")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    redis_max_connections: int = int(os.getenv("REDIS_MAX_CONNECTIONS", "50"))
    redis_host: str = os.getenv("REDIS_HOST", "localhost")
    redis_port: int = int(os.getenv("REDIS_PORT", "6379"))
    redis_db: int = int(os.getenv("REDIS_DB", "0"))

    @property
    def mysql_url(self) -> str:
        return os.getenv(
            "MYSQL_URL",
            "mysql+asyncmy://"
            f"{quote_plus(self.mysql_user)}:{quote_plus(self.mysql_password)}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}",
        )

    @property
    def postgres_url(self) -> str:
        return os.getenv(
            "POSTGRES_URL",
            "postgresql+psycopg://"
            f"{quote_plus(self.postgres_user)}:{quote_plus(self.postgres_password)}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}",
        )


def get_settings() -> Settings:
    return Settings()
