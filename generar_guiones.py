"""Genera guiones virales con Claude y los deja en guiones/pendientes/.

Uso:
    python generar_guiones.py            # usa guiones_por_ejecucion de config.toml
    python generar_guiones.py -n 10      # genera 10
    python generar_guiones.py --tema "el antiguo Egipto"

Credenciales: `ant auth login` o la variable ANTHROPIC_API_KEY.
"""
import argparse
import json
import re
import tomllib
import unicodedata
from datetime import datetime
from pathlib import Path

import anthropic
from pydantic import BaseModel, Field

RAIZ = Path(__file__).parent
PENDIENTES = RAIZ / "guiones" / "pendientes"
HISTORIAL = RAIZ / "guiones" / "historial.json"


class Guion(BaseModel):
    titulo: str = Field(description="Título para YouTube/TikTok, máx. 70 caracteres, con curiosidad")
    gancho: str = Field(description="Primera frase (máx. 12 palabras). Debe detener el scroll en 2 segundos")
    cuerpo: list[str] = Field(description="Frases cortas y concretas que desarrollan la idea, con datos reales")
    cierre: str = Field(description="Frase final que invite a comentar o seguir, o que conecte con el gancho para que el video se repita")
    busquedas_visuales: list[str] = Field(description="3-5 búsquedas en INGLÉS para clips de stock (p. ej. 'ancient pyramids aerial')")
    descripcion: str = Field(description="Descripción breve para la publicación, 1-2 frases")
    hashtags: list[str] = Field(description="5-8 hashtags sin el símbolo #")


class Lote(BaseModel):
    guiones: list[Guion]


SISTEMA = """Eres guionista de videos cortos verticales (YouTube Shorts, TikTok, Reels) con millones de vistas.
Reglas:
- Escribe en {idioma}, tono cercano y enérgico, frases cortas que suenen naturales en voz alta.
- Cada guion dura unos {duracion} segundos leído en voz alta (unas {palabras} palabras en total).
- El gancho abre un bucle de curiosidad: una afirmación sorprendente, una pregunta o una contradicción.
- Solo datos verdaderos y verificables. Si algo es dudoso, no lo uses. Nada de clickbait engañoso.
- Cada guion aporta algo original: un ángulo, una comparación o una explicación propia, no una lista genérica.
- Sin emojis ni acotaciones en el texto que se leerá.
- Habla como alguien de México: expresiones naturales del español mexicano (sin modismos de España ni groserías),
  sistema métrico y pesos mexicanos. Cuando venga al caso, compara con lugares o cosas que un mexicano conoce.
- Cerca de 1 de cada 4 guiones puede tratar sobre México (historia, naturaleza, ciencia, cultura) si encaja con el nicho.
- El guion debe pasar de los 60 segundos: la última frase conecta con el gancho para que el video se repita.
- No repitas temas de la lista de temas ya usados."""


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:50]


def main():
    cfg = tomllib.loads((RAIZ / "config.toml").read_text(encoding="utf-8"))
    canal, ia = cfg["canal"], cfg["ia"]

    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=canal["guiones_por_ejecucion"])
    ap.add_argument("--tema", default=None, help="Tema concreto (opcional)")
    args = ap.parse_args()

    usados = json.loads(HISTORIAL.read_text(encoding="utf-8")) if HISTORIAL.exists() else []
    duracion = canal["duracion_segundos"]

    pedido = (
        f"Nicho del canal: {canal['nicho']}\nPúblico: {canal['publico']}\n"
        + (f"Tema de este lote: {args.tema}\n" if args.tema else "")
        + f"Escribe {args.n} guiones distintos entre sí.\n\n"
        + "Temas ya usados (no repetir):\n" + ("\n".join(f"- {t}" for t in usados[-300:]) or "(ninguno)")
    )

    client = anthropic.Anthropic()
    resp = client.beta.messages.parse(
        model=ia["modelo"],
        max_tokens=16000,
        system=SISTEMA.format(idioma=canal["idioma"], duracion=duracion, palabras=int(duracion * 2.6)),
        messages=[{"role": "user", "content": pedido}],
        output_format=Lote,
        output_config={"effort": ia.get("esfuerzo", "low")},
        # Si el modelo rechaza la petición, la API la reintenta en otro modelo automáticamente.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        raise SystemExit(f"Claude no devolvió guiones (stop_reason={resp.stop_reason}).")

    PENDIENTES.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    for i, g in enumerate(resp.parsed_output.guiones):
        ruta = PENDIENTES / f"{marca}-{i:02d}-{slug(g.titulo)}.json"
        ruta.write_text(g.model_dump_json(indent=2), encoding="utf-8")
        usados.append(g.titulo)
        print("✔", ruta.name)
    HISTORIAL.write_text(json.dumps(usados, ensure_ascii=False, indent=1), encoding="utf-8")
    u = resp.usage
    print(f"Tokens: entrada {u.input_tokens}, salida {u.output_tokens}")


if __name__ == "__main__":
    main()
