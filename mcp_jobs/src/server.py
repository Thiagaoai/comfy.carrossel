"""FastMCP server for job history queries (read-only side)."""

from __future__ import annotations

import structlog
from fastmcp import FastMCP

logger = structlog.get_logger(__name__)
mcp = FastMCP("jobs")


@mcp.tool()
async def buscar_prompts(texto: str, limite: int = 5) -> list[dict]:
    """Busca jobs anteriores por texto no prompt.

    Use quando o usuário quiser encontrar um job passado por palavras-chave
    (ex.: "aquele prompt de café", "meus posts sobre viagem").
    """
    # TODO: Fase 3
    raise NotImplementedError("Implementar na Fase 3")


@mcp.tool()
async def marcar_aprovadas(job_id: str, indices: list[int]) -> dict:
    """Marca imagens aprovadas de um job.

    Use quando o usuário disser quais imagens aprovar (ex.: "aprovo 1 e 3").
    Os índices são 1-based na fala do usuário; converta para 0-based
    antes de persistir.
    """
    # TODO: Fase 3
    raise NotImplementedError("Implementar na Fase 3")


@mcp.tool()
async def consultar_aprovacoes_pendentes() -> list[dict]:
    """Lista jobs aguardando aprovação do usuário atual."""
    # TODO: Fase 3
    raise NotImplementedError("Implementar na Fase 3")


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
