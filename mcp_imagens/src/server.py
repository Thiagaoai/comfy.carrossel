"""FastMCP server exposing image generation tools.

This server is started as a subprocess by the Hermes Agent via stdio.
Never print to stdout — use structlog (configured to go to stderr/file).

Tools exposed:
    - gerar_imagens: generate N images from a prompt via fal.ai
    - regenerar_job: regenerate a previous job with optional modifications
    - listar_jobs_recentes: list recent jobs for the current user

See docs/TOOLS.md for the full specification.
"""

from __future__ import annotations

import structlog
from fastmcp import FastMCP

from src.config import settings
from src.models import GerarImagensInput, GerarImagensResult, JobResumo

logger = structlog.get_logger(__name__)
mcp = FastMCP("imagens")


@mcp.tool()
async def gerar_imagens(
    prompt: str,
    count: int = 3,
    aspect_ratio: str = "1:1",
    estilo: str | None = None,
) -> GerarImagensResult:
    """Gera imagens a partir de um prompt usando fal.ai Flux Dev.

    Use quando o usuário pedir para criar, gerar, fazer ou produzir imagens.
    Retorna URLs públicas permanentes e um job_id para referência posterior.

    Args:
        prompt: Descrição em linguagem natural do que gerar. Pode ser em
            português ou inglês. Será traduzido internamente se necessário.
        count: Quantidade de imagens (1 a 10). Padrão 3.
        aspect_ratio: Proporção da imagem. Valores aceitos: "1:1" (quadrado),
            "16:9" (paisagem), "9:16" (retrato), "4:5" (Instagram padrão).
        estilo: Estilo visual opcional (ex.: "editorial", "cinematic", "filme").
            Quando fornecido, é incorporado ao prompt final.

    Returns:
        GerarImagensResult com job_id, lista de URLs e timestamp.

    Raises:
        ToolError: Se o prompt for inválido, se fal.ai falhar ou se o upload
            para R2 falhar.
    """
    # TODO: Implementar na Fase 2
    # 1. Validar input via GerarImagensInput
    # 2. Criar job no SQLite com status "processing"
    # 3. Montar prompt final (aplicar estilo se fornecido)
    # 4. Chamar fal.ai via fal_client.submit_async
    # 5. Aguardar resultado
    # 6. Baixar imagens e fazer upload pro R2
    # 7. Atualizar job com status "pending_approval" e URLs
    # 8. Retornar GerarImagensResult
    raise NotImplementedError("Implementar na Fase 2 do roadmap")


@mcp.tool()
async def regenerar_job(
    job_id: str,
    modificacao: str | None = None,
) -> GerarImagensResult:
    """Regenera um job de imagens com opção de modificação no prompt.

    Use quando o usuário quiser refazer imagens de um job anterior,
    opcionalmente ajustando o prompt (ex.: "mais escuro", "sem pessoas").

    Args:
        job_id: ID do job original a regenerar.
        modificacao: Texto em linguagem natural descrevendo o que mudar.
            Será concatenado ao prompt original.

    Returns:
        GerarImagensResult com novo job_id e novas URLs.

    Raises:
        ToolError: Se o job não existir ou pertencer a outro usuário.
    """
    # TODO: Implementar na Fase 2
    raise NotImplementedError("Implementar na Fase 2 do roadmap")


@mcp.tool()
async def listar_jobs_recentes(
    limite: int = 10,
    apenas_aprovados: bool = False,
) -> list[JobResumo]:
    """Lista jobs de geração recentes do usuário atual.

    Use quando o usuário perguntar sobre imagens geradas anteriormente,
    como "o que gerei hoje", "meus últimos jobs", "histórico de imagens".

    Args:
        limite: Máximo de jobs a retornar (padrão 10).
        apenas_aprovados: Se True, retorna apenas jobs com status "approved".

    Returns:
        Lista de JobResumo ordenada do mais recente ao mais antigo.
    """
    # TODO: Implementar na Fase 2
    raise NotImplementedError("Implementar na Fase 2 do roadmap")


def main() -> None:
    """Entry point — runs the MCP server on stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
