# YouTube Downloader - Windows Desktop (PORTABLE)

Versión de escritorio **100% PORTABLE** para Windows. Un solo ejecutable con TODO incluido.

## 🎯 Versión para Usuario Final

### Descargar y Usar (1 clic):
1. Descargar `YouTube_Downloader_Portable.zip`
2. Extraer carpeta
3. Doble clic en `YouTube Downloader.exe`

**¡Listo!** No requiere instalación ni configuración.

---

## 🛠️ Para Desarrolladores - Crear el Ejecutable Portable

### Requisitos Previos:
- Python 3.10+ instalado
- Conexión a internet (para descargar ffmpeg automáticamente)

### Pasos:

#### 1. Instalar dependencias Python
```bash
pip install -r requirements.txt
```

#### 2. Crear ejecutable portable
```bash
build.bat
```

Este script automáticamente:
- ✅ Descarga ffmpeg portable
- ✅ Empaqueta Python + dependencias
- ✅ Incluye ffmpeg en el ejecutable
- ✅ Crea carpeta `YouTube_Downloader_Portable/`

#### 3. Resultado
```
YouTube_Downloader_Portable/
├── YouTube Downloader.exe  (~50-60 MB)
└── LEEME.txt
```

#### 4. Distribuir
Comprimir la carpeta en `.zip` y distribuir. Los usuarios solo hacen doble clic en el `.exe`.

---

## 📦 ¿Qué incluye el ejecutable?

- ✅ Python embebido
- ✅ CustomTkinter (interfaz gráfica)
- ✅ yt-dlp (descargador)
- ✅ ffmpeg + ffprobe (procesamiento de video)
- ✅ Todas las dependencias

**Total: ~50-60 MB** (un solo archivo .exe)

---

## 📋 Características

✅ **100% portable** - sin instalación  
✅ **Sin dependencias externas**  
✅ **Interfaz moderna** con tema oscuro  
✅ **Formatos**: MP4 (video) y MP3 (audio)  
✅ **Calidades**: 720p, 1080p, máxima  
✅ **Barra de progreso** en tiempo real  
✅ **Videos H.264** (compatibles con todos los dispositivos)  

---

## 🎨 Uso de la Aplicación

1. **Pegar URL** de YouTube
2. **Seleccionar formato** (Video o Audio)
3. **Seleccionar calidad** (solo para video)
4. **Elegir carpeta** de destino (opcional)
5. **Click en "Descargar"**
6. **Esperar** - la barra muestra el progreso
7. **¡Listo!** - archivo guardado

---

## 🔧 Requisitos del Sistema (Usuario Final)

- Windows 10/11 (64-bit)
- 100 MB de espacio libre
- Conexión a internet (solo para descargar videos)

**NO REQUIERE:**
- ❌ Python instalado
- ❌ pip install
- ❌ ffmpeg externo
- ❌ Configuración
- ❌ Permisos de administrador
