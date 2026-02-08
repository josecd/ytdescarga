#!/bin/bash
# Script para iniciar la API

echo "🚀 Iniciando API de YouTube Downloader..."

# Cargar NVM si existe
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# Verificar Node.js
if command -v node &> /dev/null; then
    echo "✅ Node.js detectado: $(node --version)"
else
    echo "⚠️  Node.js no encontrado - algunos videos pueden fallar"
fi

# Activar entorno virtual
source venv/bin/activate

# Iniciar API
python3 app.py
