# CONTEXT.md — Contexto de desenvolvimento

Este documento descreve o **estado atual** do projeto e serve como onboarding
rápido para qualquer pessoa (ou IA) que vá trabalhar no código.

**Última atualização:** abril de 2026

## Estado atual

**Fase atual:** Fase 1 — Setup inicial do VPS e Hermes Agent
**Status:** Scaffolding criado, ainda sem código implementado
**Próximo marco:** Hermes respondendo no Telegram como assistente genérico

### O que já existe

- ✅ PRD completo (`docs/PRD.md`)
- ✅ SDD completo (`docs/SDD.md`)
- ✅ Estrutura de pastas do projeto
- ✅ Documentação (todos os `.md`)
- ✅ Templates de configuração (`pyproject.toml`, `.env.example`)
- ✅ Scripts de setup (esqueleto)

### O que ainda não existe

- ❌ Código Python em `mcp_imagens/src/` (apenas placeholders)
- ❌ Código Python em `mcp_postagem/src/` (apenas placeholders)
- ❌ Código Python em `mcp_jobs/src/` (apenas placeholders)
- ❌ VPS configurado
- ❌ Hermes Agent instalado
- ❌ Bot do Telegram criado
- ❌ Integrações testadas

## Como o projeto é organizado

### Monorepo

Todos os componentes vivem neste único repositório. Decisão tomada porque:

1. Projeto pessoal, solo — overhead de múltiplos repos não se paga
2. Mudanças frequentemente afetam mais de um MCP ao mesmo tempo
3. Deploy é copiar tudo pro VPS de uma vez

Se um dia o projeto crescer para equipe, pode-se separar em repos — mas hoje
essa separação seria premature optimization.

### Componentes independentes

Apesar de viver no mesmo repo, cada componente é **autônomo**:

- Cada MCP tem seu próprio `pyproject.toml`
- Cada MCP tem seu próprio `.venv` criado com `uv venv`
- Cada MCP tem seu próprio `.env`
- MCPs conversam **apenas pelo SQLite** e via stdio do Hermes

Nenhum MCP importa de outro MCP. Compartilhar código entre eles só via
biblioteca publicada (não faremos isso tão cedo).

## Fluxo de desenvolvimento típico

### Setup local do ambiente

```bash
# clonar
git clone <repo-url>
cd bot-carrossel

# instalar uv (se não tiver)
curl -LsSf https://astral.sh/uv/install.sh | sh

# para cada MCP que for mexer
cd mcp_imagens
cp .env.example .env
# editar .env com suas chaves locais (se for rodar)
uv venv
uv sync
```

### Rodando localmente (só para testar)

Os MCPs são projetados para serem iniciados pelo Hermes Agent via stdio. Para
teste isolado, você pode rodar manualmente:

```bash
cd mcp_imagens
uv run python -m src.server
```

Ele fica escutando stdin por mensagens MCP (formato JSON-RPC). Para testar,
use `mcp-inspector` da Anthropic:

```bash
npx @modelcontextprotocol/inspector uv run python -m src.server
```

Abre uma UI web que permite chamar as tools manualmente.

### Rodando testes

```bash
cd mcp_imagens
uv run pytest
```

Testes não devem precisar de chaves reais — tudo é mockado com `respx` e `moto`.

## Convenções

### Naming

- Arquivos Python: `snake_case.py`
- Classes: `PascalCase`
- Funções, variáveis: `snake_case`
- Constantes: `UPPER_SNAKE_CASE`
- Tools MCP: `snake_case` em português (`gerar_imagens`, `postar`, `buscar_prompts`)
- Nomes de tabelas SQLite: `snake_case`, plural (`jobs`, `images`, `publications`)

### Estrutura de módulo MCP

Todo MCP segue esta estrutura:

