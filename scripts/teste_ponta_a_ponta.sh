#!/usr/bin/env bash
# Teste de ponta a ponta sem Docker: migrações, API, criação de uma tarefa e execução pelo worker.
#
# Uso: scripts/teste_ponta_a_ponta.sh python|javascript
#
# Precisa de DATABASE_URL a apontar para uma base de dados PostgreSQL vazia (é usada só para
# este teste), da variante escolhida instalada (pip install -e ./api-python ou npm ci em
# api-javascript) e do worker instalado (pip install -e ./ds -e ./worker).
set -euo pipefail

VARIANTE="${1:?indicar a variante: python ou javascript}"
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
PORTA="${PORTA:-8000}"
BASE="http://localhost:${PORTA}/api/v1"
export PORTA
export CHAVE_SECRETA="${CHAVE_SECRETA:-chave-apenas-para-o-teste-de-ponta-a-ponta}"
export PALAVRA_PASSE="palavra-do-teste"
EMAIL="admin@exemplo.pt"

case "$VARIANTE" in
  python)
    cd "$RAIZ/api-python"
    alembic upgrade head
    python -m app.cli --email "$EMAIL" --papel administrador
    uvicorn app.main:app --port "$PORTA" &
    ;;
  javascript)
    cd "$RAIZ/api-javascript"
    npm run migrar --silent
    node src/cli.js --email "$EMAIL" --papel administrador
    node src/servidor.js > /dev/null &
    ;;
  *)
    echo "Variante desconhecida: $VARIANTE" >&2
    exit 2
    ;;
esac
PID_API=$!
trap 'kill $PID_API 2>/dev/null || true' EXIT

for _ in $(seq 1 30); do
  curl -sf "$BASE/saude" > /dev/null && break
  sleep 1
done
curl -sf "$BASE/saude" > /dev/null || { echo "A API não arrancou" >&2; exit 1; }

campo() { python3 -c "import json, sys; print(json.load(sys.stdin)['$1'])"; }

TOKEN=$(curl -sf -X POST "$BASE/auth/token" -H 'Content-Type: application/json' \
  -d "{\"email\": \"$EMAIL\", \"palavra_passe\": \"$PALAVRA_PASSE\"}" | campo access_token)
AUTH="Authorization: Bearer $TOKEN"

ID=$(curl -sf -X POST "$BASE/tarefas" -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"tipo": "experiencia_exemplo", "parametros": {"n": 200, "repeticoes": 2}, "chave_idempotencia": "ponta-a-ponta"}' \
  | campo id)
echo "Tarefa $ID criada pela API em $VARIANTE"

cd "$RAIZ"
python3 -m projeto_worker --uma-vez

TAREFA=$(curl -sf "$BASE/tarefas/$ID" -H "$AUTH")
ESTADO=$(echo "$TAREFA" | campo estado)
LINHAS=$(echo "$TAREFA" | python3 -c "import json, sys; print(len(json.load(sys.stdin)['resultado']['linhas']))")
echo "Estado: $ESTADO, linhas no resultado: $LINHAS"
[ "$ESTADO" = "concluida" ] && [ "$LINHAS" -gt 0 ]
echo "Teste de ponta a ponta concluído com a variante $VARIANTE"
