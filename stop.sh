#!/bin/bash

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "[+] Stopping Automation Live..."

stop_pidfile() {
    PIDFILE="$1"

    if [ -f "$PIDFILE" ]; then
        PID=$(cat "$PIDFILE")

        if kill -0 "$PID" 2>/dev/null; then
            kill "$PID" 2>/dev/null || true
            echo "[+] Stopped PID $PID"
        fi

        rm -f "$PIDFILE"
    fi
}

# Stop processes tracked by PID files
stop_pidfile "$ROOT_DIR/backend.pid"
stop_pidfile "$ROOT_DIR/frontend.pid"
stop_pidfile "$ROOT_DIR/test-target.pid"

# Fallback: stop anything listening on our project ports
for PORT in 8000 5173 9000; do
    PIDS=$(lsof -ti :"$PORT" 2>/dev/null || true)

    if [ -n "$PIDS" ]; then
        echo "[+] Stopping process(es) on port $PORT..."
        kill $PIDS 2>/dev/null || true
    fi
done

# Give processes a moment to exit
sleep 1

echo "[+] Automation Live stopped."
