#!/usr/bin/env bash
# bootstrap_project.sh — Prepara o projeto após clone
# Executar da raiz do repo: ./scripts/bootstrap_project.sh

set -euo pipefail

log() { echo -e "\033[1;34m[bootstrap]\033[0m $*"; }

# --- Criar diretórios runtime ---
log "Criando diretórios runtime..."
mkdir -p data logs backups
chmod 700 data logs backups

# --- Copiar .env.example se não existir ---
for f in .env mcp_imagens/.env mcp_postagem/.env mcp_jobs/.env; do
    example="${f%.env}.env.example"
    [[ "$f" == ".env" ]] && example=".env.example"
    if [[ ! -f "$f" && -f "$example" ]]; then
        cp "$example" "$f"
        chmod 600 "$f"
        log "Criado $f (preencha com suas credenciais)"
    fi
done

if [[ ! -f hermes/config.toml && -f hermes/config.toml.example ]]; then
    cp hermes/config.toml.example hermes/config.toml
    chmod 600 hermes/config.toml
    log "Criado hermes/config.toml"
fi

# --- Inicializar banco ---
if [[ ! -f data/data.db ]]; then
    log "Inicializando SQLite..."
    sqlite3 data/data.db < scripts/init_db.sql
    log "Banco criado em data/data.db"
else
    log "Banco já existe em data/data.db (pulando init)"
fi

# --- uv sync em cada MCP ---
for mcp in mcp_imagens mcp_postagem mcp_jobs; do
    log "Instalando deps de $mcp..."
    (cd "$mcp" && uv venv --quiet && uv sync)
done

log "Bootstrap concluído."
log "Agora edite os .env com suas credenciais e siga docs/DEPLOYMENT.md §5."
