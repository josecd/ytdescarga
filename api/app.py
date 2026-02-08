#!/usr/bin/env python3
"""
API para descargar videos de YouTube
Para ejecutar en Ubuntu con Cloudflare Tunnel
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import yt_dlp
import os
import time
import threading
from pathlib import Path
import subprocess
import uuid
import json

app = Flask(__name__)
CORS(app)  # Permitir requests desde cualquier dominio

# Configuración
DOWNLOADS_DIR = Path(__file__).parent / 'downloads'
MAX_FILE_AGE = 1800  # 30 minutos
PORT = 5000

# Sistema de jobs para procesamiento asíncrono
jobs = {}  # {job_id: {status, progress, filename, error, title, filesize}}

# Agregar Node.js al PATH si existe (necesario para yt-dlp)
nvm_node_path = Path.home() / '.nvm' / 'versions' / 'node'
if nvm_node_path.exists():
    # Encontrar la versión más reciente de Node.js
    node_versions = sorted(nvm_node_path.glob('v*'))
    if node_versions:
        latest_node = node_versions[-1] / 'bin'
        current_path = os.environ.get('PATH', '')
        if str(latest_node) not in current_path:
            os.environ['PATH'] = f"{latest_node}:{current_path}"
            print(f"[INFO] Node.js agregado al PATH: {latest_node}")

# Crear directorio de descargas
DOWNLOADS_DIR.mkdir(exist_ok=True)

def cleanup_old_files():
    """Limpia archivos antiguos"""
    try:
        now = time.time()
        for file in DOWNLOADS_DIR.glob('*'):
            if file.is_file():
                if now - file.stat().st_mtime >= MAX_FILE_AGE:
                    file.unlink()
    except Exception as e:
        print(f"Error cleaning files: {e}")

def schedule_cleanup():
    """Ejecuta limpieza periódica"""
    while True:
        cleanup_old_files()
        time.sleep(300)  # Cada 5 minutos

# Iniciar thread de limpieza
cleanup_thread = threading.Thread(target=schedule_cleanup, daemon=True)
cleanup_thread.start()

@app.route('/health', methods=['GET'])
def health():
    """Endpoint de salud"""
    return jsonify({'status': 'ok', 'service': 'yt-dlp-api'})

def process_download(job_id, url, format_type, quality):
    """Procesa la descarga en background"""
    try:
        jobs[job_id]['status'] = 'downloading'
        jobs[job_id]['progress'] = 'Descargando video...'
        
        # Generar nombre único
        start_time = time.time()
        filename = f"yt_{int(start_time)}_{os.urandom(4).hex()}"
        output_path = DOWNLOADS_DIR / filename
        
        # Configurar yt-dlp
        cookies_file = Path(__file__).parent / 'youtube_cookies.txt'
        
        # Buscar Node.js explícitamente
        node_path = None
        nvm_node_path = Path.home() / '.nvm' / 'versions' / 'node'
        if nvm_node_path.exists():
            node_versions = sorted(nvm_node_path.glob('v*'))
            if node_versions:
                node_path = str(node_versions[-1] / 'bin' / 'node')
        
        ydl_opts = {
            'outtmpl': str(output_path) + '.%(ext)s',
            'quiet': False,
            'no_warnings': False,
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'ignoreerrors': False,
            'verbose': True,
        }
        
        if node_path:
            ydl_opts['exec_cmd'] = {'node': node_path}
            print(f"[DEBUG] Configurando Node.js: {node_path}")
        
        if cookies_file.exists():
            ydl_opts['cookiefile'] = str(cookies_file)
            print(f"[DEBUG] Usando archivo de cookies: {cookies_file}")
        
        if format_type == 'mp4':
            if quality == '720p':
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]/bestvideo+bestaudio/best'
            elif quality == '1080p':
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]/bestvideo+bestaudio/best'
            else:
                ydl_opts['format'] = 'bestvideo+bestaudio/best'
            
            ydl_opts['merge_output_format'] = 'mp4'
        else:
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        
        # Descargar
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            formats = info.get('formats', [])
            if not formats or all(f.get('vcodec') == 'none' and f.get('acodec') == 'none' for f in formats):
                jobs[job_id]['status'] = 'error'
                jobs[job_id]['error'] = 'Este video no tiene formatos descargables'
                return
            
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'Video')
        
        # Encontrar archivo descargado
        files = list(DOWNLOADS_DIR.glob(f"{filename}.*"))
        if not files:
            jobs[job_id]['status'] = 'error'
            jobs[job_id]['error'] = 'Archivo no encontrado'
            return
        
        downloaded_file = files[0]
        filesize = downloaded_file.stat().st_size
        
        if filesize == 0:
            downloaded_file.unlink()
            jobs[job_id]['status'] = 'error'
            jobs[job_id]['error'] = 'Archivo vacío'
            return
        
        # Si es MP4, recodificar a H.264
        if format_type == 'mp4' and downloaded_file.suffix == '.mp4':
            jobs[job_id]['status'] = 'encoding'
            jobs[job_id]['progress'] = 'Recodificando a H.264...'
            print(f"[INFO] Recodificando a H.264 para compatibilidad con QuickTime/iOS/Android...")
            temp_output = DOWNLOADS_DIR / f"{filename}_h264.mp4"
            
            try:
                result = subprocess.run([
                    'ffmpeg', '-y', '-i', str(downloaded_file),
                    '-c:v', 'libx264',
                    '-preset', 'fast',
                    '-crf', '23',
                    '-c:a', 'aac',
                    '-b:a', '192k',
                    '-movflags', '+faststart',
                    str(temp_output)
                ], capture_output=True, text=True, timeout=600)
                
                if result.returncode == 0 and temp_output.exists() and temp_output.stat().st_size > 0:
                    downloaded_file.unlink()
                    temp_output.rename(downloaded_file)
                    filesize = downloaded_file.stat().st_size
                    print(f"[SUCCESS] Video recodificado exitosamente: {filesize} bytes")
                else:
                    print(f"[WARNING] Error en recodificación, usando archivo original: {result.stderr}")
                    if temp_output.exists():
                        temp_output.unlink()
            except Exception as e:
                print(f"[WARNING] No se pudo recodificar: {e}")
                if temp_output.exists():
                    temp_output.unlink()
        
        # Completado
        jobs[job_id]['status'] = 'completed'
        jobs[job_id]['progress'] = 'Listo para descargar'
        jobs[job_id]['filename'] = downloaded_file.name
        jobs[job_id]['title'] = title
        jobs[job_id]['filesize'] = filesize
        jobs[job_id]['duration'] = round(time.time() - start_time, 2)
        
    except Exception as e:
        jobs[job_id]['status'] = 'error'
        jobs[job_id]['error'] = str(e)
        print(f"[ERROR] Job {job_id}: {e}")

@app.route('/download', methods=['POST'])
def download_video():
    """Inicia descarga asíncrona de video de YouTube"""
    try:
        data = request.json
        url = data.get('url')
        format_type = data.get('format', 'mp4')
        quality = data.get('quality', '720p')
        
        if not url:
            return jsonify({'success': False, 'error': 'URL requerida'}), 400
        
        # Validar URL de YouTube
        if 'youtube.com' not in url and 'youtu.be' not in url:
            return jsonify({'success': False, 'error': 'URL de YouTube inválida'}), 400
        
        # Crear job
        job_id = str(uuid.uuid4())
        jobs[job_id] = {
            'status': 'queued',
            'progress': 'En cola...',
            'filename': None,
            'error': None,
            'title': None,
            'filesize': None,
            'duration': None
        }
        
        # Iniciar procesamiento en background
        thread = threading.Thread(target=process_download, args=(job_id, url, format_type, quality), daemon=True)
        thread.start()
        
        return jsonify({
            'success': True,
            'job_id': job_id,
            'message': 'Descarga iniciada'
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/status/<job_id>', methods=['GET'])
def check_status(job_id):
    """Verifica el estado de un job"""
    if job_id not in jobs:
        return jsonify({'success': False, 'error': 'Job no encontrado'}), 404
    
    job = jobs[job_id]
    response = {
        'success': True,
        'status': job['status'],
        'progress': job['progress']
    }
    
    if job['status'] == 'completed':
        response['filename'] = job['filename']
        response['title'] = job['title']
        response['filesize'] = job['filesize']
        response['duration'] = job['duration']
    elif job['status'] == 'error':
        response['error'] = job['error']
    
    return jsonify(response)

# Mantener el antiguo endpoint por compatibilidad pero deprecated
@app.route('/download_sync', methods=['POST'])
def download_video_sync():
    """Descarga video de YouTube (sincrónico - deprecated)"""
    try:
        data = request.json
        url = data.get('url')
        format_type = data.get('format', 'mp4')
        quality = data.get('quality', '720p')
        
        if not url:
            return jsonify({'success': False, 'error': 'URL requerida'}), 400
        
        # Validar URL de YouTube
        if 'youtube.com' not in url and 'youtu.be' not in url:
            return jsonify({'success': False, 'error': 'URL de YouTube inválida'}), 400
        
        # Generar nombre único
        start_time = time.time()
        filename = f"yt_{int(start_time)}_{os.urandom(4).hex()}"
        output_path = DOWNLOADS_DIR / filename
        
        # Configurar yt-dlp
        cookies_file = Path(__file__).parent / 'youtube_cookies.txt'
        
        # Buscar Node.js explícitamente
        node_path = None
        nvm_node_path = Path.home() / '.nvm' / 'versions' / 'node'
        if nvm_node_path.exists():
            node_versions = sorted(nvm_node_path.glob('v*'))
            if node_versions:
                node_path = str(node_versions[-1] / 'bin' / 'node')
        
        ydl_opts = {
            'outtmpl': str(output_path) + '.%(ext)s',
            'quiet': False,  # Mostrar mensajes para debug
            'no_warnings': False,  # Mostrar warnings
            'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'ignoreerrors': False,  # No ignorar errores
            'verbose': True,  # Modo verbose para debug
        }
        
        # Especificar ejecutable de Node.js si existe
        if node_path:
            ydl_opts['exec_cmd'] = {'node': node_path}
            print(f"[DEBUG] Configurando Node.js: {node_path}")
        
        # Usar archivo de cookies si existe
        if cookies_file.exists():
            ydl_opts['cookiefile'] = str(cookies_file)
            print(f"[DEBUG] Usando archivo de cookies: {cookies_file}")
        else:
            print(f"[WARNING] Archivo de cookies no encontrado en: {cookies_file}")
        
        if format_type == 'mp4':
            # Opciones para video con selección de calidad
            if quality == '720p':
                # Intentar 720p, fallback a mejor disponible
                ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]/bestvideo+bestaudio/best'
            elif quality == '1080p':
                # Intentar 1080p, fallback a mejor disponible  
                ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]/bestvideo+bestaudio/best'
            else:
                # Mejor calidad disponible
                ydl_opts['format'] = 'bestvideo+bestaudio/best'
            
            ydl_opts['merge_output_format'] = 'mp4'
        else:
            # Opciones para audio MP3
            ydl_opts['format'] = 'bestaudio/best'
            ydl_opts['postprocessors'] = [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        
        # Descargar
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                # Verificar que haya formatos disponibles
                formats = info.get('formats', [])
                if not formats or all(f.get('vcodec') == 'none' and f.get('acodec') == 'none' for f in formats):
                    return jsonify({
                        'success': False, 
                        'error': 'Este video no tiene formatos descargables. Puede estar restringido, eliminado o ser contenido exclusivo de miembros.'
                    }), 400
                
                # Ahora sí descargar
                info = ydl.extract_info(url, download=True)
                title = info.get('title', 'Video')
        except yt_dlp.utils.ExtractorError as e:
            error_msg = str(e)
            if 'Requested format is not available' in error_msg:
                return jsonify({
                    'success': False,
                    'error': 'Este video no está disponible para descarga. Puede ser contenido restringido, privado o regional.'
                }), 400
            elif 'Only images are available' in error_msg:
                return jsonify({
                    'success': False,
                    'error': 'Este contenido solo tiene imágenes, no tiene video/audio descargable.'
                }), 400
            else:
                return jsonify({'success': False, 'error': f'Error de YouTube: {error_msg}'}), 500
        
        # Encontrar archivo descargado
        files = list(DOWNLOADS_DIR.glob(f"{filename}.*"))
        if not files:
            return jsonify({'success': False, 'error': 'Archivo no encontrado'}), 500
        
        downloaded_file = files[0]
        filesize = downloaded_file.stat().st_size
        
        # Verificar que el archivo no esté vacío
        if filesize == 0:
            downloaded_file.unlink()  # Eliminar archivo vacío
            return jsonify({'success': False, 'error': 'The downloaded file is empty'}), 500
        
        # Si es MP4, recodificar a H.264 para compatibilidad universal
        if format_type == 'mp4' and downloaded_file.suffix == '.mp4':
            print(f"[INFO] Recodificando a H.264 para compatibilidad con QuickTime/iOS/Android...")
            temp_output = DOWNLOADS_DIR / f"{filename}_h264.mp4"
            
            try:
                import subprocess
                result = subprocess.run([
                    'ffmpeg', '-y', '-i', str(downloaded_file),
                    '-c:v', 'libx264',
                    '-preset', 'fast',
                    '-crf', '23',
                    '-c:a', 'aac',
                    '-b:a', '192k',
                    '-movflags', '+faststart',
                    str(temp_output)
                ], capture_output=True, text=True, timeout=600)
                
                if result.returncode == 0 and temp_output.exists() and temp_output.stat().st_size > 0:
                    # Reemplazar archivo original con el recodificado
                    downloaded_file.unlink()
                    temp_output.rename(downloaded_file)
                    filesize = downloaded_file.stat().st_size
                    print(f"[SUCCESS] Video recodificado exitosamente: {filesize} bytes")
                else:
                    print(f"[WARNING] Error en recodificación, usando archivo original: {result.stderr}")
                    if temp_output.exists():
                        temp_output.unlink()
            except Exception as e:
                print(f"[WARNING] No se pudo recodificar, usando archivo original: {e}")
                if temp_output.exists():
                    temp_output.unlink()
        
        duration = round(time.time() - start_time, 2)
        
        return jsonify({
            'success': True,
            'filename': downloaded_file.name,
            'title': title,
            'filesize': filesize,
            'duration': duration
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/file/<filename>', methods=['GET'])
def get_file(filename):
    """Sirve archivo y lo elimina después"""
    try:
        # Validar filename (seguridad)
        if '..' in filename or '/' in filename:
            return jsonify({'error': 'Nombre de archivo inválido'}), 400
        
        filepath = DOWNLOADS_DIR / filename
        
        if not filepath.exists():
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        # Determinar mimetype según extensión
        mimetype = 'application/octet-stream'
        if filename.endswith('.mp4'):
            mimetype = 'video/mp4'
        elif filename.endswith('.mp3'):
            mimetype = 'audio/mpeg'
        elif filename.endswith('.webm'):
            mimetype = 'video/webm'
        
        print(f"[INFO] Enviando archivo: {filename} ({filepath.stat().st_size} bytes, mimetype: {mimetype})")
        
        # Enviar archivo y eliminarlo inmediatamente después
        try:
            response = send_file(
                filepath,
                as_attachment=True,
                download_name=filename,
                mimetype=mimetype
            )
            
            # Programar eliminación después de enviar
            import threading
            def delete_file():
                import time
                time.sleep(2)  # Esperar 2 segundos para asegurar que se envió
                try:
                    if filepath.exists():
                        filepath.unlink()
                        print(f"[INFO] Archivo eliminado: {filename}")
                except Exception as e:
                    print(f"[ERROR] No se pudo eliminar {filename}: {e}")
            
            threading.Thread(target=delete_file, daemon=True).start()
            return response
        except Exception as e:
            print(f"[ERROR] Error enviando archivo: {e}")
            raise
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/list', methods=['GET'])
def list_files():
    """Lista archivos disponibles (para debugging)"""
    files = []
    for file in DOWNLOADS_DIR.glob('*'):
        if file.is_file():
            files.append({
                'name': file.name,
                'size': file.stat().st_size,
                'age': int(time.time() - file.stat().st_mtime)
            })
    return jsonify({'files': files})

if __name__ == '__main__':
    print(f"🚀 API iniciada en puerto {PORT}")
    print(f"📁 Descargas en: {DOWNLOADS_DIR.absolute()}")
    print(f"🔗 Endpoints:")
    print(f"   GET  /health")
    print(f"   POST /download")
    print(f"   GET  /file/<filename>")
    print(f"   GET  /list")
    app.run(host='0.0.0.0', port=PORT, debug=False)
