"""FastMCP server for multi-platform posting via postforme.dev.

Also hosts the FastAPI webhook endpoint that receives publish confirmations.
"""

from __future__ import annotations

import structlog
from fastmcp import FastMCP
from pydantic import BaseModel

logger = structlog.get_logger(__name__)
mcp = FastMCP("postagem")


class ContaSocial(BaseModel):
    id: str
    plataforma: str
    username: str
    connected: bool


class PublicacaoResult(BaseModel):
    publication_id: str
    postforme_id: str
    status: str


@mcp.tool()
async def listar_contas_sociais() -> list[ContaSocial]:
    """Lista contas de redes sociais conectadas ao sistema.

    Use para descobrir em quais plataformas é possível publicar agora.
    Cacheado internamente por 5 minutos.
    """
    # TODO: Fase 4 — GET https://api.postforme.dev/social-accounts
    raise NotImplementedError("Implementar na Fase 4")


@mcp.tool()
async def postar(
    job_id: str,
    indices_aprovados: list[int],
    caption: str,
    plataformas: list[str],
) -> PublicacaoResult:
    """Publica as imagens aprovadas do job nas plataformas escolhidas.

    ATENÇÃO: Ação irreversível. Confirme explicitamente com o usuário antes.

    Args:
        job_id: ID do job de geração contendo as imagens.
        indices_aprovados: Índices 0-based das imagens a publicar.
        caption: Legenda do post (aplicada a todas as plataformas).
        plataformas: Lista como ["instagram", "threads", "tiktok"].

    Returns:
        PublicacaoResult com IDs para rastreamento.
    """
    # TODO: Fase 4
    raise NotImplementedError("Implementar na Fase 4")


@mcp.tool()
async def status_postagem(publication_id: str) -> dict:
    """Consulta o status atual de uma publicação."""
    # TODO: Fase 4
    raise NotImplementedError("Implementar na Fase 4")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
