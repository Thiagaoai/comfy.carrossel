# TOOLS.md — Catálogo de ferramentas MCP

Este documento descreve todas as tools expostas pelos servidores MCP do projeto.
Serve de referência para o agente (Claude Sonnet 4.6 via Hermes) e para
humanos programando as integrações.

Formato de cada tool:

- **Nome** e **servidor MCP** que a expõe
- **Assinatura** (tipos de entrada e saída)
- **Descrição** (o que a LLM lê na hora de decidir usar)
- **Comportamento** (o que acontece internamente)
- **Erros possíveis**

## Servidor: mcp_imagens

Responsável por gerar imagens via fal.ai e armazenar no R2.

### `gerar_imagens`

**Assinatura:**
```python
async def gerar_imagens(
    prompt: str,
    count: int = 3,
    aspect_ratio: Literal["1:1", "16:9", "9:16", "4:5"] = "1:1",
    estilo: str | None = None,
) -> GerarImagensResult
```

**Resultado:**
```python
class GerarImagensResult(BaseModel):
    job_id: str
    urls: list[str]
    created_at: datetime
```

**Descrição (vista pelo LLM):**
> Gera de 1 a 10 imagens a partir de um prompt em linguagem natural.
> Use quando o usuário pedir para criar, gerar, fazer ou produzir imagens.
> Retorna URLs públicas permanentes e um job_id que pode ser usado para
> aprovação ou regeneração posterior.

**Comportamento:**
1. Valida argumentos (count entre 1 e 10, prompt não vazio)
2. Aplica estilo ao prompt se fornecido (ex.: adiciona sufixo "editorial, cinematic")
3. Cria entrada em `jobs` com status `processing`
4. Chama `fal_client.submit("fal-ai/flux/dev", {...})`
5. Aguarda conclusão (polling interno do fal-client)
6. Para cada URL temporária retornada:
   - Baixa a imagem em memória
   - Faz upload para R2 com key `images/{job_id}/{position}.jpg`
   - Registra em `images` com `url_r2` e `url_fal`
7. Atualiza job para status `pending_approval`
8. Retorna lista de URLs do R2

**Erros possíveis:**
- `ToolError("prompt vazio")`: prompt sem conteúdo após trim
- `ToolError("count fora do intervalo")`: fora de 1..10
- `ToolError("falha ao gerar imagens")`: fal.ai retornou erro
- `ToolError("falha ao salvar imagens")`: R2 indisponível

**Custo aproximado:** ~$0.025 por imagem (Flux Dev) + ~$0.00001 de storage no R2.

---

### `regenerar_job`

**Assinatura:**
```python
async def regenerar_job(
    job_id: str,
    modificacao: str | None = None,
) -> GerarImagensResult
```

**Descrição (vista pelo LLM):**
> Regenera um job de imagens com a mesma configuração. Se o usuário quiser
> mudar algo específico ("mais escuro", "com plantas"), passe isso em
> 'modificacao' que será adicionado ao prompt original.

**Comportamento:**
1. Busca job original no banco
2. Se não existe ou pertence a outro user_id, rejeita
3. Monta novo prompt: `{prompt_original}, {modificacao}` se modificação fornecida
4. Chama fluxo de `gerar_imagens` internamente
5. Marca job antigo como `regenerated` e vincula ao novo via `parent_job_id`

**Erros possíveis:**
- `ToolError("job não encontrado")`: job_id inexistente
- `ToolError("sem permissão")`: job de outro usuário

---

### `listar_jobs_recentes`

**Assinatura:**
```python
async def listar_jobs_recentes(
    limite: int = 10,
    apenas_aprovados: bool = False,
) -> list[JobResumo]
```

**Resultado:**
```python
class JobResumo(BaseModel):
    job_id: str
    prompt: str
    count: int
    status: str
    created_at: datetime
    preview_url: str | None  # URL da primeira imagem aprovada
```

**Descrição (vista pelo LLM):**
> Lista jobs de geração recentes do usuário atual. Use quando o usuário
> perguntar "o que gerei recentemente", "meus últimos jobs", etc.

**Comportamento:**
- Query simples no SQLite ordenada por `created_at DESC`
- Filtra por `user_id` do Telegram (do contexto da sessão)

---

## Servidor: mcp_postagem

Responsável por publicar nas redes sociais via postforme.dev e processar webhooks.

### `listar_contas_sociais`

**Assinatura:**
```python
async def listar_contas_sociais() -> list[ContaSocial]
```

**Resultado:**
```python
class ContaSocial(BaseModel):
    id: str               # social_account_id do postforme
    plataforma: str       # "instagram", "threads", "tiktok", etc.
    username: str
    connected: bool
```

**Descrição (vista pelo LLM):**
> Lista as contas de redes sociais conectadas ao sistema. Use para descobrir
> em quais plataformas é possível postar agora.

