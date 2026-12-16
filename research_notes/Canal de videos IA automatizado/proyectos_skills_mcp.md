# Bloques reutilizables (open source, Skills, MCP, n8n) para una fábrica de vídeos faceless orquestada por Claude Code — catálogo dic. 2026

> Contexto: VPS Hostinger solo CPU, Claude Code Pro, n8n autoalojado; pipeline Python existente (edge-tts + Pexels + ffmpeg ASS + YouTube Data API) en español.
> Limitaciones de método: la API de GitHub estaba bloqueada en esta sesión, así que las estrellas salen de la página del repo vista vía WebFetch (dic. 2026). Las fechas del último commit casi nunca eran visibles. No se pudo acceder a n8n.io, remotion.dev ni jeremyknox.ai (bloqueados por la red de la sesión). Esos datos van en Gaps.

## 1. Generadores open source de vídeos "faceless": cuáles se mantienen y cuáles admiten español y proveedores gratuitos

### Takeaway
MoneyPrinterTurbo es, con diferencia, el generador más popular y completo. Es MIT, tiene API REST, funciona en CPU y admite edge-tts, Ollama, Pexels y Pixabay gratis, además de un documento Skill para agentes. Es el único "todo en uno" que encaja casi sin coste con el stack del usuario. short-video-maker (gyoridavid) está ARCHIVADO y solo funciona en inglés. ShortGPT admite español vía EdgeTTS pero depende de OpenAI. MoneyPrinterV2 es AGPL y tiene otro enfoque (bots y afiliados).

### Cited Findings
**MoneyPrinterTurbo (harry0703)**
- 149.4k estrellas, 24.1k forks, licencia MIT, 1.340 commits. La fecha del último commit no aparece en la página. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- LLMs: OpenAI, Claude, Gemini, DeepSeek, Qwen, Grok, Moonshot, etc. Pasarelas OpenRouter, Groq, LiteLLM y OneAPI. **Ollama local** soportado. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- TTS: **Edge TTS gratis y sin clave (por defecto)**. También Azure, Gemini, ElevenLabs, **Kokoro autoalojado**, Chatterbox autoalojado, Fish Audio y VoxCPM (clonación de voz). — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- Material de stock: **Pexels y Pixabay (gratis)**, Coverr y subida de material local. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- Requisitos: mínimo 4 núcleos de CPU y 4 GB de RAM (recomendado 8 GB). No necesita GPU, aunque se recomienda una para Whisper local. Docker con imagen precompilada en GHCR. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- Interfaces: WebUI, **API REST en :8080 (/docs)**, CLI con lotes JSON/JSONL y "AI Agent: puede ser manejado por un agente que lee su documento Skill". No menciona MCP. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)
- Guiones en varios idiomas. Español no se menciona explícitamente. La página contiene mucha promoción de patrocinadores. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)

