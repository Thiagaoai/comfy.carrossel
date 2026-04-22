"""Pydantic models used across the imagens MCP server."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

AspectRatio = Literal["1:1", "16:9", "9:16", "4:5"]
JobStatus = Literal[
    "processing",
    "pending_approval",
    "approved",
    "rejected",
    "regenerated",
    "failed",
]


class GerarImagensInput(BaseModel):
    """Input validado para a tool gerar_imagens."""

    prompt: str = Field(..., min_length=3, max_length=2000)
    count: int = Field(default=3, ge=1, le=10)
    aspect_ratio: AspectRatio = "1:1"
    estilo: str | None = Field(default=None, max_length=200)


class GerarImagensResult(BaseModel):
    """Retorno da tool gerar_imagens."""

    job_id: str
    urls: list[str]
    created_at: datetime


class JobResumo(BaseModel):
    """Representação resumida de um job para listagens."""

    job_id: str
    prompt: str
    count: int
    status: JobStatus
    created_at: datetime
    preview_url: str | None = None
