#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 || ! -s "$1" ]]; then
    echo "Cách dùng: bash scripts/db/restore_db.sh backups/ten_file.sql" >&2
    exit 1
fi
exec 3< "$1"
cd "$(dirname "$0")/../.."
docker compose exec -T postgres sh -c 'psql -X -v ON_ERROR_STOP=1 --single-transaction -U "$POSTGRES_USER" -d "$POSTGRES_DB"' <&3
echo "Đã khôi phục PostgreSQL"
