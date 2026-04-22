# DECISIONS.md — Architecture Decision Records (ADRs)

Este arquivo registra decisões arquiteturais importantes. Formato:

- **Número e título**
- **Data**
- **Status** (aceito, rejeitado, substituído por ADR #N)
- **Contexto** (situação que motivou a decisão)
- **Decisão** (o que foi decidido)
- **Consequências** (trade-offs conhecidos)

Ao tomar nova decisão, adicione uma ADR nova — **não edite as antigas**. Se
uma decisão for revertida, crie nova ADR com status "substitui ADR #N".

---

## ADR-001: Usar fal.ai em vez de ComfyUI+RunPod na v1.0

**Data:** abril de 2026
**Status:** aceito

### Contexto

Projeto inicial considerou duas rotas para geração de imagens:

1. **ComfyUI em RunPod Serverless:** controle total sobre workflows, LoRAs próprios, economia em volume alto, mas setup complexo e curva de aprendizado íngreme.
2. **fal.ai (API managed):** setup imediato, sem infra, qualidade excelente com Flux Dev, custo competitivo em volume médio.

Autor é iniciante total em ComfyUI, volume previsto é 600 imagens/mês, prioridade é ter produto funcionando.

### Decisão

Adotar fal.ai como provedor de geração na v1.0.

### Consequências

**Positivas:**
- MVP em 3-4 semanas em vez de 2-3 meses
- Zero tempo perdido em setup de infra GPU
- Qualidade do Flux Dev já é estado da arte para ultra-realismo
- Abstração da API permite trocar provedor depois sem reescrever o resto

**Negativas:**
- Custo por imagem fixo, não escala tão bem em volume muito alto
- Dependência de serviço terceiro (se fal.ai cair, sistema para)
- LoRAs customizados exigem upload no fal, menos controle

### Revisão futura

Reavaliar no mês 3 com dados reais de uso. Se volume passar de 1500 imagens/mês
ou surgirem necessidades específicas de workflow, migrar para ComfyUI+RunPod.
O plano detalhado dessa migração está em `docs/roadmap_projeto.docx` seção 7.3.

---

## ADR-002: Hermes Agent em vez de bot Telegram custom

**Data:** abril de 2026
**Status:** aceito

### Contexto

Projeto precisa de um agente LLM com acesso a ferramentas (gerar imagens,
postar, etc), rodando como bot de Telegram, com memória entre sessões.

Duas abordagens principais:

1. **Construir do zero:** python-telegram-bot + camada própria de tool calling + SQLite pra memória + sistema de skills custom
2. **Usar Hermes Agent (Nous Research):** runtime open-source MIT com gateway Telegram nativo, loop ReAct, memória persistente e suporte MCP

### Decisão

Adotar Hermes Agent como runtime principal.

### Consequências

**Positivas:**
- Semanas de trabalho economizadas (gateway, memória, tool calling prontos)
- MCP permite adicionar tools sem acoplar ao runtime
- Comunidade ativa (Nous Research), suporte a múltiplos modelos, futuro-prova
- Gateway nativo também pra Discord, Slack, WhatsApp, Signal (se quiser expandir depois)

**Negativas:**
- Dependência de projeto externo (mas é MIT, fork sempre possível)
- Versão e APIs podem mudar — necessita acompanhar releases
- Curva de aprendizado inicial do Hermes (mas menor que construir do zero)

---

## ADR-003: Claude Sonnet 4.6 como modelo principal

**Data:** abril de 2026
**Status:** aceito

### Contexto

Hermes suporta qualquer provedor OpenAI-compatible. Escolha do modelo afeta
qualidade de tool calling, custo e privacidade.

### Decisão

Usar `anthropic/claude-sonnet-4-6` como modelo padrão.

### Consequências

**Positivas:**
- Melhor tool calling entre modelos comerciais em 2026
- Raciocínio multi-step robusto para fluxos de aprovação
- Pricing razoável para uso pessoal ($3/$15 por milhão de tokens)

**Negativas:**
- Não é o mais barato (DeepSeek custa 10x menos)
- Dados vão para servidor Anthropic (considerações de privacidade)

### Fallback

Se custo virar problema: trocar para `anthropic/claude-haiku-4-5` em tarefas
simples (listar jobs, confirmações) e Sonnet só nas complexas.

---

## ADR-004: Monorepo em vez de múltiplos repos

**Data:** abril de 2026
**Status:** aceito

### Contexto

Projeto tem 3 MCP servers independentes, configuração do Hermes, scripts,
documentação. Podia ser um repo por componente ou tudo junto.

### Decisão

Monorepo único com subpastas para cada componente.

### Consequências

**Positivas:**
- Mudanças que afetam múltiplos componentes ficam em 1 PR/commit
- Deploy é `git pull` uma única vez
- Documentação compartilhada no mesmo lugar
- Simplifica versionamento (tudo marcha em conjunto)

**Negativas:**
- Se no futuro o projeto virar open-source, alguns componentes podem querer
  releases independentes
- CI precisa ser inteligente para rodar só o que mudou (não é problema agora,
  sem CI)

---

## ADR-005: SQLite como banco principal

**Data:** abril de 2026
**Status:** aceito

### Contexto

Precisamos persistir jobs, imagens e publicações. Opções:

1. SQLite (file-based, zero admin)
2. PostgreSQL (servidor dedicado, produção-grade)
3. Supabase (hosted Postgres + features extras)

### Decisão

SQLite com WAL mode e backups diários para R2.

### Consequências

**Positivas:**
- Zero custo, zero configuração
- Rápido para volume esperado (<10k jobs/mês)
- Backup é `cp arquivo.db` — operacionalmente trivial
- Sem rede envolvida (latência zero)

**Negativas:**
- Não suporta múltiplas máquinas (mas é projeto mono-instância)
- Limite prático de ~milhões de rows, bem acima do nosso horizonte
- Concorrência de escrita é serializada (não é problema — um usuário, poucas ops)

### Quando reavaliar

- Se projeto virar multi-usuário real (>10 users simultâneos)
- Se volume passar de 100k jobs/mês
- Se precisar de relatórios complexos cross-tabela

---

## ADR-006: Cloudflare R2 para storage de imagens

**Data:** abril de 2026
**Status:** aceito

### Contexto

Imagens geradas precisam:

1. URL pública permanente (para Telegram baixar e postforme consumir)
2. Armazenamento de baixo custo
3. Rapidez de upload do VPS

### Decisão

Cloudflare R2, API S3-compatible.

### Consequências

**Positivas:**
- **Zero egress fees** (S3 cobra ~$0.09/GB saindo — aqui é $0)
- Preço de storage competitivo ($0.015/GB/mês)
- API S3-compatible → `boto3` funciona direto
- Custom domains grátis para URLs bonitas

**Negativas:**
- Operações PUT/GET contam (1M grátis/mês, depois $4.50 por milhão)
- Menos integrações prontas que AWS (não é problema no escopo)

---

## ADR-007: Caddy em vez de Nginx

**Data:** abril de 2026
**Status:** aceito

### Contexto

Precisamos de reverse proxy com HTTPS para expor o webhook do postforme.dev.

### Decisão

Caddy v2.

### Consequências

**Positivas:**
- HTTPS automático com Let's Encrypt sem configuração
- Caddyfile de 3 linhas resolve nosso caso
- Renovação de certificados sem cron nem certbot

**Negativas:**
- Menos tutoriais na internet que Nginx
- Ecossistema menor (mas suficiente)

---

## ADR-008: Hostinger KVM como VPS

**Data:** abril de 2026
**Status:** aceito (herdado)

### Contexto

Autor já havia contratado VPS Hostinger KVM antes do início do projeto.

### Decisão

Usar o VPS existente em vez de trocar.

### Consequências

**Positivas:**
- Custo já absorvido
- Sem esforço de migração
- 4GB+ RAM é suficiente

**Negativas:**
- Hostinger KVM não é tão pró-dev quanto Hetzner, DO ou Linode
- Console web menos amigável que competidores

### Nota

Se a experiência de gerenciamento for frustrante, a migração para Hetzner é
operação de 2-3h (snapshot + restore + DNS).

---

## Template para novas ADRs

```markdown
## ADR-00X: Título curto e direto

**Data:** mês/ano
**Status:** proposto | aceito | rejeitado | substituído por ADR-0YY

### Contexto

Qual era a situação? Que problema estávamos resolvendo?

### Decisão

O que foi decidido, de forma clara e acionável.

### Consequências

**Positivas:**
- ...

**Negativas:**
- ...

### Quando reavaliar

Condições que disparariam revisão desta decisão.
```
