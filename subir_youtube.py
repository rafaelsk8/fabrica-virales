"""Sube a YouTube (como Shorts) los videos de salida/ que aún no se han subido.

Primera vez (en tu computadora, abre el navegador para autorizar):
    python subir_youtube.py --autorizar
Después:
    python subir_youtube.py            # sube todos los pendientes
    python subir_youtube.py --max 2    # sube como mucho 2

Archivos necesarios (NO los subas a GitHub):
  client_secret.json  -> credencial OAuth "App de escritorio" de Google Cloud Console
  token.json          -> se crea solo al autorizar
Cuota gratuita: 10 000 unidades/día; cada subida cuesta ~1600 -> unas 6 subidas al día.
"""
import argparse
import json
import tomllib
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

RAIZ = Path(__file__).parent
ALCANCE = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN, SECRETO = RAIZ / "token.json", RAIZ / "client_secret.json"
CFG = tomllib.loads((RAIZ / "config.toml").read_text(encoding="utf-8"))


def credenciales(autorizar=False):
    cred = Credentials.from_authorized_user_file(TOKEN, ALCANCE) if TOKEN.exists() else None
    if cred and cred.expired and cred.refresh_token:
        cred.refresh(Request())
    if not cred or not cred.valid:
        if not autorizar:
            raise SystemExit("Falta autorización. Ejecuta: python subir_youtube.py --autorizar")
        cred = InstalledAppFlow.from_client_secrets_file(SECRETO, ALCANCE).run_local_server(port=0)
    TOKEN.write_text(cred.to_json())
    return cred


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--autorizar", action="store_true")
    ap.add_argument("--max", type=int, default=6)
    args = ap.parse_args()

    yt = build("youtube", "v3", credentials=credenciales(args.autorizar))
    subidos = 0
    for datos_ruta in sorted((RAIZ / "salida").glob("*/datos.json")):
        if subidos >= args.max:
            break
        datos = json.loads(datos_ruta.read_text(encoding="utf-8"))
        if datos.get("subido", {}).get("youtube"):
            continue
        cuerpo = {
            "snippet": {"title": datos["titulo"][:100], "description": datos["descripcion"][:5000],
                        "tags": datos.get("hashtags", [])[:15], "categoryId": CFG["youtube"]["categoria"]},
            "status": {"privacyStatus": CFG["youtube"]["privacidad"], "selfDeclaredMadeForKids": False,
                       # Declara contenido sintético realista si aplica (voz IA lo es en muchos casos)
                       "containsSyntheticMedia": True},
        }
        media = MediaFileUpload(datos_ruta.parent / "video.mp4", chunksize=-1, resumable=True)
        resp = yt.videos().insert(part="snippet,status", body=cuerpo, media_body=media).execute()
        datos.setdefault("subido", {})["youtube"] = resp["id"]
        datos_ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        subidos += 1
        print(f"✔ https://youtube.com/shorts/{resp['id']}  {datos['titulo']}")
    print(f"Subidos: {subidos}")


if __name__ == "__main__":
    main()