```
mcp_<nome>/
├── pyproject.toml
├── .env.example
├── .env                    # gitignored
├── README.md               # específico deste MCP
└── src/
    ├── __init__.py
    ├── server.py           # entrypoint FastMCP
    ├── config.py           # carrega .env, expõe Settings
    ├── db.py               # acesso SQLite (apenas para MCPs que precisam)
    ├── clients/            # wrappers de APIs externas
    │   └── __init__.py
    ├── tools/              # uma função por tool MCP
    │   └── __init__.py
    └── models.py           # Pydantic models
```

### Imports

```python
# padrão: stdlib → third-party → local
import json
import logging
from pathlib import Path

import httpx
from pydantic import BaseModel

from src.config import settings
from src.db import get_connection
```

### Docstrings

Estilo Google, em português para tools (porque o LLM lê), em inglês para o resto:

```python
@mcp.tool()
async def gerar_imagens(prompt: str, count: int = 3) -> list[str]:
    """Gera imagens a partir de um prompt usando fal.ai Flux Dev.

    Args:
        prompt: Descrição em linguagem natural do que gerar.
        count: Quantidade de imagens (1 a 10). Padrão 3.

    Returns:
        Lista de URLs públicas das imagens geradas.

    Raises:
        ToolError: Se a geração falhar ou prompt for inválido.
    """
```

## Dependências chave e por quê

| Pacote | Uso | Por quê ele |
|--------|-----|-------------|
| `fastmcp` | Servidor MCP | Menor boilerplate que SDK oficial |
| `fal-client` | Cliente fal.ai | Oficial, async-friendly |
| `boto3` | Cliente R2 | Padrão S3-compatible |
| `httpx` | HTTP async | Melhor que requests para async |
| `pydantic` | Validação | De facto standard |
| `python-dotenv` | Carregar .env | Simples e conhecido |
| `aiosqlite` | SQLite async | Não bloqueia o event loop |

Evite adicionar dependências sem conversa prévia. Cada dep é uma dívida.

## O que esperar em cada fase

### Fase 1 — VPS + Hermes (atual)

**Deliverable:** bot responde no Telegram como assistente genérico (sem ferramentas).

Nesta fase NÃO mexa em `mcp_*`. Só em `hermes/` e `scripts/`.

### Fase 2 — MCP de imagens

**Deliverable:** usuário pede imagem, recebe imagem.

Trabalho em `mcp_imagens/` e `data/init.sql` (criar tabela `jobs` e `images`).

### Fase 3 — Storage R2 + aprovação

**Deliverable:** imagens persistidas com URL pública, fluxo de aprovação.

Completa `mcp_imagens/`, cria `mcp_jobs/`.

### Fase 4 — Publicação via postforme.dev

**Deliverable:** post publicado em pelo menos 1 rede social.

Trabalho em `mcp_postagem/` e configuração do Caddy.

### Fase 5 — Polimento

**Deliverable:** sistema robusto em uso diário.

Adiciona testes, melhora logging, trata edge cases.

## Critério de "fase concluída"

Uma fase só é considerada concluída quando:

1. Todos os critérios de aceitação da fase estão verdes (ver SDD §13)
2. Documentação foi atualizada (este CONTEXT.md, TOOLS.md se aplicável)
3. Há pelo menos um teste automatizado cobrindo o caminho feliz
4. Código rodou em produção (VPS) por pelo menos 48h sem intervenção

Não avance para próxima fase antes disso.

## Perguntas frequentes

**Posso usar async em tudo?**
Sim. Toda tool MCP é async. Toda chamada a API externa deve ser async.

**Posso adicionar um serviço (Redis, Postgres, etc.)?**
Não sem discussão. SQLite + filesystem resolvem 100% do escopo atual.

**Posso reescrever algo que já existe "porque ficou melhor"?**
Só se houver bug real ou degradação mensurável de performance. Se é questão
de estilo, abra issue e discuta primeiro.

**Onde ficam os logs em produção?**
`~/bot-carrossel/logs/<componente>.log`, rotacionados por tamanho (10MB, 5 files).

**Onde fica o banco em produção?**
`~/bot-carrossel/data/data.db`, com backup diário em R2 via cron.
