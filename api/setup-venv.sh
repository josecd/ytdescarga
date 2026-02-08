#!/bin/bash
# Script para configurar entorno virtual de la API

cd /home/jose/Documentos/yt

echo "🔧 Creando entorno virtual..."
python3 -m venv venv

echo "📦 Instalando dependencias..."
source venv/bin/activate
pip install --upgrade pip
pip install flask flask-cors yt-dlp

echo "✅ Entorno virtual configurado"
echo "📍 Ubicación: /home/jose/Documentos/yt/venv"
echo ""
echo "Para activarlo manualmente: source venv/bin/activate"
