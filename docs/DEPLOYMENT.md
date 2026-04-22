# DEPLOYMENT.md — Deploy e operação do VPS

Este documento é o runbook operacional. Siga na ordem. Cada seção começa
com pré-requisitos e termina com verificação.

## Pré-requisitos

Antes de começar, você precisa ter:

- **VPS Hostinger KVM** (ou equivalente) com Ubuntu 22.04+
- **IP público** anotado
- **Senha de root** do VPS
- **Chave SSH ed25519** gerada no seu Mac/PC local
- **Domínio** apontado para o IP (DuckDNS gratuito ou domínio próprio)
- **Contas e API keys** de:
  - Anthropic (console.anthropic.com)
  - fal.ai
  - postforme.dev
  - Cloudflare (para R2)
  - Telegram @BotFather (para criar o bot)

## Ordem de execução

1. [Hardening do VPS](#1-hardening-do-vps)
2. [Dependências do sistema](#2-dependências-do-sistema)
3. [Usuário da aplicação](#3-usuário-da-aplicação)
4. [Clonar e preparar o projeto](#4-clonar-e-preparar-o-projeto)
5. [Configurar Hermes Agent](#5-configurar-hermes-agent)
6. [Configurar MCPs](#6-configurar-mcps)
7. [Caddy e domínio](#7-caddy-e-domínio)
8. [Serviços systemd](#8-serviços-systemd)
9. [Backup automático](#9-backup-automático)
10. [Validação final](#10-validação-final)

---

## 1. Hardening do VPS

**Objetivo:** VPS seguro antes de qualquer coisa rodar nele.

### 1.1 Primeira conexão

```bash
ssh root@SEU_IP
```

Digite a senha quando pedir. Você está dentro.

### 1.2 Atualizar sistema

```bash
apt update && apt upgrade -y
```

Se aparecer prompt sobre arquivos de config, escolha "keep the local version".

### 1.3 Criar usuário da aplicação

```bash
adduser app
usermod -aG sudo app
```

Escolha senha forte, anote no gerenciador de senhas.

### 1.4 Copiar chave SSH pro usuário app

**No seu Mac**, outra janela de terminal:

```bash
ssh-copy-id app@SEU_IP
```

Testa:

```bash
ssh app@SEU_IP
```

Deve entrar sem pedir senha.

### 1.5 Desabilitar login SSH por senha e root

Ainda como `app`, no VPS:

```bash
sudo nano /etc/ssh/sshd_config
```

Ajuste as linhas (remove `#` se presente):

```
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

Salve (Ctrl+O, Enter, Ctrl+X). Reinicie:

```bash
sudo systemctl restart ssh
```

⚠️ **Sem fechar a sessão atual**, abra outra janela e tente conectar como `app`.
Se funcionar, fecha a antiga.

### 1.6 Firewall (ufw)

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status
```

### 1.7 Fail2ban

```bash
sudo apt install fail2ban -y
sudo systemctl enable --now fail2ban
```

### 1.8 Updates automáticos de segurança

```bash
sudo apt install unattended-upgrades -y
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

### Verificação

- [ ] `ssh root@IP` é rejeitado (permission denied)
- [ ] `ssh app@IP` funciona sem senha
- [ ] `sudo ufw status` mostra firewall ativo
- [ ] `systemctl is-active fail2ban` retorna `active`

---

## 2. Dependências do sistema

```bash
sudo apt install -y \
    curl git build-essential software-properties-common \
    tmux htop nano \
    sqlite3 \
    ca-certificates
```

### Python 3.11

Se o Ubuntu for 22.04 (vem com 3.10):

```bash
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev
```

Se for 24.04 (vem com 3.12), pule. Tudo que precisa já está ok.

### uv (gerenciador Python)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
uv --version
```

### Verificação

- [ ] `python3.11 --version` ou `python3.12 --version` retorna versão
- [ ] `uv --version` retorna versão
- [ ] `sqlite3 --version` retorna versão

---

## 3. Usuário da aplicação

Já criado na seção 1. Confirme estrutura do home:

```bash
cd ~
mkdir -p bot-carrossel
```

---

## 4. Clonar e preparar o projeto

```bash
cd ~
git clone https://github.com/SEU_USUARIO/bot-carrossel.git
# ou se for privado, com chave deploy:
# git clone git@github.com:SEU_USUARIO/bot-carrossel.git
cd bot-carrossel
```

### Criar diretórios runtime

```bash
mkdir -p data logs backups
chmod 700 data logs backups
```

### Copiar `.env.example` para `.env` em cada módulo

```bash
cp .env.example .env
cp mcp_imagens/.env.example mcp_imagens/.env
cp mcp_postagem/.env.example mcp_postagem/.env
cp mcp_jobs/.env.example mcp_jobs/.env
cp hermes/config.toml.example hermes/config.toml

chmod 600 .env mcp_*/.env hermes/config.toml
```

### Preencher os .env

Edite cada um com suas chaves:

```bash
nano .env
nano mcp_imagens/.env
nano mcp_postagem/.env
nano hermes/config.toml
```

### Inicializar banco

```bash
sqlite3 data/data.db < scripts/init_db.sql
```

### Verificação

- [ ] `ls data/data.db` mostra arquivo
- [ ] `sqlite3 data/data.db ".tables"` lista tabelas `jobs`, `images`, `publications`
- [ ] Todos os `.env` preenchidos e com permissão 600

---

## 5. Configurar Hermes Agent

### Instalar

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
```

### Setup inicial

```bash
hermes setup
```

Siga o wizard. Quando perguntar modelo, escolha Anthropic Claude Sonnet 4.6 e
cole a API key.

### Configurar gateway Telegram

1. No Telegram, fale com @BotFather:
   - `/newbot`
   - Dê nome e username pro bot
   - Anote o token

2. No VPS:
   ```bash
   hermes gateway
   ```
   Adicione Telegram, cole o token, configure o allowed_users (seu próprio ID).

3. Para descobrir seu user_id no Telegram, fale com @userinfobot.

### Testar

```bash
hermes
```

Modo CLI. Escreva "oi, como você está?" e veja se responde.

Depois, envie uma mensagem para seu bot no Telegram e veja se responde também.

### Verificação

- [ ] Hermes responde no modo CLI
- [ ] Hermes responde via Telegram

---

## 6. Configurar MCPs

Para cada MCP:

```bash
cd ~/bot-carrossel/mcp_imagens
uv venv
uv sync
```

Repita para `mcp_postagem` e `mcp_jobs`.

### Registrar MCPs no Hermes

Edite `~/.hermes/config.toml` (ou onde o Hermes guarda config) adicionando
os MCPs. Exemplo de trecho:

```toml
[[mcp_servers]]
name = "imagens"
command = "uv"
args = ["run", "--directory", "/home/app/bot-carrossel/mcp_imagens", "python", "-m", "src.server"]

[[mcp_servers]]
name = "postagem"
command = "uv"
args = ["run", "--directory", "/home/app/bot-carrossel/mcp_postagem", "python", "-m", "src.server"]

[[mcp_servers]]
name = "jobs"
command = "uv"
args = ["run", "--directory", "/home/app/bot-carrossel/mcp_jobs", "python", "-m", "src.server"]
```

(A sintaxe exata depende da versão do Hermes — consulte `hermes docs`.)

### Verificação

- [ ] `hermes tools` lista as tools dos 3 MCPs
- [ ] No Telegram, ao pedir "gera uma imagem de teste", o bot menciona tentar usar a tool

---

## 7. Caddy e domínio

### Instalar Caddy

```bash
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | \
    sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | \
    sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update
sudo apt install caddy -y
```

### Configurar domínio

Se for DuckDNS:
1. Crie subdomínio em duckdns.org (ex.: `meuprojeto.duckdns.org`)
2. Aponte para o IP do VPS

Se for domínio próprio no Cloudflare:
1. Crie registro A apontando para o IP
2. Desative proxy (nuvem cinza) para que Caddy obtenha certificado Let's Encrypt

### Caddyfile

```bash
sudo nano /etc/caddy/Caddyfile
```

Conteúdo:

```
SEU_DOMINIO.duckdns.org {
    reverse_proxy /webhook/postforme localhost:8001
}
```

Reinicie:

```bash
sudo systemctl reload caddy
```

### Testar HTTPS

```bash
curl https://SEU_DOMINIO.duckdns.org/webhook/postforme
```

(Vai retornar 404 ou 405 se o servidor ainda não tá rodando — é ok por enquanto.
O importante é que HTTPS funciona.)

### Registrar webhook no postforme.dev

Dashboard do postforme → Webhooks → Add:
- URL: `https://SEU_DOMINIO.duckdns.org/webhook/postforme`
- Eventos: `post.published`, `post.failed`

### Verificação

- [ ] Caddy ativo
- [ ] HTTPS funciona (certificado válido Let's Encrypt)
- [ ] Webhook cadastrado no postforme

---

## 8. Serviços systemd

Scripts em `scripts/systemd/` criam os unit files.

```bash
sudo cp scripts/systemd/hermes-gateway.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now hermes-gateway
sudo systemctl status hermes-gateway
```

### Verificação

- [ ] `systemctl is-active hermes-gateway` = `active`
- [ ] Reiniciar VPS (`sudo reboot`) e confirmar que serviço sobe sozinho

---

## 9. Backup automático

### Cron para backup diário

```bash
crontab -e
```

Adicione:

```
0 3 * * * /home/app/bot-carrossel/scripts/backup_db.sh >> /home/app/bot-carrossel/logs/backup.log 2>&1
```

O script `backup_db.sh` copia `data/data.db` para R2 com timestamp no nome,
mantém últimos 30 dias.

### Verificação

- [ ] Rodar manualmente: `./scripts/backup_db.sh` cria arquivo no R2
- [ ] `crontab -l` mostra a entrada

---

## 10. Validação final

Checklist definitivo antes de considerar deploy concluído:

- [ ] SSH só por chave, root desabilitado
- [ ] ufw ativo com apenas 22/80/443
- [ ] fail2ban rodando
- [ ] Hermes Agent ativo via systemd
- [ ] 3 MCPs carregados e ferramentas listadas
- [ ] Caddy com HTTPS válido
- [ ] Webhook postforme registrado e alcançável
- [ ] Backup automático testado
- [ ] Conversa simples funciona no Telegram
- [ ] Geração de uma imagem de teste completa (fluxo ponta a ponta)
- [ ] Publicação de um post de teste em uma rede funciona

## Operações comuns

### Ver logs em tempo real

```bash
sudo journalctl -u hermes-gateway -f
```

### Reiniciar tudo

```bash
sudo systemctl restart hermes-gateway
sudo systemctl reload caddy
```

### Atualizar código

```bash
cd ~/bot-carrossel
git pull
cd mcp_imagens && uv sync
cd ../mcp_postagem && uv sync
cd ../mcp_jobs && uv sync
sudo systemctl restart hermes-gateway
```

### Rollback rápido

```bash
cd ~/bot-carrossel
git log --oneline -5
git reset --hard <commit_anterior>
sudo systemctl restart hermes-gateway
```

## Quando algo der errado

Vá para `docs/TROUBLESHOOTING.md`.
