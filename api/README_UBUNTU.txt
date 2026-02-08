═══════════════════════════════════════════════════════════════════
  CONFIGURAR API EN UBUNTU + CLOUDFLARE TUNNEL
═══════════════════════════════════════════════════════════════════

📦 PASO 1: SUBIR API A UBUNTU
═══════════════════════════════════════════════════════════════════

1. Sube la carpeta "api/" a tu servidor Ubuntu:
   
   scp -r api/ usuario@tu-servidor-ubuntu:~/ytdescarga-api/

2. O clona desde GitHub si lo subes ahí

3. Conéctate al servidor:
   
   ssh usuario@tu-servidor-ubuntu


═══════════════════════════════════════════════════════════════════
📋 PASO 2: INSTALAR EN UBUNTU
═══════════════════════════════════════════════════════════════════

cd ~/ytdescarga-api/
chmod +x install.sh start.sh
./install.sh

Esto instalará:
- Python 3
- ffmpeg
- Flask y yt-dlp


═══════════════════════════════════════════════════════════════════
🚀 PASO 3: PROBAR LA API LOCALMENTE
═══════════════════════════════════════════════════════════════════

./start.sh

Verás:
🚀 API iniciada en puerto 5000
📁 Descargas en: /home/usuario/ytdescarga-api/downloads

Prueba en otra terminal:
curl http://localhost:5000/health

Debería devolver: {"status":"ok","service":"yt-dlp-api"}


═══════════════════════════════════════════════════════════════════
☁️ PASO 4: CONFIGURAR CLOUDFLARE TUNNEL
═══════════════════════════════════════════════════════════════════

1. Instalar cloudflared en Ubuntu:

   wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
   sudo dpkg -i cloudflared-linux-amd64.deb

2. Autenticar con Cloudflare:

   cloudflared tunnel login

   Se abrirá un navegador para autorizar

3. Crear túnel:

   cloudflared tunnel create ytdescarga-api

   Guarda el TUNNEL_ID que aparece

4. Crear archivo de configuración:

   nano ~/.cloudflared/config.yml

   Pega esto (cambia TUNNEL_ID):

   tunnel: TUNNEL_ID_QUE_TE_DIERON
   credentials-file: /home/tu-usuario/.cloudflared/TUNNEL_ID.json

   ingress:
     - hostname: ytapi.host.com
       service: http://localhost:5000
     - service: http_status:404

5. Configurar DNS en Cloudflare:

   cloudflared tunnel route dns ytdescarga-api ytapi.host.com

   O manualmente en Cloudflare Dashboard:
   - Ve a DNS
   - Añade registro CNAME:
     Nombre: ytapi
     Target: TUNNEL_ID.cfargotunnel.com
     Proxied: ✅


═══════════════════════════════════════════════════════════════════
🔄 PASO 5: INICIAR TÚNEL Y API
═══════════════════════════════════════════════════════════════════

1. Iniciar API (en una terminal):

   cd ~/ytdescarga-api/
   ./start.sh

2. Iniciar túnel (en otra terminal):

   cloudflared tunnel run ytdescarga-api

3. Probar desde internet:

   curl https://ytapi.host.com/health

   Debería devolver: {"status":"ok","service":"yt-dlp-api"}


═══════════════════════════════════════════════════════════════════
⚙️ PASO 6: EJECUTAR COMO SERVICIO (OPCIONAL)
═══════════════════════════════════════════════════════════════════

Para que se inicie automáticamente:

1. Crear servicio de la API:

   sudo nano /etc/systemd/system/ytdescarga-api.service

   Pega:

   [Unit]
   Description=YouTube Downloader API
   After=network.target

   [Service]
   Type=simple
   User=tu-usuario
   WorkingDirectory=/home/tu-usuario/ytdescarga-api
   ExecStart=/home/tu-usuario/ytdescarga-api/venv/bin/python3 app.py
   Restart=always

   [Install]
   WantedBy=multi-user.target

2. Crear servicio del túnel:

   sudo cloudflared service install

3. Iniciar servicios:

   sudo systemctl start ytdescarga-api
   sudo systemctl start cloudflared
   sudo systemctl enable ytdescarga-api
   sudo systemctl enable cloudflared


═══════════════════════════════════════════════════════════════════
🌐 PASO 7: ACTUALIZAR FRONTEND EN HOSTGATOR
═══════════════════════════════════════════════════════════════════

Edita app.js en HostGator y cambia la URL de la API:

Busca la línea donde se hace fetch a download.php y cámbiala a:

const API_URL = 'https://ytapi.host.com';

Luego en la función de descarga:

const response = await fetch(`${API_URL}/download`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        url: videoUrl,
        format: format,
        quality: quality
    })
});

Y para descargar el archivo:

href="${API_URL}/file/${encodeURIComponent(filename)}"


═══════════════════════════════════════════════════════════════════
✅ VERIFICACIÓN FINAL
═══════════════════════════════════════════════════════════════════

1. API funcionando: https://ytapi.host.com/health
2. Frontend funcionando: https://ytdescarga.host.com
3. Descarga un video de prueba

Si todo funciona, ¡listo! 🎉


═══════════════════════════════════════════════════════════════════
🔧 COMANDOS ÚTILES
═══════════════════════════════════════════════════════════════════

# Ver logs de la API:
sudo journalctl -u ytdescarga-api -f

# Ver logs del túnel:
sudo journalctl -u cloudflared -f

# Reiniciar servicios:
sudo systemctl restart ytdescarga-api
sudo systemctl restart cloudflared

# Ver estado:
sudo systemctl status ytdescarga-api
sudo systemctl status cloudflared

# Listar archivos en API:
curl https://ytapi.host.com/list


═══════════════════════════════════════════════════════════════════
📊 VENTAJAS DE ESTA ARQUITECTURA
═══════════════════════════════════════════════════════════════════

✅ Frontend ligero en HostGator (solo HTML/CSS/JS)
✅ API poderosa en Ubuntu sin restricciones
✅ Túnel seguro con Cloudflare (HTTPS gratuito)
✅ Escalable (puedes mover la API a otro servidor)
✅ Sin limitaciones de hosting compartido
✅ Logs centralizados en el servidor API


═══════════════════════════════════════════════════════════════════
