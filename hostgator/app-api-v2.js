// CONFIGURACIÓN DE LA API
const API_URL = 'https://apiytdescarga.host.com'; // Tu dominio del túnel Cloudflare

const form = document.getElementById('downloadForm');
const statusDiv = document.getElementById('status');
const resultDiv = document.getElementById('result');
const downloadBtn = document.getElementById('downloadBtn');

form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const videoUrl = document.getElementById('videoUrl').value.trim();
    const format = document.querySelector('input[name="format"]:checked').value;
    const quality = document.getElementById('quality').value;
    
    if (!videoUrl) {
        showStatus('Por favor ingresa una URL válida', 'error');
        return;
    }
    
    // Validar que sea una URL de YouTube
    if (!videoUrl.includes('youtube.com') && !videoUrl.includes('youtu.be')) {
        showStatus('Por favor ingresa una URL válida de YouTube', 'error');
        return;
    }
    
    // Deshabilitar botón y mostrar loading
    downloadBtn.disabled = true;
    downloadBtn.textContent = 'Descargando...';
    resultDiv.classList.add('hidden');
    showStatus('Iniciando descarga...', 'loading');
    
    try {
        // Iniciar descarga (retorna inmediatamente con job_id)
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
        
        const data = await response.json();
        
        if (!data.success) {
            showStatus(data.error || 'Error al iniciar descarga', 'error');
            downloadBtn.disabled = false;
            downloadBtn.textContent = 'Descargar';
            return;
        }
        
        // Hacer polling del estado
        const jobId = data.job_id;
        pollJobStatus(jobId);
        
    } catch (error) {
        showStatus('Error de conexión con la API. Por favor intenta nuevamente.', 'error');
        console.error('Error:', error);
        downloadBtn.disabled = false;
        downloadBtn.textContent = 'Descargar';
    }
});

async function pollJobStatus(jobId) {
    const maxAttempts = 180; // 6 minutos (180 * 2 segundos)
    let attempts = 0;
    
    const checkStatus = async () => {
        try {
            const response = await fetch(`${API_URL}/status/${jobId}`);
            const data = await response.json();
            
            if (!data.success) {
                showStatus('Error al verificar estado', 'error');
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Descargar';
                return;
            }
            
            // Actualizar mensaje de progreso
            showStatus(data.progress, 'loading');
            
            if (data.status === 'completed') {
                // Descarga completada
                showResult(data.filename, data.title, data.duration, data.filesize);
                statusDiv.classList.add('hidden');
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Descargar';
            } else if (data.status === 'error') {
                // Error
                showStatus(data.error || 'Error al descargar el video', 'error');
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Descargar';
            } else {
                // Seguir esperando (queued, downloading, encoding)
                attempts++;
                if (attempts >= maxAttempts) {
                    showStatus('La descarga tardó demasiado tiempo. Por favor intenta nuevamente.', 'error');
                    downloadBtn.disabled = false;
                    downloadBtn.textContent = 'Descargar';
                } else {
                    // Hacer polling cada 2 segundos
                    setTimeout(checkStatus, 2000);
                }
            }
        } catch (error) {
            console.error('Error checking status:', error);
            attempts++;
            if (attempts >= maxAttempts) {
                showStatus('Error de conexión con la API.', 'error');
                downloadBtn.disabled = false;
                downloadBtn.textContent = 'Descargar';
            } else {
                setTimeout(checkStatus, 2000);
            }
        }
    };
    
    // Iniciar polling
    checkStatus();
}

function showStatus(message, type = 'info') {
    statusDiv.textContent = message;
    statusDiv.className = 'status';
    
    if (type === 'error') {
        statusDiv.classList.add('error');
    } else if (type === 'loading') {
        statusDiv.innerHTML = message + '<div class="spinner"></div>';
    }
    
    statusDiv.classList.remove('hidden');
}

function showResult(filename, title, duration, filesize) {
    const fileSizeMB = (filesize / (1024 * 1024)).toFixed(2);
    const minutes = Math.floor(duration / 60);
    const seconds = Math.floor(duration % 60);
    const timeStr = minutes > 0 ? `${minutes}m ${seconds}s` : `${seconds}s`;
    
    resultDiv.innerHTML = `
        <p><strong>✅ Descarga completada</strong></p>
        <p>${title || 'Video'}</p>
        <p class="download-stats">
            📄 Tamaño: ${fileSizeMB} MB | ⏱️ Tiempo: ${timeStr}
        </p>
        <a href="${API_URL}/file/${encodeURIComponent(filename)}" download id="downloadLink">
            📥 Descargar archivo
        </a>
        <p class="auto-delete-notice">🗑️ Se eliminará automáticamente al descargar</p>
    `;
    resultDiv.classList.remove('hidden');
    
    // Reiniciar formulario al hacer clic en descargar
    const downloadLink = document.getElementById('downloadLink');
    downloadLink.addEventListener('click', () => {
        setTimeout(() => {
            resetForm();
        }, 1000);
    });
}

function resetForm() {
    // Limpiar formulario
    document.getElementById('videoUrl').value = '';
    document.querySelector('input[name="format"][value="mp4"]').checked = true;
    document.getElementById('quality').value = '720p';
    
    // Ocultar resultados
    resultDiv.classList.add('hidden');
    statusDiv.classList.add('hidden');
    
    // Enfocar en el input
    document.getElementById('videoUrl').focus();
}