**Comportamento:**
- GET `https://api.postforme.dev/social-accounts`
- Cache em memória por 5 minutos para evitar chamadas redundantes

---

### `postar`

**Assinatura:**
```python
async def postar(
    job_id: str,
    indices_aprovados: list[int],
    caption: str,
    plataformas: list[str],
) -> PublicacaoResult
```

**Resultado:**
```python
class PublicacaoResult(BaseModel):
    publication_id: str
    postforme_id: str
    status: Literal["pending"]
    estimated_publish_time: datetime
```

**Descrição (vista pelo LLM):**
> Publica as imagens aprovadas do job nas plataformas escolhidas.
> ATENÇÃO: Esta ação é irreversível. Só chame após confirmação explícita
> do usuário.

**Comportamento:**
1. Valida que job existe e pertence ao user
2. Valida que índices estão dentro do range do job
3. Valida que plataformas estão na lista de contas conectadas
4. Monta payload conforme spec do postforme:
   ```json
   {
     "caption": "...",
     "social_accounts": ["sa_123", "sa_456"],
     "media": [{"url": "https://..."}, ...]
   }
   ```
5. POST `https://api.postforme.dev/social-posts`
6. Registra em `publications` com status `pending`
7. Retorna IDs para rastreamento

**Erros possíveis:**
- `ToolError("job não encontrado")`
- `ToolError("índices inválidos")`: fora do range
- `ToolError("plataforma não conectada")`
- `ToolError("falha no postforme")`: API retornou erro

**Custo aproximado:** consumo de 1 post da cota do plano postforme.

---

### `status_postagem`

**Assinatura:**
```python
async def status_postagem(publication_id: str) -> StatusPostagem
```

**Descrição (vista pelo LLM):**
> Consulta o status de uma publicação. Use se o usuário perguntar se
> o post já saiu ou se está pendente.

---

## Servidor: mcp_jobs

Responsável por consultas no histórico. Operações de leitura puras.

### `buscar_prompts`

**Assinatura:**
```python
async def buscar_prompts(
    texto: str,
    limite: int = 5,
) -> list[JobResumo]
```

**Descrição (vista pelo LLM):**
> Busca jobs anteriores por texto no prompt. Use quando o usuário quiser
> encontrar "aquele prompt que usei no post de café" ou similar.

**Comportamento:**
- FTS5 virtual table ou LIKE com % (definir na implementação)
- Ordena por relevância, depois por data

---

### `marcar_aprovadas`

**Assinatura:**
```python
async def marcar_aprovadas(
    job_id: str,
    indices: list[int],
) -> None
```

**Descrição (vista pelo LLM):**
> Marca quais imagens do job o usuário aprovou. Use quando o usuário
> disser "aprovo 1 e 3" ou similar. Os índices começam em 1 (humanos
> contam a partir de 1), internamente converta para 0-indexed.

**Comportamento:**
1. Valida job
2. UPDATE images SET approved = 1 WHERE job_id = ? AND position IN (...)
3. UPDATE jobs SET status = 'approved'

---

## Convenções globais das tools

### Idempotência

Tools que alteram estado devem ser projetadas para tolerar retry:

- `gerar_imagens`: se chamada 2x com mesmo input, gera 2 jobs diferentes (correto — imagens são criações novas)
- `postar`: deve verificar se já existe publicação para esse job + plataformas antes de criar nova
- `marcar_aprovadas`: idempotente naturalmente (marcar já-aprovadas não faz mal)

### Autorização

Todas as tools recebem implicitamente o `user_id` do Telegram via contexto do
Hermes. Toda query que toca `jobs`, `images`, `publications` deve filtrar
por `user_id` para evitar que, no futuro (v2 multi-usuário), um user veja
dados de outro.

### Timeouts

- Chamadas a APIs externas: 30s default, 90s para fal.ai
- Operações de DB: sem timeout explícito (SQLite local é rápido)
- Upload para R2: 60s por imagem

### Logging nas tools

Toda tool deve logar:

- **Entry:** `{"event": "tool_called", "tool": "gerar_imagens", "args": {...sem_segredos}}`
- **Success:** `{"event": "tool_success", "tool": "...", "duration_ms": 1234}`
- **Failure:** `{"event": "tool_error", "tool": "...", "error": "..."}`

Correlation ID (`job_id` ou `publication_id`) sempre presente quando aplicável.

## Adicionando novas tools

Ao adicionar uma tool:

1. Documente **aqui primeiro** (mesmo que placeholder)
2. Implemente seguindo a estrutura do módulo
3. Adicione teste de integração em `tests/test_<modulo>.py`
4. Atualize o `system_prompt.md` do Hermes se a tool mudar o comportamento do agente
5. Commit separado para doc + código da tool
