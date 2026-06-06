#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BACKUP_DIR="$ROOT_DIR/db/backup"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"

if [ -f "$ROOT_DIR/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  . "$ROOT_DIR/.env"
  set +a
fi

MYSQL_HOST="${MYSQL_HOST:-localhost}"
MYSQL_PORT="${MYSQL_PORT:-3306}"
MYSQL_DATABASE="${MYSQL_DATABASE:-task_demo}"
MYSQL_USER="${MYSQL_USER:-task_app}"
: "${MYSQL_PASSWORD:?Set MYSQL_PASSWORD in .env or environment}"

mkdir -p "$BACKUP_DIR"

mysqldump \
  --host="$MYSQL_HOST" \
  --port="$MYSQL_PORT" \
  --user="$MYSQL_USER" \
  --password="$MYSQL_PASSWORD" \
  --single-transaction \
  --routines \
  --triggers \
  --set-gtid-purged=OFF \
  "$MYSQL_DATABASE" \
  > "$BACKUP_DIR/${MYSQL_DATABASE}_${TIMESTAMP}.sql"

echo "Backup created: $BACKUP_DIR/${MYSQL_DATABASE}_${TIMESTAMP}.sql"
