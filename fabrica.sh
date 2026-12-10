#!/usr/bin/env bash
# Ejecuta todo el ciclo: guiones -> videos -> subida a YouTube
set -e
cd "$(dirname "$0")"
python generar_guiones.py
python crear_video.py
if [ -f token.json ]; then python subir_youtube.py; else echo "(Sin token.json: los videos quedan en salida/ para subirlos a mano)"; fi
