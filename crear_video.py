"""Convierte cada guion de guiones/pendientes/ en un video vertical listo para publicar.

Pasos: voz gratis (edge-tts) -> subtítulos palabra a palabra -> fondo (Pexels o degradado)
       -> música opcional -> salida/<nombre>/video.mp4 + datos.json

Uso:
    python crear_video.py                 # procesa todos los pendientes
    python crear_video.py guion.json      # uno concreto
Requiere ffmpeg instalado.
"""
import asyncio
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import edge_tts
import requests

RAIZ = Path(__file__).parent
PENDIENTES = RAIZ / "guiones" / "pendientes"
HECHOS = RAIZ / "guiones" / "hechos"
SALIDA = RAIZ / "salida"
CFG = tomllib.loads((RAIZ / "config.toml").read_text(encoding="utf-8"))


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *map(str, args)],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


def duracion_media(ruta) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(ruta)], capture_output=True, text=True)
    return float(r.stdout.strip())


# ---------- 1. Voz ----------
async def _tts(texto, mp3):
    v = CFG["voz"]
    com = edge_tts.Communicate(texto, v["voz"], rate=v["velocidad"], pitch=v["tono"],
                               boundary="WordBoundary",
                               proxy=os.environ.get("HTTPS_PROXY") or None)
    palabras = []
    with open(mp3, "wb") as f:
        async for trozo in com.stream():
            if trozo["type"] == "audio":
                f.write(trozo["data"])
            elif trozo["type"] == "WordBoundary":
                ini = trozo["offset"] / 1e7
                palabras.append({"t": trozo["text"], "ini": ini, "fin": ini + trozo["duration"] / 1e7})
    return palabras


def generar_voz(texto, mp3):
    return asyncio.run(_tts(texto, mp3))


# ---------- 2. Subtítulos (ASS) ----------
def _ass_color(rrggbb):  # ASS usa &HBBGGRR&
    return f"&H00{rrggbb[4:6]}{rrggbb[2:4]}{rrggbb[0:2]}&"


def _ts(s):
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def crear_subtitulos(palabras, ruta_ass, titulo=None):
    v = CFG["video"]
    blanco, resalte = _ass_color(v["color_texto"]), _ass_color(v["color_resaltado"])
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {v['ancho']}
PlayResY: {v['alto']}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,{v['fuente']},{v['tamano_fuente']},{blanco},{blanco},&H00000000&,&H80000000&,1,0,0,0,100,100,0,0,1,7,4,5,80,80,0,1
Style: Titulo,{v['fuente']},{int(v['tamano_fuente'] * 0.62)},{blanco},{blanco},&H00000000&,&HB0000000&,1,0,0,0,100,100,0,0,3,18,0,8,90,90,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    n = v["palabras_por_bloque"]
    lineas = []
    if titulo:
        lineas.append(f"Dialogue: 1,{_ts(0)},{_ts(palabras[-1]['fin'] + 0.5)},Titulo,,0,0,0,,{titulo}")
    bloques = [palabras[i:i + n] for i in range(0, len(palabras), n)]
    for b_i, bloque in enumerate(bloques):
        fin_bloque = bloques[b_i + 1][0]["ini"] if b_i + 1 < len(bloques) else bloque[-1]["fin"] + 0.4
        for w_i, w in enumerate(bloque):
            ini = w["ini"]
            fin = bloque[w_i + 1]["ini"] if w_i + 1 < len(bloque) else fin_bloque
            texto = " ".join(
                (f"{{\\c{resalte}}}{x['t'].upper()}{{\\c{blanco}}}" if j == w_i else x["t"].upper())
                for j, x in enumerate(bloque))
            pop = r"{\fscx85\fscy85\t(0,90,\fscx100\fscy100)}" if w_i == 0 else ""
            lineas.append(f"Dialogue: 0,{_ts(ini)},{_ts(fin)},Base,,0,0,0,,{pop}{texto}")
    Path(ruta_ass).write_text(cab + "\n".join(lineas) + "\n", encoding="utf-8")


# ---------- 3. Fondo ----------
def clips_pexels(busquedas, n, carpeta):
    clave = os.environ.get("PEXELS_API_KEY")
    if not clave:
        return []
    rutas = []
    for i, q in enumerate((busquedas * n)[:n]):
        try:
            r = requests.get("https://api.pexels.com/videos/search",
                             params={"query": q, "orientation": "portrait", "per_page": 10},
                             headers={"Authorization": clave}, timeout=20)
            r.raise_for_status()
            videos = r.json().get("videos", [])
            if not videos:
                continue
            elegido = random.choice(videos)["video_files"]
            archivos = [f for f in elegido if f.get("height") and 1080 <= f["height"] <= 2160] or elegido
            url = min(archivos, key=lambda f: f.get("height") or 9999)["link"]
            destino = Path(carpeta) / f"clip{i}.mp4"
            with requests.get(url, stream=True, timeout=60) as d:
                d.raise_for_status()
                with open(destino, "wb") as f:
                    shutil.copyfileobj(d.raw, f)
            rutas.append(destino)
        except Exception as e:  # un clip fallido no detiene el video
            print(f"   (Pexels: '{q}' falló: {e})")
    return rutas


