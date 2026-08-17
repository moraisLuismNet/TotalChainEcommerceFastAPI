#!/bin/bash

echo "=== TotalChainEcommerceFastAPI Start ==="
echo ""

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# 1. OpenWA Docker
if docker ps --format '{{.Names}}' 2>/dev/null | grep -qi "openwa"; then
    echo "[OK] OpenWA Docker is now running"
else
    for dir in "$HOME/OpenWA" "$SCRIPT_DIR/../OpenWA" "/c/OpenWA" "/d/OpenWA"; do
        if [ -f "$dir/docker-compose.yml" ] || [ -f "$dir/docker-compose.yaml" ]; then
            OPENWA_DIR="$dir"
            break
        fi
    done

    if [ -z "$OPENWA_DIR" ]; then
        echo "[...] OpenWA not found. Cloning in $SCRIPT_DIR/../OpenWA ..."
        cd "$SCRIPT_DIR/.."
        git clone https://github.com/rmyndharis/OpenWA.git
        OPENWA_DIR="$SCRIPT_DIR/../OpenWA"
        echo "[OK] OpenWA cloned"
    fi

    echo "[...] Starting OpenWA Docker from: $OPENWA_DIR"
    cd "$OPENWA_DIR" && docker compose up -d && cd - > /dev/null
    echo "[OK] OpenWA Docker up"
fi

# 2. Start API
echo "[...] Starting TotalChainEcommerceFastAPI..."
cd "$SCRIPT_DIR"
uvicorn src.main:app --reload --port 5000 &
API_PID=$!

for i in $(seq 1 30); do
    if curl -s http://localhost:5000/api-docs > /dev/null 2>&1; then
        echo "[OK] API running in http://localhost:5000"
        echo "[OK] Swagger UI at http://localhost:5000/api-docs"
        echo "[...] Opening browser..."
        (
            if command -v xdg-open > /dev/null 2>&1; then
                xdg-open "http://localhost:5000/api-docs" > /dev/null 2>&1 &
            elif command -v open > /dev/null 2>&1; then
                open "http://localhost:5000/api-docs" > /dev/null 2>&1 &
            elif command -v explorer.exe > /dev/null 2>&1 && [ -n "$WINDIR" ]; then
                explorer.exe "http://localhost:5000/api-docs" > /dev/null 2>&1 &
            elif command -v powershell.exe > /dev/null 2>&1; then
                powershell.exe -NoProfile -Command "Start-Process 'http://localhost:5000/api-docs'" > /dev/null 2>&1 &
            fi
        ) > /dev/null 2>&1 &
        echo "[OK] Browser opened"
        break
    fi
    sleep 1
done

wait $API_PID
