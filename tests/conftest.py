"""Fixtures compartilhadas para os testes do bot-carrossel.

Usa respx para mockar HTTP (fal.ai, postforme.dev) e moto para R2.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture
def tmp_db_path() -> Iterator[Path]:
    """Cria um SQLite temporário com o schema do projeto."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = Path(f.name)

    # Popula schema
    import sqlite3
    schema = (Path(__file__).parent.parent / "scripts" / "init_db.sql").read_text()
    conn = sqlite3.connect(path)
    conn.executescript(schema)
    conn.commit()
    conn.close()

    yield path

    path.unlink(missing_ok=True)


@pytest.fixture(autouse=True)
def mock_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Define env vars seguras pra testes não vazarem chaves reais."""
    fake_vars = {
        "ANTHROPIC_API_KEY": "test-anthropic",
        "FAL_KEY": "test-fal",
        "POSTFORME_API_KEY": "test-postforme",
        "POSTFORME_WEBHOOK_SECRET": "test-webhook-secret",
        "R2_ACCOUNT_ID": "test-acc",
        "R2_ACCESS_KEY_ID": "test-key",
        "R2_SECRET_ACCESS_KEY": "test-secret",
        "R2_BUCKET": "test-bucket",
        "R2_ENDPOINT": "https://test.r2.cloudflarestorage.com",
        "R2_PUBLIC_URL": "https://pub-test.r2.dev",
        "TELEGRAM_BOT_TOKEN": "test:token",
    }
    for k, v in fake_vars.items():
        monkeypatch.setenv(k, v)
