#!/usr/bin/env bash
# End-to-end test without Docker: migrations, API, creation of a task and execution by the worker.
#
# Usage: scripts/end_to_end_test.sh python|javascript
#
# Needs DATABASE_URL pointing to an empty PostgreSQL database (used only for this test), the
# chosen variant installed (pip install -e ./api-python, or npm ci in api-javascript) and the
# worker installed (pip install -e ./ds -e ./worker). The API listens on PORT (8000 by default).
set -euo pipefail

VARIANT="${1:?give the variant: python or javascript}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export PORT="${PORT:-8000}"
BASE="http://localhost:${PORT}/api/v1"
export SECRET_KEY="${SECRET_KEY:-key-only-for-the-end-to-end-test}"
export USER_PASSWORD="test-password"
EMAIL="admin@example.com"

case "$VARIANT" in
  python)
    cd "$ROOT/api-python"
    alembic upgrade head
    python -m app.cli --email "$EMAIL" --role admin
    uvicorn app.main:app --port "$PORT" &
    ;;
  javascript)
    cd "$ROOT/api-javascript"
    npm run migrate --silent
    node src/cli.js --email "$EMAIL" --role admin
    node src/server.js > /dev/null &
    ;;
  *)
    echo "Unknown variant: $VARIANT" >&2
    exit 2
    ;;
esac
API_PID=$!
trap 'kill $API_PID 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  curl -sf "$BASE/health" > /dev/null && break
  sleep 1
done
curl -sf "$BASE/health" > /dev/null || { echo "The API did not start" >&2; exit 1; }

field() { python -c "import json, sys; print(json.load(sys.stdin)['$1'])"; }

TOKEN=$(curl -sf -X POST "$BASE/auth/token" -H 'Content-Type: application/json' \
  -d "{\"email\": \"$EMAIL\", \"password\": \"$USER_PASSWORD\"}" | field access_token)
AUTH="Authorization: Bearer $TOKEN"

ID=$(curl -sf -X POST "$BASE/tasks" -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"type": "example_experiment", "parameters": {"n": 200, "repetitions": 2}, "idempotency_key": "end-to-end"}' \
  | field id)
echo "Task $ID created by the API in $VARIANT"

cd "$ROOT"
python -m project_worker --once

TASK=$(curl -sf "$BASE/tasks/$ID" -H "$AUTH")
STATUS=$(echo "$TASK" | field status)
ROWS=$(echo "$TASK" | python -c "import json, sys; print(len(json.load(sys.stdin)['result']['rows']))")
echo "Status: $STATUS, rows in the result: $ROWS"
[ "$STATUS" = "completed" ] && [ "$ROWS" -gt 0 ]
echo "End-to-end test finished with the $VARIANT variant"
