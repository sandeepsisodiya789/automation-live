#!/bin/bash

set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "[+] Starting Automation Live..."

# -------------------------
# Backend environment
# -------------------------

if [ ! -d "$ROOT_DIR/backend/venv" ]; then
    echo "[+] Creating Python virtual environment..."
    python3 -m venv "$ROOT_DIR/backend/venv"
fi

echo "[+] Installing backend dependencies..."
"$ROOT_DIR/backend/venv/bin/pip" install -q -r "$ROOT_DIR/requirements.txt"

# -------------------------
# Frontend dependencies
# -------------------------

if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
    echo "[+] Installing frontend dependencies..."
    cd "$ROOT_DIR/frontend"
    npm install
fi

# -------------------------
# Demo target
# -------------------------

echo "[+] Starting demo target on :9000..."

cd "$ROOT_DIR/test-target"

python3 mock_server.py > "$ROOT_DIR/test-target.log" 2>&1 &
echo $! > "$ROOT_DIR/test-target.pid"

# -------------------------
# Backend
# -------------------------

echo "[+] Starting backend on :8000..."

cd "$ROOT_DIR"

"$ROOT_DIR/backend/venv/bin/python" -m uvicorn \
    backend.app.main:app \
    --host 127.0.0.1 \
    --port 8000 \
    > "$ROOT_DIR/backend.log" 2>&1 &

echo $! > "$ROOT_DIR/backend.pid"

# -------------------------
# Frontend
# -------------------------

echo "[+] Starting frontend on :5173..."

cd "$ROOT_DIR/frontend"

npm run dev -- --host 127.0.0.1 > "$ROOT_DIR/frontend.log" 2>&1 &

echo $! > "$ROOT_DIR/frontend.pid"

sleep 3

echo ""
echo "======================================"
echo " Automation Live is running"
echo "======================================"
echo ""
echo " Dashboard : http://127.0.0.1:5173"
echo " API       : http://127.0.0.1:8000"
echo " API Docs  : http://127.0.0.1:8000/docs"
echo " Demo      : http://127.0.0.1:9000"
echo ""
echo "======================================"
