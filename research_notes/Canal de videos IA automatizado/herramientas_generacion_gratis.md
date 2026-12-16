# Herramientas gratuitas para generar videos faceless con IA en un VPS solo-CPU (Hostinger KVM) — estado a diciembre 2026

Nota del investigador: varias páginas oficiales (remotion.dev, developers.cloudflare.com) no se pudieron abrir directamente desde este entorno (dominio bloqueado por la red de la sesión); los datos de esas fuentes provienen de los fragmentos de búsqueda que citan esas mismas URLs oficiales. Las cifras marcadas "estimación" son cálculos del investigador, no de las fuentes.

## 1. Texto a voz (TTS) en español latino/mexicano, gratis y con uso comercial

### Takeaway
La opción más segura para monetizar a coste cero en CPU es **Kokoro-82M (Apache-2.0, voces españolas ef_dora / em_alex / em_santa)** o **Piper (voz es_MX "ald", repositorio MIT)**; para mejor calidad/acento mexicano, **Chatterbox Multilingual tiene un finetune específico LatAm/México bajo MIT**, aunque en CPU es lento. edge-tts suena excelente y es gratis pero es una API no oficial de Microsoft, en zona gris legal y frágil. XTTS-v2, Fish Speech/OpenAudio y (probablemente) F5-TTS tienen pesos **no comerciales** → descartarlos para un canal monetizado.

