"""Async SQLite access layer for the imagens MCP server.

Uses aiosqlite with WAL mode and busy_timeout to support concurrent reads.
Each query opens its own connection — do not share connections across tasks.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

import aiosqlite

from src.config import settings


@asynccontextmanager
async def get_connection() -> AsyncIterator[aiosqlite.Connection]:
    """Yield a configured SQLite connection as a context manager.

    Enables WAL mode, sets a busy timeout and configures row_factory to return
    dict-like rows for ergonomics.
    """
    async with aiosqlite.connect(settings.sqlite_path) as conn:
        await conn.execute("PRAGMA journal_mode=WAL")
        await conn.execute("PRAGMA busy_timeout=5000")
        await conn.execute("PRAGMA foreign_keys=ON")
        conn.row_factory = aiosqlite.Row
        yield conn


# TODO: Implementar na Fase 2
# - async def create_job(user_id, prompt, count, ...) -> str  (returns job_id)
# - async def update_job_status(job_id, status, error=None) -> None
# - async def attach_images(job_id, images: list[ImageRecord]) -> None
# - async def get_job(job_id) -> JobRecord | None
# - async def list_jobs_by_user(user_id, limit, approved_only) -> list[JobRecord]
