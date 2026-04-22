"""FastAPI webhook receiver for postforme.dev notifications.

Runs separately from the MCP stdio server on port 8001 (internal).
Caddy proxies /webhook/postforme to this port over HTTPS.
"""

from __future__ import annotations

import hmac
import hashlib

import structlog
from fastapi import FastAPI, HTTPException, Request

logger = structlog.get_logger(__name__)
app = FastAPI(title="bot-carrossel webhook receiver")


def validate_signature(payload: bytes, signature: str, secret: str) -> bool:
    """Validate HMAC-SHA256 signature from postforme webhook."""
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


@app.post("/webhook/postforme")
async def receive_postforme_webhook(request: Request) -> dict:
    """Receive publish confirmation from postforme.dev.

    Validates HMAC signature, updates publication status in SQLite,
    and notifies the user via Telegram.
    """
    # TODO: Fase 4
    # 1. Ler corpo e assinatura
    # 2. Validar HMAC
    # 3. Parsear payload
    # 4. UPDATE publications SET status = ...
    # 5. Enviar mensagem pro Telegram
    raise HTTPException(status_code=501, detail="Not implemented yet")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}