### Cited Findings
**Kokoro-82M**
- Pesos publicados bajo Apache-2.0 (v0.19 liberado el 25-dic-2024 en fp32 bajo Apache 2.0); código de inferencia MIT; espeak-ng (dependencia de fonemización) es GPLv3 como componente separado; v1.0 incluye datos CC BY 3.0/4.0 (Koniwa, SIWIS) atribuidos en la tarjeta — [HF model card hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
- Español usa `lang_code="e"`; voces ef_dora (femenina), em_alex, em_santa (masculinas) — [HF Space app.py con lista de voces](https://huggingface.co/spaces/JymNils/Kokoro-TTSS/blob/main/app.py); [tts.ai Kokoro voices](https://tts.ai/voices/kokoro/?lang=ja); [GitHub hexgrad/kokoro](https://github.com/hexgrad/kokoro)
- Corre en CPU (modelo <2 GB) — [Clore.ai guía Kokoro](https://docs.clore.ai/guides/guides_v2-es/audio-y-voz/kokoro-tts). No se encontró benchmark de velocidad de las voces españolas en CPU (tutorial de AssemblyAI con pruebas CPU: [AssemblyAI](https://www.assemblyai.com/blog/how-to-run-kokoro-tts-locally)).

**Piper**
- Repositorio de voces rhasspy/piper-voices etiquetado MIT; carpeta es/es_MX con voz `es_MX-ald-medium.onnx` (~63 MB) + JSON; un commit de mar-2024 añadió voces adicionales — [HF rhasspy/piper-voices es_MX](https://huggingface.co/rhasspy/piper-voices/tree/293cad0539066f86e6bce3b9780c472cc9157489/es/es_MX)
- Existe una voz mexicana comunitaria no oficial `es_MX-claude-14947-epoch-high.onnx` — [HF Space HirCoir/Piper-TTS-Spanish](https://huggingface.co/spaces/HirCoir/Piper-TTS-Spanish/tree/main); y otra `es_MX-gabriela-medium` (licencia no indicada) — [HF AIHeaven](https://huggingface.co/AIHeaven/piper_unofficial_voices/blob/main/es/es_MX-gabriela-medium.tar.gz)

**Chatterbox (Resemble AI)**
- Tarjeta HF con licencia MIT; Resemble afirma que V3 es MIT y permite uso comercial — [HF ResembleAI/chatterbox](https://huggingface.co/ResembleAI/chatterbox); [Resemble Chatterbox Multilingual](https://www.resemble.ai/learn/models/chatterbox-multilingual)
- Finetunes dedicados de idioma único incl. **español LatAm/México** (`ResembleAI/Chatterbox-Multilingual-es-mx-latam`) y español de España — [HF Chatterbox-Multilingual-es-mx-latam](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-es-mx-latam)
- V3 multilingüe: 25 idiomas con marca de agua embebida (watermarking Perth) — [Resemble V3](https://www.resemble.ai/resources/chatterbox-multilingual-v3-tts-with-embedded-watermarking-for-25-languages)
- Resemble indica que desde agosto 2026 Chatterbox se "retiró comercialmente" como producto de pago pero sigue abierto y libre para construir encima (Voice AI Research) — [Resemble research archive](https://resemble.ai/introducing-chatterbox-multilingual-open-source-tts-for-23-languages). La versión empaquetada por NVIDIA NIM usa otro acuerdo (NVIDIA Open Model Agreement) — [NVIDIA model card](https://build.nvidia.com/resembleai/chatterbox-multilingual-tts/modelcard)

**Coqui XTTS-v2**
- Pesos bajo Coqui Public Model License 1.0.0: solo uso **no comercial** del modelo y sus salidas — [HF coqui/XTTS-v2 LICENSE](https://huggingface.co/coqui/XTTS-v2/commits/v2.0.3/LICENSE.txt)
- Coqui pedía contactar licensing@coqui.ai para uso comercial; un blog afirma cierre de Coqui en ene-2024 y que ya no se venden licencias (no confirmado oficialmente) — [HF discusión XTTS-v1](https://huggingface.co/coqui/XTTS-v1/discussions/11); [localaimaster](https://localaimaster.com/blog/xtts-coqui-commercial-license); [GitHub discusión #4145](https://github.com/coqui-ai/TTS/discussions/4145)

**Fish Speech / OpenAudio**
- OpenAudio S1-mini: CC-BY-NC-SA-4.0, "non-commercial use ONLY"; código Apache pero pesos NC — [HF fishaudio/s1-mini](https://huggingface.co/fishaudio/s1-mini); S1 completo (4B) es propietario — [mirror](https://huggingface.co/cocktailpeanut/oa)
- S2 Pro: licencia de investigación/no comercial; uso comercial requiere licencia aparte — [HF fishaudio/s2-pro LICENSE](https://huggingface.co/fishaudio/s2-pro/blob/main/LICENSE.md)

**edge-tts**
- Usa el servicio "Read Aloud" de Edge; solo acepta SSML generado por Edge (SSML personalizado bloqueado por Microsoft) — [GitHub rany2/edge-tts](https://github.com/rany2/edge-tts); [PyPI edge-tts](https://pypi.org/project/edge-tts/)
- Ha habido caídas por cambios de Microsoft en el servicio — [HF forum](https://huggingface.co/datasets/John6666/forum2/blob/main/edge_tts_hf_colab_1.md)
- Estado de ToS: zona gris, sin SLA (análisis mar-2026) — [Wikidocs análisis](https://wikidocs.net/blog/@jaehong/9554/); Microsoft Q&A sobre uso comercial sin respuesta definitiva — [MS Q&A](https://learn.microsoft.com/answers/a/12839267); [MS Q&A 2](https://learn.microsoft.com/en-us/answers/questions/2088770/are-opensource-edge-tts-free-for-commercial-use)

**Gemini TTS (free tier)**
- Google no publica en docs cifras fijas RPD/RPM para modelos TTS; remite a AI Studio — [Google AI dev forum](https://discuss.ai.google.dev/t/what-are-the-rpd-rpm-and-tpm-limits-for-gemini-3-1-flash-tts-preview-per-tier/141793); [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits). El free tier se describe como "lower rate limits for testing purposes" — [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing?authuser=6). Los RPD se reinician a medianoche hora del Pacífico.

### Inferences
- Ranking recomendado para canal monetizado en CPU: (1) Kokoro (ef_dora/em_alex) — rápido, Apache-2.0; acento neutro/español más que mexicano marcado. (2) Chatterbox es-mx-latam — mejor naturalidad y acento mexicano, MIT, pero modelo ~0.5B: en CPU de 4 vCPU esperar generación más lenta que tiempo real (no verificado con benchmark; generar por lotes nocturnos). (3) Piper es_MX — instantáneo en CPU pero más robótico. (4) edge-tts (es-MX-DaliaNeural / es-MX-JorgeNeural) como opción de máxima calidad gratis pero con riesgo de rotura/ToS; mantener fallback local. (5) Gemini TTS free tier: útil para pruebas; los términos del free tier de Google permiten usar datos para mejorar productos y límites cambiantes → no depender en producción.
- Instalación rápida: `pip install kokoro soundfile` + `apt install espeak-ng`; `KPipeline(lang_code='e')` voice `ef_dora`. Piper: `pip install piper-tts` y descargar `es_MX-ald-medium.onnx`. Chatterbox: `pip install chatterbox-tts` (requiere torch CPU).
- Descartar XTTS-v2, Fish/OpenAudio (y F5-TTS, ver Gaps) para contenido monetizado.

### Gaps
- No se pudo confirmar la licencia actual de los pesos de F5-TTS (históricamente CC-BY-NC por entrenarse con Emilia) — verificar en HF SWivid/F5-TTS.
- No se encontraron benchmarks publicados de RTF en CPU para Kokoro-español ni Chatterbox multilingüe.
- No se verificó la licencia específica del repo `Chatterbox-Multilingual-es-mx-latam` (solo la del base: MIT).
- No se investigaron otros TTS nuevos de 2025–2026 (p. ej. Dia, Orpheus, Spark-TTS, VibeVoice, Kyutai TTS) por límite de llamadas.

## 2. Subtítulos y timestamps por palabra

### Takeaway
faster-whisper (CTranslate2, int8) es la opción estándar en CPU: el modelo `small` int8 transcribe ~7.6× más rápido que tiempo real en 8 hilos; como el guion ya lo genera el LLM, basta alinear (word_timestamps=True) y generar ASS con estilo karaoke que ffmpeg quema con libass.

### Cited Findings
- Benchmark oficial: modelo small, int8, CPU i7-12700K 8 hilos, beam 5 → 13 min de audio en 1m42s (vs 6m58s openai/whisper); con batch_size=8 baja a 51 s — [GitHub SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- En Xeon Gold 6226R (8 hilos) versión anterior: 2m04s int8 vs 2m44s fp32 — [PyPI faster-whisper 0.9.0](https://pypi.org/project/faster-whisper/0.9.0)
- Guía de terceros: small ≈ 6× tiempo real en CPU moderna — [bestllmfor.com](https://bestllmfor.com/guide/faster-whisper-transcription-rapide/)

### Inferences
- Estimación: 60 s de voz con `small` int8 en 4 vCPU de VPS ≈ 15–25 s; con `medium` ≈ 1 min. Para español, `small` o `medium` con `language="es"` y `word_timestamps=True`.
- Alternativa: Kokoro y edge-tts ya devuelven marcas de tiempo/limites de palabra (edge-tts emite WordBoundary → subtítulos sin Whisper). whisper.cpp útil si no se quiere Python; WhisperX añade alineación forzada (wav2vec2) más precisa pero más pesada.
- Subtítulos karaoke: generar `.ass` con tags `{\k<cs>}` o una línea por palabra resaltada y quemar con `ffmpeg -vf "ass=subs.ass"`.

### Gaps
- No se obtuvieron benchmarks específicos de whisper.cpp/WhisperX en VPS Hostinger.

## 3. Visuales: stock gratis, imágenes IA gratis, video IA

### Takeaway
Para coste cero automatizable: **Pexels API + Pixabay API** (uso comercial sin atribución, API gratuita) para b-roll; **Cloudflare Workers AI (10.000 neurons/día gratis, FLUX.1 schnell)** como generador de imágenes IA por API; Pollinations como respaldo (ahora requiere key). Stable Diffusion en CPU es técnicamente posible pero lento. Los generadores de video IA gratuitos (Veo en Flow, Kling, Hailuo) **son solo web/app, sin API gratuita** y con marca de agua/restricciones comerciales → no automatizables a coste cero.

### Cited Findings
**Pexels**
- Contenido usable para fines personales y comerciales sin atribución; la atribución se anima pero no es obligatoria — [Pexels help: licencia](https://help.pexels.com/hc/en-us/articles/360042295174-What-is-the-license-of-the-photos-and-videos-on-Pexels); [Pexels ToS](https://pexels.com/terms-of-service)
- Personas identificables, logos y marcas pueden tener derechos separados; personas identificables no pueden mostrarse en mala luz ni para promoción política — [Pexels reglas](https://help.pexels.com/hc/en-us/articles/360042332714-What-are-the-rules-for-using-Pexels-photos-or-videos); [Pexels política](https://help.pexels.com/hc/en-us/articles/360043229813-Can-I-use-photos-and-videos-from-Pexels-in-a-political-campaign)
- API: mismas condiciones de ToS; prohibido recolectar a escala para entrenar IA; pide enlace visible a Pexels; cumpliendo términos se pueden obtener peticiones ilimitadas gratis — [python-pexels guidelines](https://python-pexels.readthedocs.io/en/latest/guidelines.html); [Pexels ToS](https://pexels.com/terms-of-service)

**Pixabay**
- Fotos, ilustraciones, videos, música y SFX gratis para uso comercial y no comercial sin atribución obligatoria — [Pixabay FAQ](https://pixabay.com/en/service/faq/)
- No se puede redistribuir contenido de forma "standalone"; marcas reconocibles no para uso comercial; un filtro o recorte menor no basta para transformarlo, pero integrarlo en un montaje de video sí cuenta como obra mayor — [Pixabay License Summary](https://pixabay.com/id/service/license)

**Cloudflare Workers AI**
- 10.000 Neurons/día gratis, reinicio 00:00 UTC; excedente $0.011/1.000 neurons (solo en Workers Paid) — [Cloudflare Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- flux-1-schnell: 4.80 neurons por tile 512×512 y 9.60 neurons por step; 4 steps por defecto, máx. 8 — [Cloudflare pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/); [Cloudflare flux-1-schnell](https://developers.cloudflare.com:2053/workers-ai/models/flux-1-schnell)
- Guía de terceros sobre usar Claude Code + Cloudflare para imágenes gratis (afirma "ilimitado", contradicho por el tope diario) — [learnwithhasan](https://learnwithhasan.com/guide/free-ai-images-claude-code-cloudflare/)

**Pollinations.ai**
- Fuentes de terceros: acceso anónimo limitado (~1 petición/15 s, sin SLA); cuenta gratis sube límite y quita marca de agua — [michaelcurrin cheatsheet](https://michaelcurrin.github.io/dev-cheatsheets/cheatsheets/artificial-intelligence/pollinations-ai.html); artículo 2026 dice que ahora exige key (enter.pollinations.ai) — [apiframe 2026](https://apiframe.ai/blog/free-ai-image-generation-api-2026); docs API — [GitHub APIDOCS](https://github.com/pollinations/pollinations/blob/master/APIDOCS.md)
- FLUX.1 schnell es Apache 2.0 (salidas uso comercial OK); FLUX.1 dev es no comercial — [apiframe 2026](https://apiframe.ai/blog/free-ai-image-generation-api-2026)

**Gemini/Imagen free tier**
- La página de precios indica que el free tier no está disponible para el modelo de generación de imágenes; foros reportan 429 en free tier para gemini-2.5-flash-image — [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing?authuser=6); [Google AI forum](https://discuss.ai.google.dev/t/i-keep-getting-429-on-image-generation-requests/116437)

**Video IA gratis**
- Google Flow: 50 créditos gratis/día sin suscripción; Veo 3.1 Lite = 10 créditos/clip; Quality = 100; acceso gratis en la app, no en la API — [Krea blog 2026](https://www.krea.ai/blog/best-free-ai-video-generators-in-2026); API Veo sin free tier — [DEV](https://dev.to/diwushennian4955/free-veo-3-api-alternative-generate-ai-videos-free-no-credit-card-required-h01)
- Kling: ~66 créditos/día gratis (otra fuente dice 166), salida 720p — [Atlas Cloud](https://www.atlascloud.ai/blog/tips/10-best-ai-video-generators-free-no-subscription-in-2026); [DEV abr-2026](https://dev.to/build996/free-ai-video-generators-in-2026-kling-vs-pika-vs-heygen-compared-39k6)
- Hailuo: algunos clips/día de 6 s; la mayoría de free tiers llevan marca de agua y restringen uso comercial — [WaveSpeedAI](https://www.wavespeed.ai/blog/posts/best-free-ai-video-generators-2026/)
- Sora: no construir sobre él (API programada para cerrar 24-sep-2026 según Krea) — [Krea](https://www.krea.ai/blog/best-free-ai-video-generators-in-2026)

### Inferences
- Estimación: con 10.000 neurons/día, FLUX schnell 4 steps ≈ 38 neurons/imagen → ~260 imágenes/día gratis (si cuenta el tile, mucho más). Suficiente para ~10–25 shorts/día con 8–15 imágenes cada uno. Animar con zoom/pan (Ken Burns) en ffmpeg `zoompan`.
- Cuidado: no usar FLUX dev ni modelos NC vía agregadores para contenido monetizado.
- Video IA gratuito: solo manual (Flow/Kling/Hailuo web), con marca de agua y/o sin derechos comerciales → excluir de la tubería automática; automatizarlos vía scraping de navegador violaría ToS.
- SD en CPU: posible con SD-Turbo/SDXL-Turbo u OpenVINO/FastSD CPU (pocos segundos–decenas de segundos por imagen 512px en 4 vCPU, estimación no verificada) — alternativa offline si Cloudflare falla.
- Unsplash/Coverr: no verificados en esta investigación.

### Gaps
- No se verificaron términos de Unsplash API ni Coverr, ni límites numéricos de la API de Pixabay/Pexels (históricamente 200 req/h Pexels, 100 req/60 s Pixabay — sin fuente en esta sesión).
- No se verificó el ToS comercial propio de Pollinations ni free tier HF Inference.
- No se encontraron benchmarks 2026 de Stable Diffusion en CPU.

## 4. Montaje/edición de video y tiempo de render en CPU

### Takeaway
**ffmpeg puro (filtros concat/zoompan/overlay/ass) orquestado por scripts que Claude Code escribe** es lo más rápido y sin licencias problemáticas; MoviePy 2.x es cómodo pero más lento. **Remotion es gratuito para individuos y equipos ≤3 personas (incluso uso comercial)**, idéntico funcionalmente a la licencia de empresa, pero renderiza vía Chromium headless → más pesado en CPU.

### Cited Findings
- Remotion: gratis para individuos (uso personal o comercial) y organizaciones de hasta 3 personas; sin diferencia de funcionalidad con Company License; licencia de empresa: "Automators" $0.01/render con mínimo $100/mes, "Creators" $25/asiento/mes; Enterprise desde $500/mes — [Remotion license FAQ](https://www.remotion.dev/docs/license/faq); [Remotion pricing](https://www.remotion.dev/docs/license/pricing); [LICENSE.md](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)

### Inferences
- Para un solo creador, Remotion es legalmente gratis; útil para plantillas animadas (títulos, subtítulos animados tipo "Hormozi"). Render en 4 vCPU: estimación 2–5 min por short de 60 s 1080×1920 (no verificado).
- ffmpeg: un short de 60 s 1080×1920 con imágenes+zoompan+ASS+mezcla de audio con `libx264 -preset veryfast` ≈ 1–3 min en 4 vCPU (estimación). `zoompan` es el filtro más caro; pre-escalar imágenes reduce tiempo.
- Revideo (fork MIT de Motion Canvas con render headless), Motion Canvas (MIT) y Editly (MIT, JSON→video sobre ffmpeg) son alternativas sin restricciones de licencia — licencias no verificadas en esta sesión.

### Gaps
- No se pudo abrir remotion.dev directamente (dominio bloqueado); datos vía fragmentos de las páginas oficiales.
- No se hallaron benchmarks publicados de render CPU para MoviePy 2.x, Remotion, Revideo o Editly.

## 5. Música y SFX libres para contenido monetizado

### Takeaway
Usar **YouTube Audio Library** y **Pixabay Music/SFX** (comercial, sin atribución) descargando una biblioteca local de pistas; **no** usar Suno free (no comercial) ni pesos MusicGen (CC-BY-NC, ver Gaps).

### Cited Findings
- Pixabay incluye música y efectos de sonido gratis para uso comercial — [Pixabay FAQ](https://pixabay.com/en/service/faq/)
- YouTube Audio Library es fuente de música y SFX libres de regalías; contenido CC BY se puede monetizar si la licencia lo permite; YouTube no puede otorgar derechos sobre contenido ajeno — [YouTube license types](https://support.google.com/youtube/answer/2797468)
- Suno plan gratis: solo uso personal no comercial; Suno conserva la propiedad; suscribirse después no otorga derechos retroactivos — [Suno help](https://help.suno.com/en/articles/9602241); [Suno rights](https://help.suno.com/en/categories/550145-rights). Nuevos términos (sep-2026) limitan descargas incluso en planes de pago — [Suno blog ToS](https://about.suno.com/blog/suno-updates-tos)

### Inferences
- Pixabay Music no tiene API pública de música (estimación de conocimiento previo, no verificada): descargar manualmente ~50–100 pistas una vez y rotarlas por "mood". Ojo: algunas pistas de Pixabay están registradas en Content ID por sus autores y pueden generar reclamaciones; preferir YouTube Audio Library para evitar claims.

### Gaps
- Licencia de MusicGen (pesos CC-BY-NC 4.0 según conocimiento previo) no verificada en esta sesión; Udio y Free Music Archive no investigados.

## 6. Miniaturas (thumbnails) gratis

### Takeaway
Generar fondo con FLUX schnell (Cloudflare) o frame del video, y componer texto con Pillow o con HTML/CSS renderizado por Playwright (Chromium headless) — todo local, coste cero.

### Cited Findings
- No se buscaron fuentes específicas (límite de llamadas). Pillow (licencia HPND) y Playwright (Apache-2.0) son de licencia permisiva — sin cita en esta sesión.

### Inferences
- Plantilla HTML 1280×720 con fuente gruesa, contorno y rostro/objeto IA; `page.screenshot()` en Playwright tarda <2 s en CPU (estimación). Shorts no necesitan miniatura personalizada vía API.

### Gaps
- Sin fuentes verificadas para esta sección.

## 7. Tiempo y recursos estimados por video de 60 s en VPS 4 vCPU / 16 GB

### Takeaway
Estimación total (sin benchmark directo): **~3–8 min por short de 60 s** con Kokoro/Piper + faster-whisper small + imágenes Cloudflare + ffmpeg; 10–20 min si se usa Chatterbox en CPU o Remotion. Un VPS 4 vCPU puede producir decenas de shorts/día.

### Cited Findings
- Único dato medido: faster-whisper small int8 ≈ 7.6× tiempo real en 8 hilos — [GitHub faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- Cuota de imágenes: 10.000 neurons/día Cloudflare — [Cloudflare pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)

### Inferences
- Desglose estimado (4 vCPU): guion LLM vía Claude Code (incluido en Pro) ~30 s; TTS Kokoro ~10–30 s (Piper <5 s; Chatterbox varios minutos); Whisper small ~15–25 s; 8–12 imágenes Cloudflare ~1 min (red); ffmpeg render 1–3 min. RAM: Kokoro <1 GB, whisper small ~1 GB, Chatterbox ~3–4 GB, Chromium/Remotion 1–2 GB.
- Largo 16:9 de 8–10 min: escala aprox. lineal → 30–60 min por video; programar en cola nocturna (n8n cron o systemd timer).

### Gaps
- Todas las cifras de tiempo salvo faster-whisper son estimaciones del investigador; se recomienda medir en el VPS real.
