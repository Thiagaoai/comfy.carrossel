# Bot de Carrossel com IA

Sistema conversacional no Telegram para gerar, aprovar e publicar carrosséis de imagens geradas por IA em múltiplas redes sociais.

> **Status:** 🟡 Em desenvolvimento — Fase 1 de 5

## Visão em 30 segundos

Você manda no Telegram: *"gera 5 imagens de café coado em estilo editorial"*.
O bot gera, manda no álbum, você aprova as que gostou, dá legenda, escolhe as redes. Ele publica.

Por baixo: **Hermes Agent** (Nous Research) orquestrando **Claude Sonnet 4.6**, com ferramentas MCP que chamam **fal.ai** pra gerar imagens, **Cloudflare R2** pra armazenar, e **postforme.dev** pra publicar em Instagram, Threads, TikTok e outras.

## Arquitetura resumida

```
Telegram → Hermes Agent (VPS) → Claude Sonnet 4.6
                │
                ├── mcp_imagens   → fal.ai → R2
                ├── mcp_postagem  → postforme.dev
                └── mcp_jobs      → SQLite
```

Detalhes completos em [`docs/SDD.md`](docs/SDD.md).

## Começar por aqui

- **Quer entender o produto?** Leia [`docs/PRD.md`](docs/PRD.md)
- **Quer entender a arquitetura?** Leia [`docs/SDD.md`](docs/SDD.md)
- **Vai fazer setup do VPS?** Siga [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)
- **Vai programar no projeto?** Leia [`docs/CONTEXT.md`](docs/CONTEXT.md) e [`CLAUDE.md`](CLAUDE.md)
- **Deu erro em algo?** Consulte [`docs/TROUBLESHOOTING.md`](docs/TROUBLESHOOTING.md)

## Estrutura

```
bot-carrossel/
├── README.md                     # este arquivo
├── CLAUDE.md                     # instruções pra assistentes IA
├── .env.example                  # variáveis de ambiente esperadas
├── .gitignore
├── docs/                         # documentação completa
│   ├── PRD.md
│   ├── SDD.md
│   ├── CONTEXT.md
│   ├── TOOLS.md
│   ├── DEPLOYMENT.md
│   ├── TROUBLESHOOTING.md
│   └── DECISIONS.md
├── hermes/                       # configuração do agente
│   ├── config.toml.example
│   └── system_prompt.md
├── mcp_imagens/                  # MCP de geração
│   ├── src/
│   ├── pyproject.toml
│   └── .env.example
├── mcp_postagem/                 # MCP de publicação
│   ├── src/
│   ├── pyproject.toml
│   └── .env.example
├── mcp_jobs/                     # MCP de histórico
│   ├── src/
│   ├── pyproject.toml
│   └── .env.example
├── scripts/                      # scripts operacionais
│   ├── setup_vps.sh
│   ├── backup_db.sh
│   └── init_db.sql
├── tests/                        # testes integrados
└── data/                         # SQLite (gitignored)
```

## Stack

| Camada | Tecnologia |
|--------|------------|
| Agente | Hermes Agent + Claude Sonnet 4.6 |
| Interface | Telegram (gateway nativo do Hermes) |
| Geração | fal.ai (Flux Dev) |
| Storage | Cloudflare R2 |
| Publicação | postforme.dev |
| Banco | SQLite |
| Proxy | Caddy (HTTPS automático) |
| VPS | Hostinger KVM, Ubuntu 22.04+ |

## Licença

Uso pessoal. Sem licença pública definida.

## Autor

Este projeto foi planejado e está sendo implementado com apoio de IA assistente.
Se você é uma IA assistente lendo este README pela primeira vez, vá direto para [`CLAUDE.md`](CLAUDE.md).