def crear_fondo(busquedas, duracion, carpeta):
    v = CFG["video"]
    W, H, fps = v["ancho"], v["alto"], v["fps"]
    salida = Path(carpeta) / "fondo.mp4"
    clips = clips_pexels(busquedas, CFG["fondo"]["clips_por_video"], carpeta) \
        if CFG["fondo"]["fuente"] == "pexels" else []

    if not clips:
        colores = random.choice([("0x1a0533", "0x6a0dad", "0x00b4d8"), ("0x03045e", "0x0077b6", "0x90e0ef"),
                                 ("0x370617", "0xd00000", "0xffba08"), ("0x081c15", "0x2d6a4f", "0x95d5b2")])
        ffmpeg("-f", "lavfi", "-i",
               f"gradients=s={W}x{H}:c0={colores[0]}:c1={colores[1]}:c2={colores[2]}:nb_colors=3:speed=0.015:r={fps}",
               "-t", f"{duracion:.2f}", "-vf", "noise=alls=6:allf=t,vignette",
               "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", salida)
        return salida

    tramo = duracion / len(clips)
    partes = []
    for i, c in enumerate(clips):
        p = Path(carpeta) / f"parte{i}.mp4"
        ffmpeg("-stream_loop", "-1", "-i", c, "-t", f"{tramo:.3f}", "-an",
               "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},"
                      f"eq=brightness=-0.08:saturation=1.15,setsar=1",
               "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", p)
        partes.append(p)
    lista = Path(carpeta) / "lista.txt"
    lista.write_text("".join(f"file '{p.resolve()}'\n" for p in partes))
    ffmpeg("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", salida)
    return salida


# ---------- 4. Montaje ----------
def montar(fondo, voz, ass, destino):
    musicas = list((RAIZ / "musica").glob("*.mp3"))
    vol = CFG["video"]["volumen_musica"]
    ass_esc = str(ass).replace("\\", "/").replace(":", r"\:")
    args = ["-i", fondo, "-i", voz]
    if musicas and vol > 0:
        args += ["-stream_loop", "-1", "-i", random.choice(musicas)]
        audio = f"[2:a]volume={vol}[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    else:
        audio = "[1:a]anull[a]"
    ffmpeg(*args, "-filter_complex", f"[0:v]ass='{ass_esc}'[v];{audio}",
           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
           "-movflags", "+faststart", destino)


def procesar(ruta_guion: Path):
    g = json.loads(ruta_guion.read_text(encoding="utf-8"))
    nombre = ruta_guion.stem
    carpeta_out = SALIDA / nombre
    carpeta_out.mkdir(parents=True, exist_ok=True)
    texto = " ".join([g["gancho"], *g["cuerpo"], g["cierre"]])
    print(f"▶ {g['titulo']}")

    with tempfile.TemporaryDirectory() as tmp:
        voz = Path(tmp) / "voz.mp3"
        palabras = generar_voz(texto, voz)
        if not palabras:
            raise RuntimeError("edge-tts no devolvió tiempos de palabras")
        dur = duracion_media(voz) + 0.3
        print(f"   voz: {dur:.1f}s, {len(palabras)} palabras")
        ass = Path(tmp) / "subs.ass"
        crear_subtitulos(palabras, ass, g.get("titulo"))
        fondo = crear_fondo(g.get("busquedas_visuales") or ["abstract background"], dur, tmp)
        montar(fondo, voz, ass, carpeta_out / "video.mp4")

    hashtags = " ".join("#" + h.lstrip("#") for h in g.get("hashtags", []))
    datos = {"titulo": g["titulo"], "descripcion": f"{g['descripcion']}\n\n{hashtags} #shorts",
             "hashtags": g.get("hashtags", []), "guion": texto, "subido": {}}
    (carpeta_out / "datos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    HECHOS.mkdir(parents=True, exist_ok=True)
    ruta_guion.rename(HECHOS / ruta_guion.name)
    print(f"   ✔ {carpeta_out / 'video.mp4'}")


def main():
    rutas = [Path(a) for a in sys.argv[1:]] or sorted(PENDIENTES.glob("*.json"))
    if not rutas:
        print("No hay guiones pendientes. Ejecuta primero: python generar_guiones.py")
    fallos = 0
    for r in rutas:
        try:
            procesar(r)
        except Exception as e:
            fallos += 1
            print(f"   ✖ {r.name}: {e}")
    sys.exit(1 if fallos else 0)


if __name__ == "__main__":
    main()
