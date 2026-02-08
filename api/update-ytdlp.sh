#!/bin/bash

# Script para actualizar yt-dlp a la última versión

echo "🔄 Actualizando yt-dlp..."

# Activar entorno virtual
source venv/bin/activate

# Actualizar yt-dlp
pip install --upgrade yt-dlp

# Mostrar versión
echo ""
echo "✅ yt-dlp actualizado a:"
yt-dlp --version

echo ""
echo "📌 Reinicia la API con: ./start.sh"
