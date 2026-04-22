#!/usr/bin/env bash
# backup_db.sh — Backup diário do SQLite para Cloudflare R2
# Agendar via cron: 0 3 * * * /home/app/bot-carrossel/scripts/backup_db.sh

set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

# Carrega vars do .env (R2_*)
set -a
# shellcheck disable=SC1091
source .env
set +a

: "${R2_ACCOUNT_ID:?R2_ACCOUNT_ID não definido}"
: "${R2_ACCESS_KEY_ID:?}"
: "${R2_SECRET_ACCESS_KEY:?}"
: "${R2_BUCKET:?}"

TS=$(date -u +%Y%m%dT%H%M%SZ)
TMP="/tmp/data_backup_${TS}.db"

echo "[backup] $(date -u +%FT%TZ) starting backup"

# Cópia consistente do SQLite (VACUUM INTO garante snapshot sem locks)
sqlite3 data/data.db "VACUUM INTO '${TMP}';"

# Upload via aws cli (configurada pra R2) ou via rclone, dependendo do que estiver instalado
if command -v aws &> /dev/null; then
    AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" \
    AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" \
    aws s3 cp "$TMP" "s3://${R2_BUCKET}/backups/data_${TS}.db" \
        --endpoint-url "https://${R2_ACCOUNT_ID}.r2.cloudflarestorage.com" \
        --no-progress
elif command -v rclone &> /dev/null; then
    rclone copy "$TMP" "r2:${R2_BUCKET}/backups/" --s3-no-check-bucket
else
    echo "[backup] ERRO: instale aws-cli ou rclone" >&2
    rm -f "$TMP"
    exit 1
fi

rm -f "$TMP"

# Retenção: remove backups > 30 dias do R2
# (opcional — configurar lifecycle policy no R2 dashboard é mais robusto)

echo "[backup] $(date -u +%FT%TZ) done: backups/data_${TS}.db"
