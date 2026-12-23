#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
umask 077
mkdir -p backups
backup="backups/db_backup_$(date +%Y%m%d_%H%M%S).sql"
docker compose exec -T postgres sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$backup.partial"
mv "$backup.partial" "$backup"
echo "Đã sao lưu PostgreSQL vào $backup"
