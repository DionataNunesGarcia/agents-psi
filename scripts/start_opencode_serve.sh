#!/usr/bin/env bash
# Inicia o opencode serve como backend LLM para os agentes
set -euo pipefail

PORT=${OPENSE_LM_PORT:-11500}
echo "=== Iniciando opencode serve na porta $PORT ==="
echo "Modelo: opencode-go/deepseek-v4-flash"
echo ""

if pgrep -f "opencode serve" > /dev/null 2>&1; then
    echo "opencode serve já está rodando."
    exit 0
fi

opencode serve --port "$PORT" --hostname 127.0.0.1 --log-level INFO
