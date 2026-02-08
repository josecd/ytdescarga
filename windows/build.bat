@echo off
REM Script para crear ejecutable PORTABLE de YouTube Downloader (TODO INCLUIDO)

echo ========================================
echo   YouTube Downloader - Build Script
echo   Portable (incluye ffmpeg)
echo ========================================
echo.

REM Verificar PyInstaller
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Instalando PyInstaller...
    pip install pyinstaller
)

echo [1/5] Limpiando archivos anteriores...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"
if exist "*.spec" del /q "*.spec"

echo [2/5] Descargando ffmpeg portable...
if not exist "ffmpeg.exe" (
    echo Descargando ffmpeg desde GitHub...
    powershell -Command "Invoke-WebRequest -Uri 'https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip' -OutFile 'ffmpeg.zip'"
    powershell -Command "Expand-Archive -Path 'ffmpeg.zip' -DestinationPath 'ffmpeg_temp' -Force"
    move "ffmpeg_temp\ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe" "ffmpeg.exe"
    move "ffmpeg_temp\ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe" "ffprobe.exe"
    rmdir /s /q "ffmpeg_temp"
    del "ffmpeg.zip"
    echo ffmpeg descargado
) else (
    echo ffmpeg ya existe
)

echo [3/5] Generando ejecutable con ffmpeg incluido...
pyinstaller --name="YouTube Downloader" ^
            --onefile ^
            --windowed ^
            --clean ^
            --add-binary="ffmpeg.exe;." ^
            --add-binary="ffprobe.exe;." ^
            --hidden-import=yt_dlp ^
            --hidden-import=customtkinter ^
            ytdescarga.py

echo [4/5] Creando carpeta portable...
if exist "YouTube_Downloader_Portable" rmdir /s /q "YouTube_Downloader_Portable"
mkdir "YouTube_Downloader_Portable"
move "dist\YouTube Downloader.exe" "YouTube_Downloader_Portable\"

echo [5/5] Creando README para usuario final...
(
echo ========================================
echo   YouTube Downloader - PORTABLE
echo ========================================
echo.
echo INSTRUCCIONES:
echo.
echo 1. Doble clic en "YouTube Downloader.exe"
echo 2. Pegar URL de YouTube
echo 3. Seleccionar formato y calidad
echo 4. Click en "Descargar"
echo.
echo NO REQUIERE INSTALACION
echo Todo esta incluido en el ejecutable
echo.
echo Tamano: ~50-60 MB
echo Compatible: Windows 10/11
echo.
) > "YouTube_Downloader_Portable\LEEME.txt"

echo.
echo ========================================
echo   BUILD EXITOSO
echo ========================================
echo.
echo Carpeta lista: YouTube_Downloader_Portable\
echo.
echo Contenido:
echo   - YouTube Downloader.exe (TODO INCLUIDO)
echo   - LEEME.txt
echo.
echo Puedes comprimir esta carpeta en .zip
echo y distribuirla. Solo doble clic en el .exe
echo.
echo NO REQUIERE:
echo   X Python instalado
echo   X pip install
echo   X ffmpeg externo
echo   X Configuracion
echo.

pause
