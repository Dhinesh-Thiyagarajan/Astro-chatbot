#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
# Aradhana AstroAgent — one-command startup
# Usage: ./start.sh
# ─────────────────────────────────────────────────────────────
set -e

ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"

# ── Check prerequisites ────────────────────────────────────────
command -v python3 >/dev/null 2>&1 || { echo "ERROR: python3 not found"; exit 1; }
command -v node    >/dev/null 2>&1 || { echo "ERROR: node not found"; exit 1; }
command -v npm     >/dev/null 2>&1 || { echo "ERROR: npm not found"; exit 1; }

# ── Check .env ────────────────────────────────────────────────
if [ ! -f "$BACKEND/.env" ]; then
  echo "ERROR: $BACKEND/.env not found."
  echo "  Copy $BACKEND/.env.example to $BACKEND/.env and add your OPENAI_API_KEY."
  exit 1
fi

if grep -q "sk-placeholder" "$BACKEND/.env"; then
  echo "WARNING: OPENAI_API_KEY looks like a placeholder. Edit $BACKEND/.env before running."
fi

# ── Backend venv ──────────────────────────────────────────────
if [ ! -f "$BACKEND/venv/bin/python3" ]; then
  echo "→ Creating Python virtual environment..."
  python3 -m venv "$BACKEND/venv"
fi

echo "→ Installing backend dependencies..."
"$BACKEND/venv/bin/pip" install -q -r "$BACKEND/requirements.txt"

# ── Frontend deps ─────────────────────────────────────────────
if [ ! -d "$FRONTEND/node_modules" ]; then
  echo "→ Installing frontend dependencies..."
  npm --prefix "$FRONTEND" install --silent
fi

# ── Start backend ─────────────────────────────────────────────
echo "→ Starting backend on http://localhost:8000 ..."
"$BACKEND/venv/bin/uvicorn" app.main:app --port 8000 --reload \
  --app-dir "$BACKEND" &
BACKEND_PID=$!

# Wait for backend to be ready
echo -n "  Waiting for backend"
for i in $(seq 1 20); do
  if curl -sf http://localhost:8000/health >/dev/null 2>&1; then
    echo " ✓"
    break
  fi
  echo -n "."
  sleep 1
done

# ── Start frontend ────────────────────────────────────────────
echo "→ Starting frontend on http://localhost:5173 ..."
npm --prefix "$FRONTEND" run dev &
FRONTEND_PID=$!

echo ""
echo "╔══════════════════════════════════════════╗"
echo "║  Aradhana AstroAgent is running          ║"
echo "║  Frontend:  http://localhost:5173         ║"
echo "║  Backend:   http://localhost:8000         ║"
echo "║  API docs:  http://localhost:8000/docs    ║"
echo "║  Press Ctrl+C to stop both               ║"
echo "╚══════════════════════════════════════════╝"

# ── Cleanup on exit ───────────────────────────────────────────
trap "echo ''; echo 'Stopping...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM

wait
