#!/bin/bash

# Script para instalar Node.js globalmente (no con NVM)

echo "📦 Instalando Node.js globalmente desde NodeSource..."

# Instalar dependencias
curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -

# Instalar Node.js
sudo apt-get install -y nodejs

echo ""
echo "✅ Node.js instalado globalmente:"
node --version
npm --version
which node

echo ""
echo "📌 Reinicia la API con: ./start.sh"
echo "   Ahora Python podrá detectar Node.js automáticamente"
