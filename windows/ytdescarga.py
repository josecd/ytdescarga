#!/usr/bin/env python3
"""
YouTube Downloader - Versión Desktop para Windows
Interfaz gráfica con CustomTkinter + yt-dlp
Versión PORTABLE con ffmpeg incluido
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import yt_dlp
import threading
import os
import sys
from pathlib import Path

# Detectar si estamos en ejecutable PyInstaller
if getattr(sys, 'frozen', False):
    # Estamos en ejecutable
    BASE_PATH = sys._MEIPASS
    # Agregar ffmpeg al PATH
    os.environ['PATH'] = BASE_PATH + os.pathsep + os.environ['PATH']
else:
    # Estamos en desarrollo
    BASE_PATH = os.path.dirname(os.path.abspath(__file__))

# Configuración de apariencia
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class YouTubeDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración de ventana
        self.title("YouTube Downloader")
        self.geometry("700x550")
        self.resizable(False, False)
        
        # Variables
        self.download_path = str(Path.home() / "Downloads")
        self.is_downloading = False
        
        # Crear interfaz
        self.create_widgets()
        
    def create_widgets(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame,
            text="📥 YouTube Downloader",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=(10, 20))
        
        # URL Input
        url_frame = ctk.CTkFrame(main_frame)
        url_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(url_frame, text="URL de YouTube:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=5)
        self.url_entry = ctk.CTkEntry(url_frame, placeholder_text="https://www.youtube.com/watch?v=...", height=40)
        self.url_entry.pack(fill="x", pady=5)
        
        # Opciones de formato
        format_frame = ctk.CTkFrame(main_frame)
        format_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(format_frame, text="Formato:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=5)
        
        self.format_var = tk.StringVar(value="mp4")
        format_radio_frame = ctk.CTkFrame(format_frame, fg_color="transparent")
        format_radio_frame.pack(fill="x", pady=5)
        
        ctk.CTkRadioButton(
            format_radio_frame,
            text="🎬 Video (MP4)",
            variable=self.format_var,
            value="mp4",
            command=self.on_format_change
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            format_radio_frame,
            text="🎵 Audio (MP3)",
            variable=self.format_var,
            value="mp3",
            command=self.on_format_change
        ).pack(side="left", padx=10)
        
        # Opciones de calidad
        quality_frame = ctk.CTkFrame(main_frame)
        quality_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(quality_frame, text="Calidad:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=5)
        
        self.quality_var = tk.StringVar(value="720p")
        self.quality_menu = ctk.CTkOptionMenu(
            quality_frame,
            variable=self.quality_var,
            values=["720p (Recomendado)", "1080p (Alta calidad)", "Máxima calidad"],
            height=35
        )
        self.quality_menu.pack(fill="x", pady=5)
        
        # Carpeta de destino
        path_frame = ctk.CTkFrame(main_frame)
        path_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(path_frame, text="Guardar en:", font=ctk.CTkFont(size=14)).pack(anchor="w", pady=5)
        
        path_input_frame = ctk.CTkFrame(path_frame, fg_color="transparent")
        path_input_frame.pack(fill="x", pady=5)
        
        self.path_entry = ctk.CTkEntry(path_input_frame, height=35)
        self.path_entry.insert(0, self.download_path)
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            path_input_frame,
            text="📁 Buscar",
            width=100,
            height=35,
            command=self.select_folder
        ).pack(side="right")
        
        # Barra de progreso
        self.progress_bar = ctk.CTkProgressBar(main_frame)
        self.progress_bar.pack(fill="x", padx=20, pady=10)
        self.progress_bar.set(0)
        
        # Label de estado
        self.status_label = ctk.CTkLabel(
            main_frame,
            text="Listo para descargar",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5)
        
        # Botón de descarga
        self.download_btn = ctk.CTkButton(
            main_frame,
            text="⬇️ Descargar",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=50,
            command=self.start_download
        )
        self.download_btn.pack(pady=20, padx=20, fill="x")
        
    def on_format_change(self):
        if self.format_var.get() == "mp3":
            self.quality_menu.configure(state="disabled")
        else:
            self.quality_menu.configure(state="normal")
    
    def select_folder(self):
        folder = filedialog.askdirectory(initialdir=self.download_path)
        if folder:
            self.download_path = folder
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, folder)
    
    def update_status(self, message):
        self.status_label.configure(text=message)
        self.update()
    
    def download_progress_hook(self, d):
        if d['status'] == 'downloading':
            try:
                percent = d.get('_percent_str', '0%').strip('%').strip()
                percent_float = float(percent) / 100
                self.progress_bar.set(percent_float)
                self.update_status(f"Descargando... {percent}%")
            except:
                pass
        elif d['status'] == 'finished':
            self.progress_bar.set(1.0)
            self.update_status("Procesando archivo...")
    
    def start_download(self):
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showerror("Error", "Por favor ingresa una URL de YouTube")
            return
        
        if not ('youtube.com' in url or 'youtu.be' in url):
            messagebox.showerror("Error", "URL de YouTube inválida")
            return
        
        if self.is_downloading:
            messagebox.showwarning("Aviso", "Ya hay una descarga en progreso")
            return
        
        # Iniciar descarga en thread separado
        self.is_downloading = True
        self.download_btn.configure(state="disabled", text="⏳ Descargando...")
        self.progress_bar.set(0)
        
        thread = threading.Thread(target=self.download_video, args=(url,), daemon=True)
        thread.start()
    
    def download_video(self, url):
        try:
            format_type = self.format_var.get()
            quality = self.quality_var.get().split()[0]  # Extraer "720p" de "720p (Recomendado)"
            
            # Configurar yt-dlp
            ydl_opts = {
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'progress_hooks': [self.download_progress_hook],
                'quiet': False,
                'no_warnings': False,
            }
            
            if format_type == 'mp4':
                # Video con recodificación a H.264
                if quality == '720p':
                    ydl_opts['format'] = 'bestvideo[height<=720]+bestaudio/best[height<=720]'
                elif quality == '1080p':
                    ydl_opts['format'] = 'bestvideo[height<=1080]+bestaudio/best[height<=1080]'
                else:
                    ydl_opts['format'] = 'bestvideo+bestaudio/best'
                
                ydl_opts['merge_output_format'] = 'mp4'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegVideoConvertor',
                    'preferedformat': 'mp4',
                }]
            else:
                # Audio MP3
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
            
            # Descargar
            self.update_status("Obteniendo información del video...")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get('title', 'Video')
            
            # Completado
            self.progress_bar.set(1.0)
            self.update_status("✅ Descarga completada")
            messagebox.showinfo("Éxito", f"Video descargado exitosamente:\n{title}")
            
        except Exception as e:
            self.update_status("❌ Error en la descarga")
            messagebox.showerror("Error", f"Error al descargar:\n{str(e)}")
        
        finally:
            self.is_downloading = False
            self.download_btn.configure(state="normal", text="⬇️ Descargar")
            self.progress_bar.set(0)

if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()