**short-video-maker (gyoridavid): Kokoro + Remotion + Whisper.cpp + Pexels, con MCP**
- **Repositorio archivado (solo lectura)**: "archived, feel free to fork it!". 1.5k estrellas, MIT. — [GitHub](https://github.com/gyoridavid/short-video-maker)
- **Solo voz en inglés**: según la FAQ, "Kokoro-js only supports English". Español NO soportado. — [GitHub](https://github.com/gyoridavid/short-video-maker)
- Necesita ≥3 GB de RAM libre (4 recomendados), ≥2 vCPU y 5 GB de disco. Imágenes Docker `latest-tiny`, `latest` y `latest-cuda`. — [GitHub](https://github.com/gyoridavid/short-video-maker)
- MCP en `/mcp/sse` con las herramientas `create-short-video` y `get-video-status`. REST en :3123. Pensado para n8n. — [GitHub](https://github.com/gyoridavid/short-video-maker)

**ShortGPT (RayVentura)**
- ~8.3k estrellas, MIT, "Experimental AI framework". No figura como archivado. — [GitHub](https://github.com/RayVentura/ShortGPT)
- Usa OpenAI (guion) y ElevenLabs (voz), ambos de pago. Alternativa gratuita: **EdgeTTS, con el español listado explícitamente** y más de 30 idiomas. Pexels para el fondo. Gradio en :31415 y Docker. — [GitHub](https://github.com/RayVentura/ShortGPT)

**MoneyPrinterV2 (FujiwaraChoki)**
- 32.7k estrellas, **AGPL-3.0**, 54 issues y 43 PRs abiertos. Funciones: bot de Twitter, automatización de YouTube Shorts con planificación, afiliados de Amazon y outreach. Se declara "for educational purposes only". — [GitHub](https://github.com/FujiwaraChoki/MoneyPrinterV2)

**VideoLingo (Huanshere)**: traducción y doblaje de subtítulos, no generación de vídeos
- 19.7k estrellas, Apache-2.0. ASR local (Qwen3-ASR), LLM vía API compatible con OpenAI y TTS Edge TTS, GPT-SoVITS o F5-TTS entre otros. Docker orientado a GPU NVIDIA. El español aparece como idioma de entrada. — [GitHub](https://github.com/Huanshere/VideoLingo)

**AI-Youtube-Shorts-Generator (SamurAIGPT)**: recorta vídeos largos en Shorts
- 6.8k estrellas, MIT. En el modo por defecto necesita la clave de pago de MuAPI. El modo local usa faster-whisper (puede ir en CPU) pero sigue necesitando OpenAI o Gemini para clasificar los momentos destacados. Está muy ligado a un proveedor comercial. — [GitHub](https://github.com/SamurAIGPT/AI-Youtube-Shorts-Generator)

**Repos nuevos de 2025–2026 orientados a Claude Code**
- **yashaiguy-dev/faceless-youtube-agents** (44★, MIT): extrae el "ADN viral" de un canal con transcripciones de yt-dlp, genera guion, imágenes y voz, monta con FFmpeg y sube a YouTube como borrador privado. Guarda el estado en `state/<run_id>.json` para reanudar. Se ejecuta en bucle con `/loop` de Claude Code e incluye `CLAUDE.md`, `AGENT_GUIDE.md` y `skills/`. **Requiere Gathos (de pago) para imagen y TTS**. Con la cuota por defecto permite unas 6 subidas al día. — [GitHub](https://github.com/yashaiguy-dev/faceless-youtube-agents)
- **roeea2/faceless-youtube-video-creation** (4★, MIT, 1 commit): es una Skill de Claude Code (`/faceless-video`). Hace guion con investigación, Whisper local para tiempos y SRT, una imagen por beat, unión con FFmpeg y subida con la YouTube Data API. Paga ElevenLabs (clonación) y Higgsfield (unos 200 créditos por vídeo de 10 min), aunque el backend de imágenes es intercambiable. **Un proyecto de Google sin verificar solo puede subir vídeos como Privado**. — [GitHub](https://github.com/roeea2/faceless-youtube-video-creation)
- **Karthikvarmamkv/faceless-youtube-automation**: CLI en Python. Claude se encarga del guion, los highlights y los metadatos, y sube borradores privados. — [búsqueda](https://github.com/Karthikvarmamkv/faceless-youtube-automation) (no verificado en detalle)

### Inferences
- Para un VPS solo CPU, en español y a coste cero, lo más pragmático es **mantener el pipeline propio** y robar ideas o piezas. Por ejemplo: la reanudación por estado JSON de faceless-youtube-agents, el patrón "una imagen por timestamp de Whisper" de roeea2 y los proveedores enchufables de MoneyPrinterTurbo. Alternativa: desplegar MoneyPrinterTurbo en Docker como microservicio REST y que Claude Code lo llame.
- short-video-maker no sirve tal cual (archivado y solo en inglés). Su arquitectura MCP + REST + n8n sí es un buen modelo a copiar.
- MoneyPrinterTurbo + edge-tts + Pexels/Pixabay + Ollama o el propio Claude Code como redactor reproducen el pipeline del usuario sin coste extra. Con 4 GB de RAM mínimo, cabe en un VPS KVM 2 o superior de Hostinger (inferencia; el plan del usuario no se conoce).

### Gaps
- Fechas reales del último commit de cada repo (la API de GitHub estaba bloqueada y la página no las muestra).
- Calidad real de la voz en español de edge-tts frente a Kokoro (`ef_dora`) en estos generadores: sin benchmark.
- Auto-YouTube-Shorts y otros clones menores no se revisaron por límite de llamadas.

## 2. Skills y plugins de Claude Code relevantes para vídeo

### Takeaway
Las Agent Skills oficiales de Remotion (remotion-dev/skills, 9.6k★) son el bloque más maduro para que Claude Code programe plantillas de vídeo en React/Remotion. Remotion es gratis para individuos y empresas de hasta 3 personas. El repo anthropics/skills no tiene una skill de vídeo. Las skills se instalan copiando la carpeta a `~/.claude/skills/` o mediante marketplaces de plugins (`/plugin marketplace add`).

### Cited Findings
- **remotion-dev/skills**: 9.6k★, 105 commits. Incluye 14 skills: `/remotion-best-practices`, `/remotion-create`, `/remotion-markup`, `/remotion-studio`, `/remotion-render`, `/remotion-captions` (subtítulos), `/remotion-elements`, `/remotion-docs`, `/remotion-license`, `/remotion-upgrade`, `/remotion-multimedia`, etc. Se instala con `npx remotion skills add` (dentro de un proyecto), `npx skills add remotion-dev/skills`, `gh skill install remotion-dev/skills` o `npx create-video@latest --skills`. — [GitHub](https://github.com/remotion-dev/skills)
- **Licencia de Remotion**: gratis para individuos y empresas con fines de lucro de hasta 3 empleados, con uso comercial y todas las funciones. A partir de ahí, Company License (Creators 25 $/asiento/mes). La plantilla cuenta para toda la organización. El LICENSE.md anuncia cambios en Remotion 5.0. — [FAQ](https://www.remotion.dev/docs/license/faq), [LICENSE](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md), [pricing](https://www.remotion.dev/docs/license/pricing)
- **anthropics/skills**: ~208.7k★. La mayoría de las skills son Apache 2.0 (docx, pdf, pptx y xlsx también). Categorías: Creative & Design, Development & Technical y Enterprise & Communication. **No incluye una skill de vídeo dedicada**. Instalación: `/plugin marketplace add anthropics/skills` y luego `/plugin install document-skills@anthropic-agent-skills` o `example-skills@anthropic-agent-skills`. Formato: carpeta con `SKILL.md` y frontmatter YAML (`name`, `description`). — [GitHub](https://github.com/anthropics/skills)
- **Instalación manual de skills**: `mkdir -p ~/.claude/skills && cp -R <skill> ~/.claude/skills/`, reiniciar Claude Code e invocar con `/nombre`. — [roeea2 README](https://github.com/roeea2/faceless-youtube-video-creation)
- **czlonkowski/n8n-skills**: Claude Skills para construir workflows de n8n listos para producción. Lo enlaza n8n-mcp. — [n8n-mcp README](https://github.com/czlonkowski/n8n-mcp)
- **Directorios comunitarios de skills** con skills "faceless youtube", por ejemplo "oyi77-faceless-youtube" en skillsdirectory.com y "ai-youtube-automation" en skills.lc. Esta última combina servicios de pago (ElevenLabs, Kling, InVideo, Midjourney). — [skillsdirectory](https://www.skillsdirectory.com/skills/oyi77-faceless-youtube), [skills.lc](https://skills.lc/jlien/skills/jlien-skills-content-ai-youtube-automation-skill-md)
- MoneyPrinterTurbo publica un "documento Skill" para que lo maneje un agente. — [GitHub](https://github.com/harry0703/MoneyPrinterTurbo)

### Inferences
- La recomendación es crear skills propias en `~/.claude/skills/` o `.claude/skills/` del repo, por ejemplo `/guion-es`, `/render-short` y `/publicar`, que envuelvan los scripts Python existentes. Es gratis y da control total. Remotion skills solo compensa si se quiere subir la calidad visual (animaciones y captions tipo "karaoke"). El render de Remotion en CPU es pesado (según el README de short-video-maker, "Remotion is CPU-heavy").
- Las skills comunitarias de los directorios no se auditaron: conviene revisarlas antes de instalarlas (riesgo de prompt injection y de dependencias de pago).

### Gaps
- No se pudo verificar la licencia del propio repo remotion-dev/skills (no aparecía en la página).
- No se encontró ninguna "ffmpeg skill" oficial de referencia. Existen MCPs (sección 3), pero no una skill canónica.

## 3. Servidores MCP útiles (vídeo/ffmpeg, YouTube, TTS, n8n, navegador)

### Takeaway
n8n-mcp (czlonkowski, 23.4k★, MIT) es la pieza de más valor: permite a Claude Code crear, validar y editar workflows del n8n autoalojado vía su API pública. Para vídeo hay varios MCP de FFmpeg (mcp-video/Kinocut, ffmpeg-mcp-server npm, vfx-mcp). Para YouTube hay MCPs comunitarios que cubren subida y analítica, pero todos requieren OAuth propio y están limitados por la cuota de 10k unidades (subida = 1.600 unidades).

### Cited Findings
- **n8n-mcp (czlonkowski)**: 23.4k★, MIT. Documenta 4.104 nodos y 2.352 plantillas. 7 herramientas de documentación y validación más 22 de gestión (crear, actualizar, borrar, validar, autofix y rollback de workflows, credenciales y data tables) con `N8N_API_URL` + `N8N_API_KEY`. Se instala con npx, Docker o local. Tiene un hosted gratuito de 100 llamadas/día, pero el autoalojado es gratis. Recomienda probar en staging. — [GitHub](https://github.com/czlonkowski/n8n-mcp)
- **MCPs de FFmpeg**:
  - mcp-video, renombrado Kinocut (Apache-2.0, 81–83 herramientas: trim, merge, texto, audio, filtros, detección de escenas, transcripción; pip/uvx). — [PyPI](https://pypi.org/project/mcp-video/1.2.1/), [docs](https://kyanitelabs.github.io/mcp-video/)
  - ffmpeg-mcp-server en npm (cortar, concatenar, imagen→vídeo, quitar silencios y comando FFmpeg crudo; compatible con Claude Code). — [Socket](https://socket.dev/npm/package/ffmpeg-mcp-server)
  - vfx-mcp (FastMCP, Python 3.13+). — [mcpservers.org](https://mcpservers.org/servers/conneroisu/vfx-mcp)
  - Video_Editor_MCP. — [GitHub](https://github.com/Kush36Agrawal/Video_Editor_MCP)
  - video-creator/ffmpeg-mcp (154★, MIT). — [Enterprise DNA](https://enterprisedna.co/directories/mcp/video-creator-ffmpeg-mcp)
  - video-dev/ffmpeg-mcp-comp está marcado "EXPLORATION ONLY - NOT FOR PRODUCTION". — [GitHub](https://www.github.com/video-dev/ffmpeg-mcp-comp)
- **MCPs de YouTube**:
  - youtube-complete-mcp (PyPI, uvx): Data, Analytics y Reporting API, con subida, analítica y comentarios. — [PyPI](https://pypi.org/project/youtube-complete-mcp/)
  - maagpi-youtube-mcp: subida, publicación programada, analítica, moderación y multi-canal. La herramienta de subida cuesta 1.600 unidades de cuota. — [mcpservers.org](https://mcpservers.org/servers/vamsi-kodimela/maagpi-youtube-mcp)
  - youtube-studio-mcp: analítica, metadatos y miniaturas, local por stdio, sin subida. — [mcpservers.org](https://mcpservers.org/ja/servers/i1s-abhishek/youtube-studio-mcp)
  - ZubeidHendricks/youtube-mcp-server. — [GitHub](https://github.com/ZubeidHendricks/youtube-mcp-server)
  - Listado de Glama con 40 herramientas. — [Glama](https://glama.ai/mcp/servers/bsykxz0zb9)
  - Zernio: MCP hospedado que requiere cuenta. — [Zernio](https://zernio.com/youtube-mcp)
- **MCP de generación de vídeo**: short-video-maker expone MCP (`create-short-video`), pero está archivado y solo en inglés. — [GitHub](https://github.com/gyoridavid/short-video-maker)
- **MCP de tendencias**: trendspyg (open source) trae CLI y un servidor MCP para Claude, como alternativa a pytrends. — [GitHub](https://github.com/flack0x/trendspyg)
- **TTS como servicio local**: Kokoro-FastAPI (5.8k★, Apache-2.0) ofrece imagen Docker CPU `ghcr.io/remsky/kokoro-fastapi-cpu`, API compatible con OpenAI `/v1/audio/speech`, **español soportado (voz `ef_dora`)** y una latencia de primer token de unos 3,5 s en un i7 antiguo. No es un MCP, pero sí una API REST trivial de envolver. — [GitHub](https://github.com/remsky/Kokoro-FastAPI)
- Imagen y vídeo vía MCP de pago: Higgsfield MCP (`claude mcp add --transport http higgsfield <url>`), usado en tutoriales de Claude Code. — [roeea2](https://github.com/roeea2/faceless-youtube-video-creation), [oakgen resumen](https://oakgen.ai/youtube-summaries/automate-high-quality-faceless-youtube-channels-with-claude-code-EChXCPolIDQ)

### Inferences
- Con FFmpeg y scripts Python ya en marcha, un MCP de FFmpeg aporta poco. Claude Code puede llamar a `ffmpeg` y a los scripts por Bash directamente, con menos contexto consumido. Los MCPs tienen sentido sobre todo para n8n (n8n-mcp) y, opcionalmente, para la analítica de YouTube.
- Cuota de YouTube Data API: subir cuesta 1.600 unidades. Con la cuota por defecto salen unas 6 subidas al día, cifra que coincide con faceless-youtube-agents. Basta para un canal.
- Playwright MCP (microsoft/playwright-mcp) sería útil para tareas sin API (por ejemplo TikTok), pero no se verificó en esta investigación.

### Gaps
- Estrellas y mantenimiento de los MCP de YouTube y FFmpeg (no se pudieron consultar los repos).
- Playwright MCP y MCPs de imagen con backend gratuito (Pollinations, ComfyUI/SD local) no se verificaron.
- No se halló un MCP de TTS en español maduro. Kokoro-FastAPI y edge-tts se usan vía REST o CLI.

## 4. Plantillas n8n para YouTube/TikTok faceless: pago frente a gratuito, NCA Toolkit

### Takeaway
La gran mayoría de las plantillas de n8n.io dependen de al menos un servicio de pago (ElevenLabs, JSON2Video, Creatomate, Orshot, Sora, Zvid). La forma de coste cero es n8n + un servicio multimedia autoalojado: No-Code Architects Toolkit (FFmpeg API, GPL-2.0), la API de MoneyPrinterTurbo o los scripts propios.

### Cited Findings
- Plantilla n8n #20025 (OpenAI + Orshot): requiere plan de pago de Orshot. #10455 usa Sora 2. Las variantes con JSON2Video leen temas de Google Sheets. — [n8n #20025](https://n8n.io/workflows/20025-create-faceless-youtube-shorts-with-openai-and-orshot-for-youtube/), [n8n #10455](https://n8n.io/workflows/10455), [DEV](https://dev.to/grewup/n8n-workflow-that-auto-creates-viral-youtube-shorts-while-you-sleep-2moe)
- La plantilla #17566 afirma ser una ruta autoalojada de "0 $/vídeo" y dice que el resto de plantillas similares requieren al menos una API de pago. No pude verificarlo porque n8n.io estaba bloqueado. — [n8n #17566](https://n8n.io/workflows/17566)
- Plantilla comunitaria con Zvid + OpenRouter + ElevenLabs: la plantilla es gratis pero consume créditos de Zvid. — [n8n community](https://community.n8n.io/t/generate-faceless-youtube-shorts-with-n8n-script-voice-and-captions/326966)
- En marketplaces (Etsy, Payhip) hay packs de pago que revenden plantillas, por ejemplo uno de 39 $ con Groq, Pollinations, Unreal Speech, AssemblyAI y Rendi en sus capas gratuitas. — [Payhip](https://payhip.com/b/IJ19K)
- **No-Code Architects Toolkit (stephengpope)**: ~2.4k★, **GPL-2.0**, "100% FREE". Endpoints: `/v1/ffmpeg/compose`, `/v1/video/caption`, concatenación, cortes y miniaturas, `/v1/media/transcribe`, imagen→vídeo con zoom, capturas con Playwright, yt-dlp y ejecución de Python. Se despliega con Docker en cualquier Linux, con `API_KEY`. Usa almacenamiento S3-compatible (MinIO autoalojado es viable) o GCP, y webhooks para trabajos largos. — [GitHub](https://github.com/stephengpope/no-code-architects-toolkit)
- short-video-maker se diseñó para n8n vía REST o MCP (`host.docker.internal:3123`), con workflows de ejemplo en el repo `ai_agents_az`. — [GitHub](https://github.com/gyoridavid/short-video-maker)

### Inferences
- n8n vale como **planificador y orquestador de I/O**: cron, colas en Sheets o data tables, notificaciones y subida. La generación pesada puede seguir en Python (o en NCA Toolkit/MoneyPrinterTurbo en Docker en el mismo VPS). Claude Code diseña y mantiene esos workflows mediante n8n-mcp.
- NCA Toolkit obliga a añadir MinIO (gratis) y es GPL-2.0. Usarlo como servicio no obliga a liberar el código propio, pero conviene tenerlo en cuenta.

### Gaps
- No se pudieron abrir las páginas de n8n.io para listar nodos exactos ni contar plantillas "gratis".

## 5. Ejemplos de Claude Code como "fábrica de contenido" y lecciones

### Takeaway
En 2025–2026 hay un patrón claro: Claude Code (o similar) en el repo, con `CLAUDE.md` y skills, ejecuta un pipeline por etapas con estado persistente. Las subidas se hacen como borrador privado y hay revisión humana. Se usa `/loop` para operar de forma continua. Los casos documentados insisten en mantener una puerta humana y en clonar formatos que ya funcionan.

### Cited Findings
- faceless-youtube-agents: Claude Code ejecuta en bucle scraping → ADN de estilo → guion → imágenes → voz → montaje → borrador privado. Usa `/loop`, estado reanudable y CLI por etapas (`--stage`, `--run-all`). — [GitHub](https://github.com/yashaiguy-dev/faceless-youtube-agents)
- Caso "The Zinny Studio": canal con 11 skills, 9 agentes y un kanban en Notion con puerta humana en cada columna. La publicación final es manual. — [Jeremy Knox (vía resumen de búsqueda; página no accesible)](https://www.jeremyknox.ai/deep-dives/automate-faceless-channel-claude-code/)
- Claude Code Club recomienda copiar un canal que ya funciona y usar timestamps de Whisper + FFmpeg para "una imagen por timestamp". — [Claude Code Club](https://www.claudecodeclub.ai/free-resources/faceless-youtube-channel-with-ai)
- Un curso de Udemy cubre la investigación de nicho, un chequeo de hechos inventados en los guiones y la programación de subidas con n8n. — [Udemy](https://www.udemy.com/course/faceless-youtube-with-claude-code/)
- Las subidas desde un proyecto OAuth de Google no verificado quedan forzadas a Privado. — [roeea2](https://github.com/roeea2/faceless-youtube-video-creation)

### Inferences
- Lecciones aplicables: (1) estado por vídeo en JSON para reanudar; (2) subir en privado o programado y revisar; (3) fact-check del guion como etapa explícita; (4) verificar el proyecto OAuth (o asumir que se publicará manualmente/programado desde Studio); (5) Claude Code Pro tiene límites de uso, así que conviene que Claude escriba guiones y metadatos y orqueste, mientras el render corre en scripts deterministas.

### Gaps
- No se encontraron métricas fiables de ingresos o vistas de estos casos. Las afirmaciones de ingresos de cursos o vendedores no están verificadas.

## 6. Bucle de feedback: analítica de YouTube y fuentes de tendencias gratuitas

### Takeaway
La YouTube Analytics/Reporting API (gratis con OAuth) se puede consultar vía MCP o script para cerrar el bucle. pytrends está archivado desde abril de 2025 y funciona solo parcialmente. Hay sustitutos open source (trendspyg, con MCP) y una API oficial de Google Trends en alfa con acceso por solicitud.

### Cited Findings
- pytrends: repositorio archivado el 17-abr-2025, última release 4.9.2 de abril de 2023. En una prueba de sep-2026, los métodos Explore funcionaban pero los de trending devolvían 404. — [DEV](https://dev.to/esteban_ortega/pytrends-is-dead-heres-how-to-get-google-trends-data-in-2026-1a18), [Scrapfly](https://scrapfly.io/blog/posts/google-trends-api-alternatives)
- Google anunció una API oficial de Trends en alfa (24-jul-2025), con acceso limitado por solicitud. — [Scrapfly](https://scrapfly.io/blog/posts/google-trends-api-alternatives)
- trendspyg: open source, con CLI, servidor MCP para Claude y archivo histórico local. pytrends-modern es otro fork. — [trendspyg](https://github.com/flack0x/trendspyg), [pytrends-modern](https://github.com/yiromo/pytrends-modern)
- Los MCP youtube-complete-mcp y maagpi-youtube-mcp exponen consultas de YouTube Analytics. — [PyPI](https://pypi.org/project/youtube-complete-mcp/), [mcpservers.org](https://mcpservers.org/servers/vamsi-kodimela/maagpi-youtube-mcp)
- faceless-youtube-agents usa las transcripciones de yt-dlp de los vídeos top de un canal de referencia como "fuente de temas y estilo" gratuita. — [GitHub](https://github.com/yashaiguy-dev/faceless-youtube-agents)

### Inferences
- Bucle a coste cero: cada semana Claude Code lee Analytics (vistas, retención y CTR por vídeo) con un script o MCP y cruza los datos con trendspyg, sugerencias de búsqueda de YouTube y yt-dlp de canales de referencia en español. Después reprioriza la cola de temas (Sheet o data table de n8n).

### Gaps
- No se verificaron el endpoint de autocompletado de YouTube (suggestqueries) ni la API de Reddit (cambios de 2023–2025 en el acceso gratuito). Falta confirmar sus condiciones actuales.
