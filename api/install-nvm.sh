#!/bin/bash

# Script para instalar Node.js usando NVM

echo "📦 Instalando NVM (Node Version Manager)..."

# Descargar e instalar NVM
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash

# Cargar NVM en la sesión actual
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"

echo ""
echo "📦 Instalando Node.js LTS..."

# Instalar Node.js LTS
nvm install --lts
nvm use --lts
nvm alias default node

echo ""
echo "✅ Node.js instalado:"
node --version
npm --version

echo ""
echo "📌 Cierra y vuelve a abrir la terminal, luego ejecuta:"
echo "   cd /home/jose/Documentos/yt"
echo "   ./start.sh"
echo ""
echo "   Verás 'JS runtimes: node' en los logs"
