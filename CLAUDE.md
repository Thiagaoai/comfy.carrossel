# CLAUDE.md — Instruções para assistentes de IA

Este arquivo é lido por Claude Code, Cursor, ou qualquer assistente de IA que
trabalhar neste repositório. Leia até o fim antes de fazer qualquer alteração.

## Sobre o projeto

Sistema conversacional no Telegram que gera carrosséis de imagens com IA,
permite aprovação humana via chat, e publica em múltiplas redes sociais.

**Stack principal:** Python 3.11+, Hermes Agent (Nous Research), FastMCP,
fal.ai, Cloudflare R2, postforme.dev, SQLite, Caddy.

Para entender o produto: `docs/PRD.md`.
Para entender a arquitetura: `docs/SDD.md`.
Para o contexto completo de desenvolvimento: `docs/CONTEXT.md`.

## Princípios para trabalhar aqui

### 1. Simplicidade antes de tudo

Este é um projeto solo, de uso pessoal. **Não adicione abstrações que ainda
não têm justificativa concreta.** Evite:

- Frameworks ORM quando queries SQL simples resolvem
- Camadas de repository/service quando o código cabe em um módulo
- Dependency injection quando funções puras com argumentos explícitos funcionam
- Configurações complexas via YAML/JSON quando `.env` resolve

Se você achar que "fica mais limpo assim", pergunte antes.

### 2. Não invente integrações

As APIs externas usadas são:

- **Anthropic Claude:** via `fal-client` não, via SDK oficial anthropic
- **fal.ai:** via `fal-client` (pacote oficial)
- **postforme.dev:** via `httpx` direto, seguindo docs em postforme.dev/developers
- **Cloudflare R2:** via `boto3` (API S3-compatible)
- **Telegram:** tudo passa pelo gateway do Hermes Agent, não implemente bot direto

Se precisar integrar algo novo, **leia a documentação oficial** e cite o link
no PR/commit. Não chute endpoints, métodos ou nomes de campos.

### 3. Segurança é inegociável

- **Nunca** coloque chaves de API em código
- **Nunca** comite arquivos `.env` (o `.gitignore` já bloqueia — verifique)
- **Nunca** logue segredos, tokens ou payloads completos de autenticação
- **Valide** inputs externos (Telegram updates, webhooks, argumentos de tools)
- **Use** permissão 600 em arquivos `.env` no servidor

### 4. Tipagem é obrigatória

Todas as funções públicas e todas as ferramentas MCP devem ter type hints
completos. Use Pydantic para validação de payloads externos.

```python
# ✅ bom
def gerar_imagens(prompt: str, count: int = 3) -> list[str]:
    ...

# ❌ ruim
def gerar_imagens(prompt, count=3):
    ...
```

### 5. Erros são dados

Nunca engula exceção silenciosa. Padrão:

```python
try:
    resultado = operacao_externa()
except ExcecaoEspecifica as e:
    logger.error("falha em X", extra={"job_id": job_id, "error": str(e)})
    await marcar_job_falho(job_id, str(e))
    raise ToolError(f"Não consegui X: {e}") from e
```

Erros de ferramentas MCP devem ser legíveis em português para o usuário final,
mas logs internos em inglês são aceitáveis.

### 6. Logging estruturado

Use `logging` com formato JSON. Cada linha deve conter:

- `timestamp` (ISO 8601 UTC)
- `level`
- `component` (nome do módulo/serviço)
- `event` (nome curto, em snake_case)
- `correlation_id` (= job_id quando aplicável)
- contexto adicional como campos extras

Nunca use `print()` no código de produção.

### 7. Testes

Para este projeto solo, priorize **testes de integração sobre unitários**:

- Um teste que simula o fluxo real (mock de APIs externas) vale mais que
  dez testes de funções helper
- Use `pytest` + `respx` (mock de httpx) + `moto` (mock de S3/R2)
- Fixtures em `tests/conftest.py`
- Rodar com `pytest -v` na raiz

## Regras de commits

- Commits em inglês, verbos no imperativo (`add`, `fix`, `refactor`)
- Mensagem curta na primeira linha (máx 72 chars)
- Body explica o **porquê**, não o "o quê" (o diff já mostra o "o quê")
- Uma mudança lógica por commit

## Regras para linguagem

- **Código, nomes de variáveis, comentários técnicos:** inglês
- **Logs internos, mensagens de debug:** inglês
- **Mensagens para o usuário final (Telegram):** português brasileiro
- **Documentação `.md`:** português brasileiro (este é um projeto pessoal do autor)
- **System prompt do Hermes:** português brasileiro

## Diretórios e seu propósito

