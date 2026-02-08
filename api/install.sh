#!/bin/bash
# Script de instalación para Ubuntu

echo "🔧 Instalando dependencias..."

# Actualizar sistema
sudo apt update

# Instalar Python y pip
sudo apt install -y python3 python3-pip python3-venv

# Instalar ffmpeg (necesario para conversión de audio)
sudo apt install -y ffmpeg

# Crear entorno virtual
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias de Python
pip install -r requirements.txt

echo "✅ Instalación completada"
echo ""
echo "Para iniciar la API:"
echo "  source venv/bin/activate"
echo "  python3 app.py"
