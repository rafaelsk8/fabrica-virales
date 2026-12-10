# Fábrica de videos virales (casi gratis)

Hace videos verticales 9:16 de forma automática: **guion con IA → voz neuronal gratis → subtítulos animados palabra a palabra → fondo de stock → MP4 listo para Shorts, TikTok y Reels.**

| Pieza | Herramienta | Coste |
|---|---|---|
| Guiones | Claude API (`generar_guiones.py`) | ~0.01–0.03 USD por guion (o 0 si los escribes tú) |
| Voz | edge-tts (voces neuronales de Microsoft Edge) | 0 |
| Fondo | Pexels API (clips libres de derechos) o degradado generado | 0 |
| Subtítulos y montaje | ffmpeg | 0 |
| Programación diaria | GitHub Actions | 0 |
| Subida a YouTube | YouTube Data API | 0 |

**30 videos al mes cuestan unos 0.50–1 USD.**

## Instalación (una vez)

```bash
# Requiere Python 3.11+ y ffmpeg (Windows: winget install ffmpeg | Mac: brew install ffmpeg)
pip install -r requirements.txt
ant auth login              # o: export ANTHROPIC_API_KEY=...  (console.anthropic.com)
export PEXELS_API_KEY=...   # gratis en pexels.com/api (opcional; sin ella usa fondos degradados)
```

## Uso

```bash
python crear_video.py                 # ya hay un guion de ejemplo en guiones/pendientes/
python generar_guiones.py -n 5        # 5 guiones nuevos del nicho de config.toml
python generar_guiones.py --tema "misterios del océano"
python crear_video.py                 # renderiza todos los pendientes → salida/<nombre>/video.mp4
./fabrica.sh                          # todo junto, y además sube si hay token de YouTube
```

En cada carpeta de `salida/` hay un `datos.json` con el título, la descripción y los hashtags para copiar y pegar.

Para cambiar el nicho, la voz, los colores, la duración o el modelo, edita **`config.toml`**. La música va en `musica/` (MP3 libres de derechos, p. ej. de la Biblioteca de audio de YouTube).

## Automatizar (gratis) con GitHub Actions

1. Sube esta carpeta a un repositorio **privado** de GitHub.
2. En *Settings → Secrets → Actions* añade `ANTHROPIC_API_KEY` y `PEXELS_API_KEY`.
3. Listo: `.github/workflows/fabrica.yml` se ejecuta cada día (también a mano desde la pestaña *Actions*). Los videos se descargan como *artifact* de cada ejecución.

### Subida automática a YouTube (opcional)
1. En Google Cloud Console: crea un proyecto, activa *YouTube Data API v3*, crea una credencial OAuth de tipo **App de escritorio** y descárgala como `client_secret.json`.
2. En tu computadora, ejecuta `python subir_youtube.py --autorizar` (se crea `token.json`).
3. Para Actions, pega el contenido de ambos archivos en los secretos `YT_CLIENT_SECRET` y `YT_TOKEN`.

⚠️ **Limitaciones reales:**
- Mientras la pantalla de consentimiento OAuth esté en modo *Testing*, el token caduca a los 7 días. Cámbiala a *In production*.
- YouTube deja en **privado** los videos subidos desde proyectos de API sin auditar. Para publicar en público automáticamente, pide la auditoría gratuita (*YouTube API Services Audit*). Mientras tanto: sube en privado y cambia a público a mano (1 clic), o programa la publicación desde YouTube Studio.
- TikTok tiene la misma restricción en su Content Posting API. Lo más práctico es subir a mano o usar el plan gratis de un programador como Buffer o Metricool.

## Monetización: lo que debes saber

- **YouTube Partner Program (Shorts):** 1 000 suscriptores + 10 millones de vistas de Shorts en 90 días (hay un nivel inicial con requisitos menores para *fan funding*).
- **TikTok Creator Rewards:** **activo en México desde octubre de 2025.** Pide cuenta personal y pública, ser mayor de 18 años, vivir en México, contenido original y videos de **1 minuto o más** (por eso `duracion_segundos = 70`). El mínimo de seguidores y vistas cambia según la fuente (se ha citado 10 000 seguidores); confírmalo en TikTok Studio → Creator Rewards Program.
- **Facebook/Instagram:** la monetización de Reels depende de la región y de invitación.
- **La gran trampa:** YouTube **desmonetiza el contenido "no auténtico"** (producido en masa o repetitivo con plantillas). Las fábricas de videos idénticos con voz IA son justo lo que rechazan en la revisión. Para que te acepten:
  - Que cada video aporte algo propio: un dato verificado, una explicación o un ángulo. El guionista ya lo pide, pero **revisa los guiones antes de publicar**.
  - Varía voces, fondos y formatos (top 3, mito o realidad, pregunta y respuesta…).
  - Con el tiempo añade tu voz o tu cara. Es lo que más sube la retención y la aceptación.
  - Declara el contenido generado con IA cuando la plataforma lo pida (el script de subida ya lo marca).
- Fuentes de ingresos más rápidas que el reparto de anuncios: **afiliados** (Amazon Afiliados, Hotmart), **vender tu propio producto** o **patrocinios** cuando tengas audiencia.

## Estrategia recomendada para empezar
1. Elige **un** nicho y publica 1–3 videos al día durante 30 días en YouTube Shorts y TikTok (mismo video). Horarios que suelen funcionar en México: 13:00–15:00 y 19:00–22:00 (hora del centro).
2. A las 2 semanas revisa en las estadísticas qué videos superan el 70 % de retención y genera más guiones de esos temas con `--tema`.
3. El gancho de los primeros 2 segundos lo decide todo: si un video no llega a 1 000 vistas, cambia el gancho, no el tema.