| Diretório | Propósito | Pode criar arquivo? |
|-----------|-----------|---------------------|
| `docs/` | Documentação do projeto (.md) | Sim, seguindo padrão |
| `hermes/` | Config do Hermes Agent | Sim |
| `mcp_imagens/src/` | Código do MCP de imagens | Sim |
| `mcp_postagem/src/` | Código do MCP de postagem | Sim |
| `mcp_jobs/src/` | Código do MCP de histórico | Sim |
| `scripts/` | Scripts bash operacionais | Sim |
| `tests/` | Testes | Sim |
| `data/` | SQLite runtime | **Não** (gitignored) |
| `logs/` | Logs runtime | **Não** (gitignored) |

## O que NÃO fazer

- ❌ Não crie arquivos fora da estrutura acima sem justificativa
- ❌ Não altere `docs/PRD.md` ou `docs/SDD.md` sem atualizar também o
  `docs/DECISIONS.md` explicando o motivo
- ❌ Não adicione dependências sem atualizar o `pyproject.toml` do módulo
  correspondente e sem justificar no commit
- ❌ Não rode `pip install` diretamente — use `uv add` dentro do módulo
- ❌ Não escreva código que faz retry infinito ou loop sem timeout
- ❌ Não use `os.system` ou `subprocess.shell=True` com input não sanitizado
- ❌ Não deixe `TODO`/`FIXME` sem issue rastreável

## Ao iniciar uma sessão neste repo

1. Leia este CLAUDE.md (você acabou de fazer isso ✅)
2. Leia `docs/CONTEXT.md` para entender o estado atual
3. Leia `docs/TOOLS.md` se for trabalhar em algum MCP server
4. Pergunte ao usuário em qual Fase do roadmap vocês estão
5. Se for escrever código, veja se existe estrutura parcial a complementar
   antes de criar arquivo novo

## Ferramentas de desenvolvimento assumidas

- **Python:** 3.11+
- **Gerenciador:** `uv` (ultravelocidade, substitui pip + venv + pip-tools)
- **Linter/formatter:** `ruff` (substitui black + isort + flake8)
- **Type checker:** `pyright` ou `mypy`
- **Testes:** `pytest` + `respx` + `moto`
- **Editor:** VS Code com Remote-SSH (o usuário edita direto no VPS)
- **Controle de versão:** git

## Comandos comuns de desenvolvimento

### Setup inicial

```bash
# Após clonar o repo
./scripts/bootstrap_project.sh

# Depois, edite os .env em cada pasta com suas credenciais:
# .env (raiz)
# mcp_imagens/.env
# mcp_postagem/.env
# mcp_jobs/.env
```

### Testes

```bash
# Rodar todos os testes (da raiz)
pytest -v

# Rodar testes de um módulo específico
cd mcp_imagens && pytest -v

# Rodar um teste específico
pytest tests/test_smoke.py::test_health -v

# Com coverage
pytest --cov=src tests/
```

### Linting e formatação

```bash
# Verificar linting (por MCP)
cd mcp_imagens && ruff check src/

# Formatar código (por MCP)
cd mcp_imagens && ruff format src/

# Rodar ambos em um MCP
cd mcp_imagens && ruff check src/ && ruff format src/
```

### Type checking

```bash
# Verificar tipos (por MCP)
cd mcp_imagens && pyright

# Com output detalhado
cd mcp_imagens && pyright --outputjson
```

### Rodar MCP servers localmente

Cada MCP é um servidor FastMCP independente. Para desenvolvimento local:

```bash
# Terminal 1: Ativar venv e rodar mcp_imagens
cd mcp_imagens
uv venv
. .venv/bin/activate  # ou .venv\Scripts\activate no Windows
uv sync
python -m src.server

# Terminal 2: Similar para mcp_postagem
cd mcp_postagem
...
python -m src.server

# Terminal 3: Idem para mcp_jobs
cd mcp_jobs
...
python -m src.server
```

Cada MCP expõe ferramentas via stdio que o Hermes Agent chama. Logs vão para `stderr`
para não interferir com o protocolo MCP.

### Adicionar dependências

Sempre use `uv` dentro do diretório do MCP:

```bash
cd mcp_imagens
uv add novo-pacote          # adição
uv remove pacote-antigo     # remoção
uv add pacote --dev         # dependência de desenvolvimento
uv sync                     # sincronizar local
```

## Contato e contexto humano

O autor é um desenvolvedor brasileiro, fala português, usa Mac localmente e VPS
Hostinger para rodar o sistema. O projeto nasceu da necessidade pessoal de
reduzir o tempo de produção de conteúdo visual para redes sociais.

Quando estiver em dúvida entre duas abordagens razoáveis, **pergunte em vez
de decidir sozinho.** Este projeto valoriza diálogo.
