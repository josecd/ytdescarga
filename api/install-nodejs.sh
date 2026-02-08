#!/bin/bash

# Script para instalar Node.js (necesario para resolver challenges de YouTube)

echo "📦 Instalando Node.js..."

# Instalar Node.js
sudo apt update
sudo apt install -y nodejs npm

# Verificar instalación
echo ""
echo "✅ Node.js instalado:"
node --version
npm --version

echo ""
echo "📌 Reinicia la API con: ./start.sh"
echo "   Node.js ayudará a resolver los challenges de firma de YouTube"
