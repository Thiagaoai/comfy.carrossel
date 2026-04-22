# SDD — Software Design Document

Este documento existe em formato Word completo em [`SDD.docx`](SDD.docx).

## Resumo

Arquitetura orientada a agente (Hermes) com ferramentas desacopladas via MCP.
Cada responsabilidade (geração, postagem, histórico) é um servidor MCP
independente em Python, executado como subprocess do Hermes via stdio.

## Componentes principais

- **Hermes Agent** (VPS) — orquestrador com Claude Sonnet 4.6
- **mcp_imagens** — geração via fal.ai + upload R2
- **mcp_postagem** — publicação via postforme.dev + webhook
- **mcp_jobs** — consulta de histórico no SQLite
- **Caddy** — HTTPS automático para o endpoint de webhook
- **SQLite** — persistência de jobs, imagens, publicações

Ver `SDD.docx` para diagramas, schema completo, fluxos de dados detalhados,
decisões técnicas (ADRs) e riscos técnicos.

Para o registro vivo de decisões arquiteturais, ver [DECISIONS.md](DECISIONS.md).
