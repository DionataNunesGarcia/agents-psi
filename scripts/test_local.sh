#!/usr/bin/env bash
# Script para rodar testes locais do Agents-PSI
set -euo pipefail

echo "=== Agents-PSI — Suite de Testes Locais ==="

echo ""
echo "--- Instalando dependências de desenvolvimento ---"
pip install -e hermes_core[dev]
pip install -e gateways/telegram[dev]

echo ""
echo "--- Rodando testes do Hermes Core ---"
cd hermes_core
python -m pytest tests/ -v --tb=short --cov=src --cov-report=term-missing
cd ..

echo ""
echo "--- Rodando testes do Telegram Gateway ---"
cd gateways/telegram
python -m pytest tests/ -v --tb=short
cd ..

echo ""
echo "=== Testes concluídos ==="
