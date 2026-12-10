#!/usr/bin/env bash
# Ejecuta todo el ciclo: guiones -> videos -> subida a YouTube
set -e
cd "$(dirname "$0")"
if [ -n "$ANTHROPIC_API_KEY" ]; then
  python generar_guiones.py
else
  echo "(Sin ANTHROPIC_API_KEY: no se generan guiones nuevos; se usan los de guiones/pendientes/)"
fi
python crear_video.py
if [ -f token.json ]; then python subir_youtube.py; else echo "(Sin token.json: los videos quedan en salida/ para subirlos a mano)"; fi
