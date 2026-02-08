#!/bin/bash
# Script de configuración automática de Cloudflare Tunnel
# Para API de YouTube Downloader

set -e  # Salir si hay errores

echo "═══════════════════════════════════════════════════════════"
echo "  🚀 CONFIGURACIÓN AUTOMÁTICA DE CLOUDFLARE TUNNEL"
echo "═══════════════════════════════════════════════════════════"
echo ""

# Variables de configuración
TUNNEL_NAME="ytdescarga-api"
HOSTNAME="apiytdescarga.host.com"
LOCAL_PORT="5000"
CLOUDFLARED_DIR="$HOME/.cloudflared"

# Colores para mensajes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Función para imprimir mensajes
print_step() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Verificar si cloudflared está instalado
echo "📦 Verificando instalación de cloudflared..."
if ! command -v cloudflared &> /dev/null; then
    echo "cloudflared no está instalado. Instalando..."
    
    # Detectar arquitectura
    ARCH=$(uname -m)
    if [ "$ARCH" = "x86_64" ]; then
        CLOUDFLARED_URL="https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb"
    elif [ "$ARCH" = "aarch64" ] || [ "$ARCH" = "arm64" ]; then
        CLOUDFLARED_URL="https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64.deb"
    else
        print_error "Arquitectura no soportada: $ARCH"
        exit 1
    fi
    
    wget -q $CLOUDFLARED_URL -O /tmp/cloudflared.deb
    sudo dpkg -i /tmp/cloudflared.deb
    rm /tmp/cloudflared.deb
    print_step "cloudflared instalado correctamente"
else
    print_step "cloudflared ya está instalado"
fi

# Verificar autenticación
echo ""
echo "🔐 Verificando autenticación con Cloudflare..."
if [ ! -f "$CLOUDFLARED_DIR/cert.pem" ]; then
    print_warning "No estás autenticado con Cloudflare"
    echo ""
    echo "Se abrirá tu navegador para autenticar."
    echo "Presiona Enter para continuar..."
    read
    
    cloudflared tunnel login
    
    if [ ! -f "$CLOUDFLARED_DIR/cert.pem" ]; then
        print_error "Autenticación fallida"
        exit 1
    fi
    print_step "Autenticación completada"
else
    print_step "Ya estás autenticado"
fi

# Verificar si el túnel ya existe
echo ""
echo "🔍 Verificando túnel existente..."
EXISTING_TUNNEL=$(cloudflared tunnel list 2>/dev/null | grep "$TUNNEL_NAME" | awk '{print $1}')

if [ -z "$EXISTING_TUNNEL" ]; then
    echo "📡 Creando nuevo túnel: $TUNNEL_NAME"
    cloudflared tunnel create $TUNNEL_NAME
    print_step "Túnel creado"
else
    print_warning "El túnel '$TUNNEL_NAME' ya existe (ID: $EXISTING_TUNNEL)"
    echo "¿Deseas eliminarlo y crear uno nuevo? (s/n)"
    read -r response
    if [[ "$response" =~ ^[Ss]$ ]]; then
        cloudflared tunnel delete $TUNNEL_NAME
        cloudflared tunnel create $TUNNEL_NAME
        print_step "Túnel recreado"
    else
        print_step "Usando túnel existente"
    fi
fi

# Obtener ID del túnel
TUNNEL_ID=$(cloudflared tunnel list 2>/dev/null | grep "$TUNNEL_NAME" | awk '{print $1}')

if [ -z "$TUNNEL_ID" ]; then
    print_error "No se pudo obtener el ID del túnel"
    exit 1
fi

print_step "ID del túnel: $TUNNEL_ID"

# Crear archivo de configuración
echo ""
echo "📝 Creando archivo de configuración..."
CONFIG_FILE="$CLOUDFLARED_DIR/config.yml"

cat > "$CONFIG_FILE" <<EOF
tunnel: $TUNNEL_ID
credentials-file: $CLOUDFLARED_DIR/$TUNNEL_ID.json

ingress:
  - hostname: $HOSTNAME
    service: http://localhost:$LOCAL_PORT
  - service: http_status:404
EOF

print_step "Archivo de configuración creado: $CONFIG_FILE"

# Configurar DNS
echo ""
echo "🌐 Configurando DNS en Cloudflare..."
cloudflared tunnel route dns $TUNNEL_NAME $HOSTNAME 2>/dev/null || print_warning "El registro DNS puede ya existir"
print_step "DNS configurado para: $HOSTNAME"

# Crear script de inicio
echo ""
echo "📄 Creando script de inicio..."
START_SCRIPT="$HOME/ytdescarga-api/start-tunnel.sh"

cat > "$START_SCRIPT" <<'EOF'
#!/bin/bash
# Script para iniciar el túnel de Cloudflare

echo "🚀 Iniciando túnel de Cloudflare..."
cloudflared tunnel run ytdescarga-api
EOF

chmod +x "$START_SCRIPT"
print_step "Script de inicio creado: $START_SCRIPT"

# Crear servicio systemd
echo ""
echo "⚙️ ¿Deseas configurar el túnel como servicio del sistema (se inicia automáticamente)? (s/n)"
read -r response
if [[ "$response" =~ ^[Ss]$ ]]; then
    echo "Configurando servicio systemd..."
    
    sudo cloudflared service install
    
    # Asegurarse de que use el archivo de configuración correcto
    sudo systemctl enable cloudflared
    
    print_step "Servicio configurado. Se iniciará automáticamente al reiniciar"
    
    echo ""
    echo "¿Deseas iniciar el servicio ahora? (s/n)"
    read -r response2
    if [[ "$response2" =~ ^[Ss]$ ]]; then
        sudo systemctl start cloudflared
        print_step "Servicio iniciado"
    fi
else
    print_warning "No se configuró como servicio. Deberás iniciar el túnel manualmente"
fi

# Resumen
echo ""
echo "═══════════════════════════════════════════════════════════"
echo "  ✅ CONFIGURACIÓN COMPLETADA"
echo "═══════════════════════════════════════════════════════════"
echo ""
echo "📊 Resumen:"
echo "   • Túnel: $TUNNEL_NAME"
echo "   • ID: $TUNNEL_ID"
echo "   • Dominio: $HOSTNAME"
echo "   • Puerto local: $LOCAL_PORT"
echo ""
echo "🚀 Para iniciar el túnel manualmente:"
echo "   cloudflared tunnel run $TUNNEL_NAME"
echo ""
echo "   O ejecuta:"
echo "   $START_SCRIPT"
echo ""
echo "📋 Comandos útiles:"
echo "   • Ver estado: sudo systemctl status cloudflared"
echo "   • Ver logs: sudo journalctl -u cloudflared -f"
echo "   • Reiniciar: sudo systemctl restart cloudflared"
echo "   • Detener: sudo systemctl stop cloudflared"
echo ""
echo "🌐 Tu API estará disponible en:"
echo "   https://$HOSTNAME"
echo ""
echo "⚠️  Recuerda iniciar la API de Python en el puerto $LOCAL_PORT"
echo "    cd ~/ytdescarga-api && ./start.sh"
echo ""
echo "═══════════════════════════════════════════════════════════"
