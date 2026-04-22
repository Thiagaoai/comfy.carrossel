#!/usr/bin/env bash
# setup_vps.sh — Script idempotente de preparação do VPS Ubuntu 22.04+
# Executar como usuário com sudo (não root) já criado e com chave SSH funcional.
# Uso: bash scripts/setup_vps.sh

set -euo pipefail

log() { echo -e "\033[1;34m[setup]\033[0m $*"; }
err() { echo -e "\033[1;31m[erro]\033[0m $*" >&2; }

# --- Verificação de pré-requisitos ---
if [[ $EUID -eq 0 ]]; then
    err "Não rode como root. Use um usuário comum com sudo."
    exit 1
fi

if ! command -v sudo &> /dev/null; then
    err "sudo não está disponível."
    exit 1
fi

log "Atualizando sistema..."
sudo apt update && sudo apt upgrade -y

log "Instalando dependências básicas..."
sudo apt install -y \
    curl git build-essential software-properties-common \
    tmux htop nano ca-certificates sqlite3 \
    ufw fail2ban unattended-upgrades

# --- Python 3.11 se necessário ---
if ! command -v python3.11 &> /dev/null && ! command -v python3.12 &> /dev/null; then
    log "Instalando Python 3.11 via deadsnakes..."
    sudo add-apt-repository ppa:deadsnakes/ppa -y
    sudo apt update
    sudo apt install -y python3.11 python3.11-venv python3.11-dev
fi

# --- Firewall ---
log "Configurando ufw..."
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable

# --- fail2ban ---
log "Ativando fail2ban..."
sudo systemctl enable --now fail2ban

# --- unattended-upgrades ---
log "Habilitando updates de segurança automáticos..."
sudo dpkg-reconfigure -f noninteractive unattended-upgrades || true

# --- uv (instalação per-user) ---
if ! command -v uv &> /dev/null; then
    log "Instalando uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    # shellcheck disable=SC1090
    source "$HOME/.bashrc" 2>/dev/null || source "$HOME/.cargo/env" 2>/dev/null || true
fi

log "Setup base concluído."
log "Próximos passos:"
log "  1. git clone <repo> ~/bot-carrossel"
log "  2. cd ~/bot-carrossel && ./scripts/bootstrap_project.sh"
log "  3. Seguir docs/DEPLOYMENT.md seções 5 em diante"
