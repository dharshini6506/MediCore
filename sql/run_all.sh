#!/usr/bin/env bash
# Runs schema, trigger/view and data in order. Usage: ./sql/run_all.sh root
set -e
USER_NAME="${1:-root}"
DIR="$(cd "$(dirname "$0")" && pwd)"
mysql -u "$USER_NAME" -p < "$DIR/01_schema.sql"
mysql -u "$USER_NAME" -p < "$DIR/02_trigger_and_view.sql"
mysql -u "$USER_NAME" -p < "$DIR/03_data.sql"
echo "MediCore database ready. Now run: mysql -u $USER_NAME -p < sql/04_queries.sql"
