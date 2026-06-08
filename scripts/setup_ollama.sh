#!/usr/bin/env bash
# Script de setup do Ollama para ambiente local
set -euo pipefail

echo "=== Setup Ollama para Agents-PSI ==="

# Verifica se Ollama está instalado
if ! command -v ollama &> /dev/null; then
    echo "Instalando Ollama..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        curl -fsSL https://ollama.com/install.sh | sh
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        brew install ollama
    else
        echo "Sistema operacional não suportado. Instale manualmente: https://ollama.com"
        exit 1
    fi
fi

MODEL=${OLLAMA_MODEL:-llama3.1:8b}

echo "Verificando se o modelo $MODEL já foi baixado..."
if ollama list | grep -q "$MODEL"; then
    echo "Modelo $MODEL já está disponível localmente."
else
    echo "Baixando modelo $MODEL..."
    ollama pull "$MODEL"
fi

echo ""
echo "=== Ollama pronto ==="
echo "Para testar: ollama run $MODEL"
echo ""
echo "Para usar com o Docker, o Ollama precisa estar rodando."
echo "Se estiver usando Linux: sudo systemctl start ollama"
echo "Se estiver usando macOS: ollama serve"
