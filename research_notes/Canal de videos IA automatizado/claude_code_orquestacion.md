# Claude Code (plan Pro) como orquestador desatendido de un pipeline de video IA en VPS (+ n8n) — estado a diciembre 2026

## 1. Cómo ejecutar Claude Code de forma no interactiva (flags, ejemplos, extensiones)

### Takeaway
`claude -p` (print mode) es la vía oficial para scripts/cron/n8n: devuelve texto o JSON, admite `--json-schema` para salida estructurada, `--allowedTools`/`--permission-mode` para permisos y `--permission-prompts none` para trabajos desatendidos. Skills (`/nombre-skill` como prompt), subagentes, hooks y MCP se cargan igual que en modo interactivo, salvo con `--bare` (que además NO usa la suscripción).

### Cited Findings
- `claude -p "<prompt>" --allowedTools "Read,Edit,Bash"` ejecuta en modo no interactivo; exit code 0 en éxito y ≠0 en fallo; algunos fallos (p.ej. falta de autenticación) se imprimen como resultado en stdout — [Claude Code docs: Run programmatically](https://code.claude.com/docs/en/headless)
- `--output-format text|json|stream-json`; con `json` el resultado va en `.result`, incluye `session_id`, uso y `total_cost_usd` (estimación cliente). `--json-schema '<schema>'` + `--output-format json` devuelve `structured_output` (comprobar que exista: si Claude rechaza, falta el campo) — [headless](https://code.claude.com/docs/en/headless)
- Streaming: `--output-format stream-json --verbose --include-partial-messages`; eventos `system/init` (modelo, tools, MCP servers, `mcp_server_errors`, `plugin_errors`), `system/api_retry` con categorías `rate_limit`, `authentication_failed`, etc., y campo `usage_limit.resets_at` cuando espera reset de límite (con `CLAUDE_CODE_RETRY_WATCHDOG`, v2.1.348+) — [headless](https://code.claude.com/docs/en/headless)
- Permisos: `--allowedTools` usa sintaxis de reglas (`Bash(git commit *)`); desde v2.1.302 `claude -p` arranca en modo Manual si nada fija modo, y lo que requiera aprobación se deniega. `--permission-mode auto|dontAsk|acceptEdits`. Para jobs programados: `--permission-prompts none` (v2.1.259+), o persistente con `permissions.denyInsteadOfPrompting: true` en settings — [headless](https://code.claude.com/docs/en/headless)
- Ejemplo oficial desatendido: `claude -p "..." --permission-mode auto --permission-prompts none` — [headless](https://code.claude.com/docs/en/headless)
- Continuar sesiones: `--continue` o `--resume <session_id>` (capturable con `jq -r '.session_id'`) — [headless](https://code.claude.com/docs/en/headless)
- Skills y comandos personalizados funcionan en `-p`: el prompt empieza por `/skill-name`; los comandos solo-TUI como `/login` no; skills de servidores MCP no soportadas en `-p` — [headless](https://code.claude.com/docs/en/headless)
- `--bare`: arranque rápido saltando hooks, skills, subagentes, MCP, CLAUDE.md; contexto vía `--append-system-prompt(-file)`, `--settings`, `--mcp-config`, `--agents`, `--plugin-dir`. IMPORTANTE: bare mode **no usa el login de claude.ai ni `CLAUDE_CODE_OAUTH_TOKEN`**, requiere `ANTHROPIC_API_KEY`/`apiKeyHelper` → no sirve para quien solo tiene Pro. Anthropic indica que bare "será el default de `-p` en una versión futura" — [headless](https://code.claude.com/docs/en/headless); [authentication](https://code.claude.com/docs/en/authentication)
- Advertencia de seguridad: sin `--bare`, `claude -p` ejecuta hooks de `.claude/settings.json` y conecta MCP de `.mcp.json` del proyecto sin diálogo de confianza — [headless](https://code.claude.com/docs/en/headless)
- Timeouts: un comando Bash largo puede pasar a segundo plano; subir `BASH_DEFAULT_TIMEOUT_MS` (p.ej. 300000) para renders ffmpeg largos; `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` controla espera de 10 min a trabajos en background. SIGTERM → exit 143; stdin por pipe limitado a 10 MB — [headless](https://code.claude.com/docs/en/headless)
- Otros límites útiles: `--max-turns`, `--model` (p.ej. `claude-sonnet-5`), `--mcp-config`, `--append-system-prompt` — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)
- Agent SDK (Python/TS) ofrece lo mismo como librería; para otros lenguajes se recomienda lanzar la CLI como subproceso con `-p --output-format json` — [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)

### Inferences
- Para un pipeline Pro-only: NO usar `--bare` (rompe la auth por suscripción); en su lugar usar un directorio de proyecto dedicado con CLAUDE.md corto, `.claude/skills/` y `.claude/settings.json` con `permissions.allow` estrictas (p.ej. `Bash(python3 scripts/*)`, `Bash(ffmpeg *)`, `Write(./out/**)`), `denyInsteadOfPrompting: true`, y llamar `claude -p "/generar-guion tema=..." --output-format json --json-schema ... --max-turns N`.
- `--json-schema` es clave para que n8n/scripts consuman guiones/metadata (título, descripción, tags, escenas) sin parsear texto libre.

### Gaps
- No verifiqué la página de referencia completa de flags CLI ni las páginas de hooks/skills/subagentes individualmente; los detalles de frontmatter de SKILL.md no se revisaron en esta sesión.

## 2. Autenticación headless en VPS con suscripción Pro (setup-token, CLAUDE_CODE_OAUTH_TOKEN)

### Takeaway
Sí funciona: `claude setup-token` genera un token OAuth de **1 año** ligado a la suscripción (Pro incluido) que se exporta como `CLAUDE_CODE_OAUTH_TOKEN`; es el método documentado "para CI y scripts sin navegador", válido en cron/systemd. Alternativa: `claude auth login` (credenciales en `~/.claude/.credentials.json`), pero ese login caduca y hay que renovarlo.

### Cited Findings
- "For CI pipelines, scripts, or other environments where interactive browser login isn't available, generate a one-year OAuth token with `claude setup-token`"; no se guarda en disco, se copia y se exporta como `CLAUDE_CODE_OAUTH_TOKEN`. Requiere plan Pro, Max, Ultra, Team o Enterprise — [Authentication](https://code.claude.com/docs/en/authentication)
- Limitaciones del token: no puede establecer sesiones Remote Control ni usar conectores de claude.ai; los MCP locales sí funcionan; `--bare` no lo lee — [Authentication](https://code.claude.com/docs/en/authentication)
- Precedencia de credenciales: Bedrock/Vertex/Foundry > `ANTHROPIC_AUTH_TOKEN` > `ANTHROPIC_API_KEY` > `apiKeyHelper` > `CLAUDE_CODE_OAUTH_TOKEN` > perfiles Anthropic > login `/login`. En `-p` una `ANTHROPIC_API_KEY` presente se usa siempre (¡facturaría API!) → asegurarse de que no esté definida — [Authentication](https://code.claude.com/docs/en/authentication)
- En Linux las credenciales de `/login` se guardan en `~/.claude/.credentials.json` (0600). `claude auth status --text` muestra "Sign-in ends: between ... and ..." (v2.1.318+); usar Claude Code no extiende el login; `claude -p` avisa por stderr ("Warning: this sign-in") cuando faltan <10 días — [Authentication](https://code.claude.com/docs/en/authentication)
- Expirado el login sin otra credencial: errores "Login reached its time limit"/"Login expired" — [Authentication](https://code.claude.com/docs/en/authentication)
- Guías comunitarias de n8n señalan problemas típicos al lanzar por SSH/cron: `claude: command not found` por PATH, y variables de entorno no cargadas en shells no interactivos — [búsqueda: wikidocs / NetworkChuck guide](https://github.com/theNetworkChuck/n8n-claude-code-guide)

### Inferences
- En systemd usar `EnvironmentFile=/etc/claude-pipeline.env` (0600) con `CLAUDE_CODE_OAUTH_TOKEN=...` y ruta absoluta al binario; en cron, `source` del env file. Programar recordatorio para regenerar el token antes de 1 año, y un chequeo diario (p.ej. `claude -p "ping" --output-format json` y alertar si `is_error`).

### Gaps
- No encontré documentación sobre revocación/rotación del token setup-token más allá de la duración de un año.

## 3. Límites de uso del plan Pro en 2026 y nº realista de ejecuciones automáticas

### Takeaway
Pro tiene límite de sesión de 5 horas + límite semanal, compartido entre claude.ai y Claude Code; Anthropic no publica cifras exactas de tokens/prompts. El modelo por defecto en Pro es Opus 5.5 (desde v2.1.280); Sonnet y Haiku están disponibles vía `--model`. Para un canal de 1-3 vídeos/día con Claude solo escribiendo guiones/metadata, el presupuesto Pro es razonable si se usan Sonnet/Haiku y se limitan turnos.

### Cited Findings
- "Pro and Max plans have a five-hour session limit and a weekly limit"; uso de Claude Code comparte límites con Claude; se pueden activar "usage credits" (de pago) para seguir tras el límite; al tocar el límite de 5 h a mitad de respuesta, en Pro puede terminar el paso actual una vez por periodo semanal. El artículo no da cifras — [Support: Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan)
- "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK" — [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)
- Modelo por defecto `default` = Opus 5.5 en Pro, Max, Ultra, Team, Enterprise y API; antes de v2.1.280 era Sonnet 5 en Pro. Alias `opus`, `sonnet`, `haiku`; modelos Fable requieren selección explícita y pueden facturar a usage credits; variantes 1M de Opus 4.6/Sonnet 4.6 requieren usage credits en Pro — [Model configuration](https://code.claude.com/docs/en/model-config)
- Límites semanales introducidos en agosto 2025 (fuentes secundarias citan 28-ago-2025); estimación de 2025 (TechCrunch): 40–80 h/semana de Sonnet 4 en Pro — DATO ANTIGUO — [TechCrunch 2025](https://techcrunch.com/2025/07/28/anthropic-unveils-new-rate-limits-to-curb-claude-code-power-users/)
- Cambios 2026 según fuentes secundarias (no verificados contra Anthropic): duplicación de límites de 5 h en mayo 2026; aumento semanal temporal mayo–septiembre 2026 y, según una fuente, límites semanales +25% permanentes desde 14-sep-2026; otra fuente decía que expiraba el 13-jul-2026 → CONFLICTO — [Verdent](https://www.verdent.ai/fr/guides/claude-code-limits-doubled-may-2026); [dupple](https://dupple.com/learn/claude-usage-limits); [PeakClaude timeline](https://pforret.github.io/PeakClaude/timeline)
- El JSON de salida trae `total_cost_usd` (estimación) útil para medir consumo relativo por ejecución aunque se pague por suscripción — [headless](https://code.claude.com/docs/en/headless)

### Inferences
- Un job típico "generar guion + título + descripción + tags + prompts de imagen" con `--model sonnet` (o `haiku` para tareas triviales), `--max-turns 3-5` y sin exploración de archivos consume poco; decenas de ejecuciones al día parecen viables en Pro, pero hay que espaciarlas y repartirlas a lo largo del día (ventanas de 5 h) y evitar Opus por defecto para tareas simples. Es una inferencia: no hay cifras oficiales.
- Ojo con el uso interactivo propio del usuario: comparte el mismo cupo; conviene programar jobs de madrugada.

### Gaps
- Sin cifra oficial de tokens/mensajes por ventana para Pro a dic-2026; no se pudo confirmar el estado definitivo de los aumentos de 2026.

## 4. Términos y política: ¿se puede automatizar con suscripción Pro? ¿Agent SDK con OAuth?

### Takeaway
Usar el binario oficial de Claude Code (`claude -p`, cron, n8n llamando a la CLI) con tu propia suscripción para tu propio proyecto entra en el uso "ordinario e individual" permitido. Lo prohibido (endurecido en enero–abril 2026) es usar credenciales OAuth de suscripción en productos/herramientas de terceros o para dar servicio a otros usuarios; para productos construidos con el Agent SDK Anthropic pide API key. Zona gris: automatización intensiva 24/7 podría chocar con "ordinary, individual usage".

### Cited Findings
- Texto actual: "OAuth authentication is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications." — [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)
- "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication... Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users... developers may not collect, store, or intermediate Claude.ai credentials or session tokens"; no impide "an end user from signing in to the unmodified Claude Code binary with their own Claude subscription". Anthropic puede hacer cumplir "without prior notice" — [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)
- Free/Pro/Max se rigen por los Consumer Terms; Team/Enterprise/API por los Commercial Terms — [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)
- Agent SDK: "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication..."; su uso se rige por los Commercial Terms — [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)
- Febrero 2026: Anthropic formalizó la prohibición de usar OAuth de suscripción en herramientas de terceros; la redacción de entonces decía que usar tokens OAuth de Free/Pro/Max "in any other product, tool, or service, including the Agent SDK, is not permitted". Una fuente reciente indica que la mención explícita "including the Agent SDK" ya no aparece (coherente con el texto oficial actual, que ya no la incluye) — [GIGAZINE](https://gigazine.net/gsc_news/en/20260220-anthropic-third-party-block/); [aihackers](https://aihackers.net/posts/anthropic-claude-code-oauth-policy-feb-2026/); [WinBuzzer](https://winbuzzer.com/2026/02/19/anthropic-bans-claude-subscription-oauth-in-third-party-apps-xcxwbn/) (contenido vía resumen de búsqueda; no pude abrir estas páginas)
- Según cobertura secundaria, Thariq Shihipar (equipo Claude Code) dijo que Anthropic fomenta el desarrollo local y la experimentación con Agent SDK y `claude -p`, pero que los negocios que construyen sobre ello deben usar API key; el CLI oficial nunca se vio afectado por el bloqueo. Fechas de enforcement: 9-ene-2026 (bloqueo de terceros como OpenCode) y corte completo ~4-abr-2026 según otra fuente — [news.creeta](https://news.creeta.com/en/claude-code-oauth-block-2026-third-party-tools/); [openclaw.report](https://openclaw.report/ecosystem/anthropic-bans-oauth-tokens-third-party-tools); [yage.ai](https://yage.ai/share/claude-code-subscription-not-a-developer-credential-en-20260321.html)
- Además, todo el uso está sujeto a la Usage Policy (AUP) — [Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance)

### Inferences
- Arquitectura segura en términos: n8n/cron invoca el binario `claude` oficial, sin modificar, autenticado con TU token setup-token, para TU canal. Evitar: wrappers de terceros que extraen el token OAuth (p.ej. proxies "claude-to-OpenAI-API", OpenClaw/OpenCode con login Pro), nodos comunitarios de n8n que reimplementan la llamada con tu token fuera del binario, o usar el Agent SDK Python con OAuth de suscripción en un "producto".
- El nodo comunitario `n8n-nodes-claude-code` usa el SDK; su encaje con la política con OAuth Pro es dudoso → preferir Execute Command/SSH que lanza la CLI.
- Riesgo residual: "ordinary, individual usage" no está definido; un uso automatizado moderado es lo prudente.

### Gaps
- No encontré una declaración oficial que diga explícitamente "cron + claude -p con Pro está permitido"; la conclusión se basa en el texto de legal-and-compliance y declaraciones secundarias. No pude acceder a los Consumer Terms completos en esta sesión.

## 5. Opciones de programación integradas en 2026: cloud scheduled tasks (ex-routines), GitHub Actions, /loop, cron

### Takeaway
Para coste cero y acceso a ffmpeg/archivos del VPS, lo óptimo es **cron/systemd timer o n8n Schedule en el propio VPS llamando `claude -p`**. Las cloud scheduled tasks (disponibles en Pro, mínimo 1 h, consumen la suscripción) no ven el VPS (clon fresco de repo, red limitada) y `/loop` necesita sesión abierta y expira a 30 días. GitHub Actions con `claude_code_oauth_token` funciona con Pro pero gasta minutos de Actions y no ve el VPS.

### Cited Findings
- Comparativa oficial: Cloud (sin máquina encendida, sin acceso a archivos locales, intervalo mínimo 1 h, auto mode); Desktop (tu máquina, requiere app de escritorio); `/loop` (requiere sesión abierta, mínimo 1 min) — [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)
- `/loop` y CronCreate son de ámbito de sesión: solo disparan mientras Claude Code está abierto e inactivo; tareas recurrentes expiran a los 30 días (7 días antes de v2.1.330); jitter de hasta 30 min en tareas horarias/diarias; máximo 50 tareas por sesión — [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)
- Cloud scheduled tasks (antes "routines"): research preview; disponibles en Pro, Max, Ultra, Team, Enterprise; se crean en claude.ai/code/routines o con `/schedule`; cron personalizado pero rechaza más de 1 vez/hora; consumen la suscripción igual que sesiones interactivas; límite 100 ejecuciones programadas/hora por cuenta y 30/h para "Run now"/API fire; sin usage credits, al alcanzar el límite se rechazan ejecuciones; disparo por API con header beta `experimental-cc-routine-2026-04-01` — [Routines / cloud scheduled tasks](https://code.claude.com/docs/en/routines)
- Entorno cloud por defecto: red "Limited" con allowlist (registros de paquetes, APIs cloud, etc.); otros dominios requieren editar el entorno — [Routines](https://code.claude.com/docs/en/routines)
- `/schedule` no está disponible si la sesión se autentica con perfiles/fuentes alternativas; requiere login claude.ai — [Authentication](https://code.claude.com/docs/en/authentication)
- GitHub Actions: `anthropics/claude-code-action@v1` acepta `claude_code_oauth_token: ${{ secrets.CLAUDE_CODE_OAUTH_TOKEN }}` (Pro, Max, Ultra, Team, Enterprise) generado con `claude setup-token`; trigger `schedule` con cron; "If you authenticate with an OAuth token, runs use your Claude subscription instead of API billing"; consume minutos de GitHub Actions; GitHub desactiva schedules en repos públicos tras 60 días sin actividad — [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)

### Inferences
- Cloud scheduled tasks podrían servir para la parte "creativa" (generar guiones y commitearlos a un repo que el VPS lee), pero añade complejidad; para un único VPS, cron/n8n local es más simple y sin coste.
- GitHub Actions: los repos privados tienen una cuota gratuita de minutos (no verificado aquí); renderizar vídeo en Actions no es buena idea.

### Gaps
- No verifiqué la página de Desktop scheduled tasks (no aplica a un VPS Linux sin app de escritorio).

## 6. Integración n8n ↔ Claude Code

### Takeaway
Patrón más usado: n8n (Schedule/Webhook) → nodo **Execute Command** (si n8n y claude están en el mismo host/contenedor) o nodo **SSH** (si n8n corre en Docker y claude en el host) → `cd /proyecto && claude -p "..." --output-format json` → parsear JSON en n8n. En n8n 2.x Execute Command está deshabilitado por defecto. `n8n-mcp` sirve para que Claude Code construya/valide workflows de n8n, no para la ejecución diaria.

### Cited Findings
- Guía de NetworkChuck: n8n usa el nodo SSH para ejecutar comandos de Claude Code en el servidor, haciendo `cd` a la carpeta del proyecto; continuidad de sesión generando UUID en un nodo Code, pasando `--session-id` y reanudando con `-r` — [theNetworkChuck/n8n-claude-code-guide](https://github.com/theNetworkChuck/n8n-claude-code-guide)
- Tecmint describe usar Execute Command para `claude --bare -p` (nota: `--bare` exige API key, no sirve con Pro) — [Tecmint Pro](https://pro.tecmint.com/claude-code-n8n-linux-automation/)
- Sin `-p`, Claude Code intenta sesión interactiva y el workflow se cuelga — [resumen de búsqueda; MindStudio/activepieces](https://www.mindstudio.ai/blog/claude-code-headless-mode-autonomous-agents)
- Nodo comunitario `n8n-nodes-claude-code` (integra Claude Code SDK) y `johnlindquist/n8n-nodes-claudecode` — [npm](https://npmjs.com/package/n8n-nodes-claude-code); [GitHub](https://github.com/johnlindquist/n8n-nodes-claudecode); hilo comunitario [n8n community](https://community.n8n.io/t/claude-code-integration-for-n8n/244183)
- n8n 2.0 deshabilita por defecto Execute Command y Local File Trigger por seguridad; se reactiva con `NODES_EXCLUDE="[]"` (array JSON vacío) en `environment:` del servicio y recreando el contenedor (re-habilita todos los excluidos; alternativamente listar solo los que se quieren excluir); en queue mode aplicar también a workers; hay reportes de que `N8N_NODES_INCLUDE` no funcionó — [n8n community](https://community.n8n.io/t/unable-to-re-enable-execute-command-node-in-n8n-2-0-using-documented-environment-variables/238232); [GitHub issue #23439](https://github.com/n8n-io/n8n/issues/23439)
- Execute Command corre dentro del contenedor de n8n con sus permisos (en Hostinger el n8n típico va en Docker → el binario `claude`, ffmpeg y python deben estar en esa imagen, o usar SSH al host) — [n8n community](https://community.n8n.io/t/can-t-enable-execute-command-node/268110)
- Riesgo de inyección de comandos al meter input externo en el comando: validar en nodo Code — [wikidocs (KO)](https://wikidocs.net/333592)
- `czlonkowski/n8n-mcp` (MIT): MCP para que Claude Code construya/valide workflows n8n (≈1.084 nodos, ≈2.709 plantillas según listados); con API key de n8n habilita gestión de workflows; `npx n8n-mcp` en `.mcp.json`; skills complementarias `czlonkowski/n8n-skills`; recomienda no editar producción directamente — [mcpservers.org](https://mcpservers.org/servers/czlonkowski/n8n-mcp); [unpkg README](https://unpkg.com/n8n-mcp@2.65.2/README.md)
- Las tareas MCP en background no se esperan en `claude -p` — [headless](https://code.claude.com/docs/en/headless)

### Inferences
- Recomendado en Hostinger (n8n en Docker): nodo SSH desde n8n al host (`ssh user@172.17.0.1` o similar) → script wrapper `/opt/pipeline/run_claude.sh` que exporta el token, hace `cd`, llama `claude -p` con flags fijos y escribe log. Así no hay que meter `claude`/ffmpeg en la imagen de n8n ni reactivar Execute Command.
- n8n queda como "scheduler + integraciones" (Schedule Trigger, Google Sheets/Drive gratis, Telegram para alertas, HTTP a YouTube Data API para subir) y Claude como "cerebro" para texto; ffmpeg/python como "músculo".
- `claude mcp serve` (Claude Code como servidor MCP) existe pero no se verificó en esta sesión; para este caso SSH/Execute Command es más simple.

### Gaps
- No verifiqué en la doc oficial `claude mcp serve` ni el nodo MCP Client de n8n.

## 7. Buenas prácticas para ahorrar cuota y robustez

### Takeaway
Mantener todo lo determinista (descarga de assets, TTS, subtítulos, render ffmpeg, subida) en scripts Python/bash invocados por n8n/cron; usar Claude solo para decisiones/texto con salida JSON validada; CLAUDE.md corto; permisos mínimos; logs JSON por ejecución; reintentos y alertas.

### Cited Findings
- Recomendaciones oficiales de coste: CLAUDE.md conciso (se lee en cada ejecución), `--max-turns` para limitar iteraciones, timeouts y control de concurrencia — [GitHub Actions docs: Manage costs](https://code.claude.com/docs/en/github-actions)
- `--json-schema` para salidas estructuradas, `--output-format json` con `session_id`, `total_cost_usd`, `permission_denials` — [headless](https://code.claude.com/docs/en/headless)
- Eventos `system/api_retry` con `error: rate_limit` y `usage_limit.resets_at` permiten detectar el límite de Pro y reprogramar — [headless](https://code.claude.com/docs/en/headless)
- `permissions.denyInsteadOfPrompting` y `--permission-prompts none` evitan cuelgues esperando aprobación — [headless](https://code.claude.com/docs/en/headless)
- Preferir Sonnet/Haiku para tareas acotadas (`sonnet` "suits lighter, well-scoped tasks"; `haiku` "for simple tasks") — [Model configuration](https://code.claude.com/docs/en/model-config)

### Inferences
- Esqueleto propuesto (coste extra 0):
  1. n8n Schedule (p.ej. 2×/día) → SSH → `run_claude.sh ideas` → `claude -p "/ideas-y-guion nicho=X" --model sonnet --max-turns 4 --output-format json --json-schema schema.json --permission-prompts none` → guarda `jobs/<id>/script.json`.
  2. n8n → SSH → `python make_video.py jobs/<id>` (TTS local p.ej. Piper/Kokoro, imágenes/stock, subtítulos whisper.cpp, ffmpeg) — sin Claude.
  3. n8n → YouTube Data API upload (OAuth Google gratuito) → Telegram/email de aviso.
  4. Si falla: n8n Error Trigger → reintento con backoff; si `rate_limit`, reprogramar tras `resets_at`.
- Skills (`.claude/skills/<nombre>/SKILL.md`) para encapsular "cómo escribir un guion de 60 s para Shorts", "cómo generar metadata SEO", con plantillas; subagentes solo si hace falta revisión (doble pasada) porque multiplican consumo.
- Logs: guardar la salida JSON completa de cada `claude -p` en `logs/YYYY-MM-DD/<job>.json` y rotarlos; alerta si `is_error` o falta `structured_output`.
- Seguridad: usuario Linux dedicado sin sudo para el pipeline; `.credentials.json`/env file 0600; no exponer el token en n8n en texto plano (usar credenciales de n8n o env file en el host).

### Gaps
- No se midió consumo real por ejecución en Pro; recomendable medir las primeras semanas con `/usage` en claude.ai/settings/usage.
