# TROUBLESHOOTING.md — Erros comuns e como resolver

Este é o catálogo vivo de problemas e soluções. Quando você resolver um
problema novo, documente aqui pra não precisar redescobrir.

## Sumário

- [SSH e acesso ao VPS](#ssh-e-acesso-ao-vps)
- [Hermes Agent](#hermes-agent)
- [MCP servers](#mcp-servers)
- [fal.ai](#falai)
- [Cloudflare R2](#cloudflare-r2)
- [postforme.dev](#postformedev)
- [Caddy e HTTPS](#caddy-e-https)
- [Telegram](#telegram)
- [SQLite](#sqlite)
- [Systemd](#systemd)
- [Custos inesperados](#custos-inesperados)

---

## SSH e acesso ao VPS

### "Permission denied (publickey)"

**Causa provável:** chave SSH não foi copiada ou está errada.

**Resolver:**
```bash
# no seu Mac
ssh-copy-id app@SEU_IP
# se já desabilitou senha, recupere via console web do provedor primeiro
```

Se desabilitou senha e não tem backup da chave: use o console web do Hostinger
(painel → VPS → "Browser terminal") para logar como root, adicionar sua chave
em `/home/app/.ssh/authorized_keys`, ou recriar o usuário.

### "Connection timed out"

**Causa:** VPS desligado, IP errado, ou firewall bloqueando.

**Resolver:**
1. Verifique IP no painel Hostinger
2. Tente `ping SEU_IP` no Mac — se não responde, problema de rede
3. Console web do Hostinger para confirmar que o VPS está ligado

### VS Code Remote-SSH trava em "Starting VS Code Server"

**Causa:** geralmente falta de espaço em disco ou Node.js incompatível.

**Resolver:**
```bash
# no VPS
df -h  # verifica espaço
rm -rf ~/.vscode-server  # força reinstalação
```

Reconecte do VS Code.

---

## Hermes Agent

### `hermes: command not found` após instalação

**Causa:** PATH não foi atualizado na sessão atual.

**Resolver:**
```bash
source ~/.bashrc
# ou:
source ~/.local/bin/env
```

Se persistir, confira se `~/.local/bin` está no PATH:
```bash
echo $PATH | grep -q "/.local/bin" && echo "ok" || echo "FALTA"
```

### Hermes responde mas não usa as tools do MCP

**Causa comum:** MCPs não registrados no config, ou falha ao iniciar subprocess.

**Resolver:**
```bash
hermes tools  # lista tools disponíveis — deve mostrar as suas
```

Se lista estiver vazia:
1. Confira `~/.hermes/config.toml` — seção `[[mcp_servers]]`
2. Teste o MCP manualmente:
   ```bash
   cd mcp_imagens
   uv run python -m src.server
   ```
3. Use o MCP inspector para confirmar que o servidor expõe tools:
   ```bash
   npx @modelcontextprotocol/inspector uv run python -m src.server
   ```

### Modelo retorna "não tenho permissão pra fazer isso"

**Causa:** system prompt do Hermes restringe demais, ou tool não está exposta.

**Resolver:** Revise `hermes/system_prompt.md`. O prompt deve **descrever** o
que o agente pode fazer, não **proibir**.

### Timeout em respostas do Claude

**Causa:** latência da API ou créditos esgotados.

**Resolver:**
1. Confira console.anthropic.com → Billing
2. Verifique status em status.anthropic.com
3. Se créditos ok, tente reduzir o tamanho do histórico no config do Hermes

---

## MCP servers

### `ImportError: fastmcp` ao iniciar um MCP

**Resolver:**
```bash
cd mcp_imagens
uv sync
```

Se persistir, delete `.venv/` e recrie:
```bash
rm -rf .venv
uv venv
uv sync
```

### "JSON decode error" em stdout do MCP

**Causa:** você usou `print()` em código de produção. Qualquer saída em stdout
que não seja JSON-RPC válido quebra a comunicação com o Hermes.

**Resolver:**
Substitua todos `print(...)` por `logger.info(...)` ou `logger.debug(...)`.
Configuração do logging em `src/config.py` deve direcionar para stderr ou arquivo,
nunca stdout.

### MCP server trava e não responde

**Causa comum:** loop async sem timeout, ou deadlock no SQLite.

**Resolver:**
1. Veja logs: `tail -f logs/mcp_imagens.log`
2. Reinicia o Hermes: `sudo systemctl restart hermes-gateway`
3. Revise última mudança de código — trouxe algum `await` sem `timeout`?

---

## fal.ai

### "401 Unauthorized" do fal

**Resolver:**
1. Verifique `FAL_KEY` em `mcp_imagens/.env`
2. Teste direto:
   ```bash
   curl -H "Authorization: Key SUA_KEY" https://fal.run/fal-ai/flux/dev \
     -d '{"prompt": "test"}'
   ```

### "Rate limit exceeded"

**Resolver:**
1. Verifique seu plano em fal.ai dashboard
2. Implemente retry com backoff no cliente:
   ```python
   @retry(wait=wait_exponential(min=2, max=30), stop=stop_after_attempt(3))
   ```
3. Se ficar frequente, considere upgrade de plano

### Imagens geradas com qualidade ruim ou genéricas

**Causa:** prompt muito vago ou modelo errado.

**Resolver:**
- Flux Dev exige prompts descritivos em inglês natural
- Teste no playground do fal primeiro
- Ajuste parâmetros: `guidance_scale`, `num_inference_steps`

### URL da imagem retornada pelo fal expira

**Causa:** URLs do fal são temporárias (24h).

**Resolver:** Isto é esperado. A lógica do `mcp_imagens` deve baixar cada
imagem e fazer upload pro R2 imediatamente. Se só guardar a URL do fal no
banco, depois de 1 dia o usuário não vê mais nada.

---

## Cloudflare R2

### "403 Forbidden" ao fazer upload

**Causa mais comum:** credenciais erradas ou política do bucket.

**Resolver:**
1. Recrie as access keys no dashboard R2
2. Confirme endpoint URL (formato: `https://ACCOUNT_ID.r2.cloudflarestorage.com`)
3. Confirme que o bucket existe

### URL pública do R2 retorna 404

**Causa:** objeto privado (padrão R2).

**Resolver:**
1. Dashboard R2 → seu bucket → Settings → Public access → habilitar
2. Ou use Custom Domain para URLs mais bonitas
3. Confira se o objeto foi uploaded (dashboard mostra)

### Upload lento

**Causa:** latência entre VPS e R2.

**Resolver:**
- Escolha região R2 próxima do VPS (dashboard permite)
- Upload em paralelo com `asyncio.gather`

---

## postforme.dev

### "Account not connected"

**Resolver:** Dashboard postforme → conectar a conta da rede social via OAuth
antes de usar via API.

### Webhook não chega

**Causa possível:** HTTPS não válido, URL errada, ou problema de conectividade.

**Resolver:**
1. Verifique URL registrada (dashboard postforme → Webhooks)
2. Teste endpoint com curl externo:
   ```bash
   curl -X POST https://SEU_DOMINIO/webhook/postforme \
     -H "Content-Type: application/json" \
     -d '{"test": true}'
   ```
3. Confira logs do Caddy: `sudo journalctl -u caddy -f`

### Assinatura HMAC inválida

**Causa:** secret do webhook não bate ou algoritmo errado.

**Resolver:**
1. Consulte docs do postforme para o algoritmo exato (HMAC-SHA256 esperado)
2. Garanta que `POSTFORME_WEBHOOK_SECRET` no `.env` bate com o registrado
3. Revise a implementação — compare byte a byte o payload recebido com o assinado

---

## Caddy e HTTPS

### Certificado Let's Encrypt não renova

**Resolver:**
```bash
sudo caddy reload --config /etc/caddy/Caddyfile
sudo journalctl -u caddy -n 100
```

Causa frequente: DNS mudou e não aponta mais pro VPS. Confirme:
```bash
dig SEU_DOMINIO  # deve retornar seu IP
```

### "certificate for x.duckdns.org is not trusted"

**Causa:** DuckDNS está respondendo, mas Let's Encrypt rate-limitou certificados.

**Resolver:** Let's Encrypt permite 5 certificados por domínio por semana. Se
passou disso, aguarde 7 dias ou use `acme.zerossl.com` como alternativa no
Caddyfile:

```
{
    acme_ca https://acme.zerossl.com/v2/DV90
}
```

---

## Telegram

### Bot não responde

**Verificar em ordem:**

1. Bot está ativo? (@BotFather → `/mybots` → seu bot → "Bot Settings")
2. Seu user_id está na allowed_users?
3. Hermes Gateway está rodando? `systemctl status hermes-gateway`
4. Logs mostram alguma mensagem chegando? `journalctl -u hermes-gateway -f`

### "Forbidden: bot was blocked by the user"

**Causa:** você bloqueou o próprio bot sem querer.

**Resolver:** Procure o bot pelo username no Telegram, abra o chat, clique
"Restart" ou "Unblock" dependendo do estado.

### Imagens enviadas não aparecem no álbum

**Causa:** `sendMediaGroup` exige URLs ou file_ids válidos, mínimo 2, máximo 10.

**Resolver:** Confirme que as URLs do R2 são públicas e acessíveis pela internet.
Teste cada URL manualmente.

---

## SQLite

### "database is locked"

**Causa:** concorrência. SQLite permite múltiplos leitores mas apenas um escritor.

**Resolver:**
1. Use WAL mode: `PRAGMA journal_mode=WAL;`
2. Configure timeout: `PRAGMA busy_timeout=5000;`
3. Use `aiosqlite` com conexões separadas por query (não compartilhe conexão entre tasks)

### Tabela não existe após deploy

**Causa:** esqueceu de rodar `init_db.sql`.

**Resolver:**
```bash
sqlite3 data/data.db < scripts/init_db.sql
```

### Queries lentas

**Resolver:**
1. Cheque índices: `EXPLAIN QUERY PLAN SELECT ...`
2. Adicione índices necessários em `init_db.sql`
3. Rode `VACUUM;` periodicamente (tem no backup script)

---

## Systemd

### Serviço falha ao iniciar

```bash
sudo systemctl status hermes-gateway
sudo journalctl -u hermes-gateway -n 50
```

Erros comuns:

- **"ExecStart" path errado** → edite o unit file, `sudo systemctl daemon-reload`
- **"Working directory not found"** → confira `WorkingDirectory` no unit
- **Permissões** → garanta que `User=app` tem acesso aos arquivos

### Serviço fica em loop de restart

**Causa:** exit code != 0 a cada tentativa.

**Resolver:**
1. Logs: `journalctl -u hermes-gateway -n 100`
2. Desabilite temporariamente: `sudo systemctl stop hermes-gateway`
3. Rode manualmente: `cd ~/bot-carrossel && hermes gateway`
4. Veja o erro real
5. Corrija, reative

---

## Custos inesperados

### Fatura do fal.ai explodiu

**Resolver:**
1. Dashboard fal.ai → Usage → ver quais endpoints consumiram
2. No código, confira rate limits:
   ```python
   # src/tools/gerar_imagens.py
   MAX_PER_USER_PER_DAY = 50
   ```
3. Verifique se há loop de retry sem limite

### Fatura Anthropic alta

**Causa:** histórico de conversa muito grande sendo enviado a cada turno.

**Resolver:**
1. Config do Hermes → `max_history_tokens` baixo (ex.: 4000)
2. Use `claude-haiku` para tarefas simples, Sonnet só quando necessário
3. Console Anthropic → "Set spend limit"

### R2 cobrando mais que esperado

**Causa:** muitos objetos (não bytes — R2 cobra por operação PUT/GET).

**Resolver:**
1. Dashboard Cloudflare → R2 → Metrics
2. Se tiver > 1M operações/mês, revise frequência de reads

---

## Debugging geral

### Como investigar um bug do zero

1. **Reproduza** o bug isolando o caso mínimo
2. **Colete logs** do período:
   ```bash
   sudo journalctl -u hermes-gateway --since "10 min ago"
   tail -200 logs/*.log
   ```
3. **Identifique** o correlation_id (job_id) do problema
4. **Busque** esse ID em todos os logs:
   ```bash
   grep -r "job_abc123" logs/
   ```
5. **Monte timeline** de eventos
6. **Hipotetize** causa, teste com mudança mínima
7. **Documente** aqui se for recorrente

### Ligar modo debug temporariamente

No `.env`:
```
LOG_LEVEL=DEBUG
```

Reinicie o serviço. **Não esqueça de voltar pra INFO depois** — DEBUG é verboso
e polui o disco.

### Attach do debugger (VS Code)

1. Adicione em `pyproject.toml`: `debugpy = "^1.8"`
2. No código, onde quer parar:
   ```python
   import debugpy
   debugpy.listen(("0.0.0.0", 5678))
   debugpy.wait_for_client()
   debugpy.breakpoint()
   ```
3. VS Code: `.vscode/launch.json` com configuração "attach" na porta 5678
4. Libere porta 5678 no firewall TEMPORARIAMENTE
5. `sudo ufw allow from SEU_IP_LOCAL to any port 5678`
6. Conecte
7. **Ao terminar:** `sudo ufw delete allow ...`

Não deixe debugpy em produção.

---

## Quando adicionar novo problema aqui

Toda vez que você resolver um bug que **levou mais de 30 minutos** ou que
**poderia repetir**, adicione uma seção aqui com:

- Título claro do sintoma
- Causa identificada
- Comandos exatos pra resolver
- Como prevenir no futuro
