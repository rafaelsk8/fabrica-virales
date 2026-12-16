# Publicación automática de videos (YouTube, TikTok, Instagram Reels, Facebook Reels) a coste cero desde un VPS

Notas de investigación, fecha de corte: 16-dic-2026. Usuario en México, VPS Hostinger + n8n self-hosted + Claude Code Pro.
Limitación de método: en esta sesión no se pudieron abrir directamente developers.google.com, developers.facebook.com ni shipcontent.com (bloqueados por la red del sandbox). Los datos vienen de fragmentos de búsqueda de esas páginas oficiales y de fuentes secundarias. Conviene volver a comprobar las cifras críticas en la documentación en vivo antes de implementar.

## 1. YouTube Data API v3: cuota, auditoría, modo privado forzado, OAuth, IA sintética, publishAt, miniaturas

### Takeaway
La subida por API es gratuita y viable para un canal propio. La cuota por defecto basta de sobra para 1 a 5 videos al día. Cambio importante: según el revision history oficial, el 2-nov-2026 YouTube eliminó la regla de 2020 que dejaba en "privado" los videos subidos desde proyectos no auditados. La auditoría solo hace falta ya para pedir más cuota. Hay dos condiciones prácticas para que funcione sin tocarlo cada semana: publicar la pantalla de consentimiento OAuth en "In production" (en "Testing" el refresh token caduca a los 7 días) y verificar el canal por teléfono para poder subir miniaturas.

### Cited Findings
- **Cuota diaria por defecto:** 10,000 unidades por proyecto. Para pedir más hay que pasar la API Compliance Audit: "all developers using YouTube's API Services must complete an API Compliance Audit to get more than the default 10,000-unit allocation". — [YouTube Data API Revision History](https://developers.google.com/youtube/data/revision_history); [Quota and Compliance Audits](https://developers.google.com/youtube/data/guides/quota_and_compliance_audits)
- **Coste de videos.insert (las fuentes no coinciden):**
  - La referencia oficial en inglés dice que la llamada cuesta 100 unidades. — [Videos: insert](https://developers.google.com/youtube/v3/docs/videos/insert?authuser=1); [determine quota cost](https://developers.google.com/youtube/v3/determine_quota_cost)
  - Versiones localizadas de la tabla de cuota todavía muestran 1600 unidades, la cifra histórica. Con 1600 unidades salían unos 6 uploads al día con 10k, que es el "6" del titular de Renderly. — [determine quota cost (es)](https://developers.google.com/youtube/v3/determine_quota_cost?hl=es); [Renderly: "100 Videos a Day, Not 6"](https://renderly.video/blog/youtube-api-upload-limit-videos-per-day)
  - Otras fuentes secundarias describen un límite aparte de 100 llamadas a videos.insert por día, en un bucket propio de 1 unidad por llamada. — [Zernio](https://zernio.com/blog/youtube-api-limits-how-to-calculate-api-usage-cost-and-fix-exceeded-api-quota.md); [codewords.ai](https://www.codewords.ai/blog/automatic-youtube-uploader.md)
  - Conclusión práctica: en cualquiera de los modelos vigentes caben unos 100 uploads al día, muy por encima de lo que necesita un canal.
- **Fin del bloqueo a privado (nov-2026):** El revision history oficial, en una entrada del 2-nov-2026, dice que los videos subidos con videos.insert desde proyectos no verificados ya no se restringen al modo privado. Esto revierte la política del 28-jul-2020. Si no se envía `status.privacyStatus`, el video queda público por defecto, aunque algunos uploads pueden quedar privados por la configuración del creador. — [Revision History](https://developers.google.com/youtube/data/revision_history); [shipcontent: "YouTube stopped forcing unverified API uploads to private"](https://www.shipcontent.com/blog/youtube-api-uploads-no-longer-forced-private)
  - Contradicción: Renderly afirma que el revision history no tiene una entrada fechada que anuncie el cambio. — [Renderly](https://renderly.video/blog/youtube-api-upload-limit-videos-per-day)
  - Muchas guías anteriores siguen describiendo el bloqueo como permanente y sin apelación; están desactualizadas. — [codewords.ai](https://www.codewords.ai/blog/automatic-youtube-uploader.md); [GitHub porjo/youtubeuploader #86](https://github.com/porjo/youtubeuploader/issues/86)
- **Regla de 2020, como contexto:** aplicaba a proyectos creados después del 28-jul-2020 y no auditados. Los videos quedaban "locked private" y no se podía apelar; había que resubirlos. — [codewords.ai](https://www.codewords.ai/blog/automatic-youtube-uploader.md); [Formulario de auditoría yt_api_form](https://support.google.com/youtube/contact/yt_api_form?hl=en)
- **Auditoría:** se solicita en el formulario de YouTube API Services (yt_api_form) y es el mismo proceso para pedir más cuota. — [Quota and Compliance Audits](https://developers.google.com/youtube/data/guides/quota_and_compliance_audits); [yt_api_form](https://support.google.com/youtube/contact/yt_api_form?hl=en)
- **OAuth en modo "Testing":** la ayuda oficial de Google dice que las autorizaciones de un test user caducan a los 7 días del consentimiento, incluido el refresh token offline. Ese modo admite hasta 100 test users. — [Google Cloud Help: OAuth consent screen](https://support.google.com/cloud/answer/10311615?hl=hr)
  - Remedio: pasar el estado de publicación a "In production" y generar un refresh token nuevo. Hay casos en que siguió caducando por reutilizar el client ID o el token antiguos. — [Google Groups adwords-api: Refresh token expires within 7 days](https://groups.google.com/g/adwords-api/c/WDgwEZT6Cd0); [Refresh Token expire in 7 days](https://groups.google.com/g/adwords-api/c/Z_kihrf6VCE)
- **Divulgación de contenido sintético o IA:** `status.containsSyntheticMedia` es un booleano del objeto status, junto a `selfDeclaredMadeForKids`. Se puede fijar en videos.insert incluyendo `part=snippet,status`. — [Videos resource](https://developers.google.com/youtube/data/docs/videos); [Videos: insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert)
- **Programación:** `status.publishAt` es una propiedad del recurso video. En la práctica se sube con `privacyStatus=private` y `publishAt` en ISO 8601. No pude leer el texto oficial exacto de esa propiedad por el bloqueo de red. — [Videos resource](https://developers.google.com/youtube/data/docs/videos)
- **Miniaturas (thumbnails.set):** el error 403 forbidden significa que el usuario no tiene permiso para subir miniaturas personalizadas. — [thumbnails.set](https://developers.google.com/youtube/data/reference/rest/v3/thumbnails/set)
  - Según Ayrshare (no es Google), la causa dominante es un canal sin verificar por teléfono. Puede tardar hasta 24 h en activarse tras verificar. — [Ayrshare help: YouTube thumbnail unverified channel](https://www.ayrshare.com/docs/help-center/technical-support/youtube-thumbnail-unverified-channel.md)
- **Shorts:** no hay endpoint aparte. Se usa el mismo videos.insert con un video vertical corto; la comunidad de n8n no tiene una respuesta oficial distinta. — [n8n community: Publishing YouTube Shorts via HTTP Request](https://community.n8n.io/t/help-publishing-youtube-shorts-via-http-request-node-youtube-data-api-v3/145024)

### Inferences
- **Ruta recomendada en YouTube (coste 0):**
  1. Crear un proyecto en Google Cloud y habilitar YouTube Data API v3.
  2. Crear un OAuth client (tipo "Desktop" o "Web") con el scope `youtube.upload`, más `youtube` si se van a fijar miniaturas o playlists.
  3. Poner la pantalla de consentimiento en "In production". Una app no verificada mostrará el aviso "unverified app", pero para uso propio se puede aceptar.
  4. Obtener el refresh token una sola vez y guardarlo en el VPS.
  5. Subir con un script Python (google-api-python-client, resumable upload) o con un nodo de n8n.
  6. Enviar siempre `privacyStatus` y `containsSyntheticMedia=true` cuando el contenido sea realista o generado con IA.
  7. Verificar el canal por teléfono para habilitar miniaturas.
- Aunque el bloqueo a privado ya no aplique, es prudente subir como `private` con `publishAt`. Así se programa y además queda una ventana para revisión humana o automática.
- Si el cambio de nov-2026 no se confirmara, el plan B sería solicitar la auditoría, que es gratuita pero lenta.

### Gaps
- No pude leer en vivo el texto oficial de la entrada del 2-nov-2026 ni la tabla actual de coste de videos.insert (100 unidades frente a un bucket propio de 100 llamadas al día). Hay que verificarlo en la página Quotas de la Google Cloud Console del proyecto.
- No encontré documentación oficial de Google que declare explícitamente la verificación telefónica como requisito de thumbnails.set; solo la fuente de Ayrshare.
- No encontré cifras oficiales sobre la duración de la auditoría en 2026.

## 2. Capacidades del nodo YouTube de n8n y workflows de la comunidad

### Takeaway
El nodo nativo YouTube de n8n tiene una operación de subida (Video → Upload) con OAuth2 de Google, pero es frágil con binarios grandes y con el modo `filesystem` en n8n 2.x. La alternativa robusta es un nodo HTTP Request contra el endpoint resumable, o que n8n llame a un script Python o CLI en el VPS.

### Cited Findings
- **Necesita un binario previo:** el nodo no lee rutas del disco, así que antes hace falta "Read Binary File" (o "Read/Write Files from Disk"). Además, el nombre de la propiedad binaria debe coincidir, por ejemplo `data`. — [n8n community: No binary data exists on item](https://community.n8n.io/t/youtube-no-binary-data-exists-on-item/15685)
- **Modo filesystem en n8n 2.0:** hay un problema conocido en que el nodo ve el archivo como `application/binary` y falla. Los workarounds son volver al modo binario por defecto o usar HTTP Request directo a la API. — [n8n community: Youtube node doesn't work with BINARY_DATA_MODE filesystem in 2.0](https://community.n8n.io/t/youtube-node-doesnt-work-with-binary-data-mode-filesystem-in-2-0/235058)
- **Errores 400 recurrentes en self-hosted:** se repiten incluso con el scope `youtube.upload` concedido, y un usuario reporta que todas las plantillas gratuitas fallan igual. — [n8n community: YouTube Upload Fails with 400 (Self-Hosted on Hetzner)](https://community.n8n.io/t/youtube-upload-fails-with-400-error-self-hosted-on-hetzner/111635); [n8n community: 400 Error despite correct permissions](https://community.n8n.io/t/outube-node-upload-fails-with-400-error-despite-correct-api-permissions-binary-data-mode/95855)

### Inferences
- **Patrón recomendado:** Claude Code genera el video y el JSON de metadatos en una carpeta. n8n (cron o webhook) ejecuta un comando como `python upload_youtube.py meta.json` mediante el nodo "Execute Command", o hace la subida resumable con HTTP Request.
- Una alternativa es usar Postiz (sección 5) como capa única con un nodo n8n propio.
- Así se evitan los bugs del nodo YouTube con binarios grandes.

### Gaps
- No verifiqué en la documentación oficial de n8n si el nodo YouTube expone hoy `containsSyntheticMedia` o `publishAt`. Probablemente no los expone todos, lo que es otro motivo para usar HTTP Request o un script.

## 3. TikTok Content Posting API

### Takeaway
Publicar en público en TikTok por API exige pasar una auditoría de TikTok. Sin ella, todo lo que se publique por Direct Post queda en `SELF_ONLY` (privado), la cuenta debe ser privada y como máximo 5 usuarios pueden publicar en 24 h. Para un creador individual hay dos rutas realistas: (a) solicitar la auditoría con una app y un flujo UX conformes, o (b) usar "Upload to Inbox" (borrador): la API sube el video y el creador lo termina de publicar con un toque en la app de TikTok. Es semi-automático.

### Cited Findings
- **Direct Post desde clientes no auditados:** "All content posted by unaudited clients will be restricted to private viewing mode." Publicar en una cuenta pública devuelve 403 `unaudited_client_can_only_post_to_private_accounts`. — [TikTok Content Posting API – Direct Post reference](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post); [Content Sharing Guidelines](https://developers.tiktok.com/docs/en/content-sharing-guidelines)
- **Límites antes de la auditoría:** hasta 5 usuarios pueden publicar en una ventana de 24 h, y sus cuentas deben ser privadas en el momento de publicar. — [Direct Post reference](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post)
- **Cupo de creadores activos:** clientes auditados y no auditados tienen un tope de "active creators" en 24 h, basado en las estimaciones de uso del formulario de auditoría. — [Direct Post reference](https://developers.tiktok.com/docs/en/content-posting-api-reference-direct-post)
- **Dos pasos separados:** el App Review concede el scope `video.publish`, y es distinto de la auditoría que levanta la restricción a privado. Según el FAQ de App Review, la revisión tarda de varios días a dos semanas (dato de fuente secundaria). La auditoría revisa el uso previsto y una UX de publicación obligatoria. — [AdaptlyPost](https://adaptlypost.com/blog/why-does-my-app-need-approval-post-tiktok); [bundle.social: TikTok API approval (ago-2026)](https://bundle.social/blog/tiktok-api-approval); [TikTok Getting started FAQ](https://developers.tiktok.com/docs/en/getting-started-faq)
- **Upload to Inbox (borrador):**
  - Requiere el scope `video.upload`. El endpoint es `POST /v2/post/publish/inbox/video/init/`, con 6 peticiones por minuto por token.
  - Admite como máximo 5 "pending shares" por 24 h.
  - El usuario recibe una notificación en la app y completa la publicación en el editor de TikTok. El estado `PUBLISH_COMPLETE` y el webhook `post.publish.complete` confirman que lo publicó.
  - [Upload content – get started](https://developers.tiktok.com/docs/en/content-posting-api-get-started-upload-content); [Upload video reference](https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video)
- **Postiz y TikTok:** la documentación de Postiz para TikTok describe la misma limitación de auditoría para quien hace self-host con su propia app. — [docs.postiz.com/providers/tiktok](https://docs.postiz.com/providers/tiktok)

### Inferences
- **Ruta práctica a coste cero para el usuario:**
  1. Crear una app en developers.tiktok.com con el producto Content Posting API y Login Kit. Necesita una URL de sitio web y una política de privacidad, por ejemplo una página simple en el propio VPS.
  2. Usar Upload to Inbox desde n8n o un script.
  3. Completar el post desde el móvil en unos 10 segundos por video.
  4. En paralelo, solicitar la auditoría de Direct Post con la UX exigida: el usuario elige la privacidad, ve un aviso de consentimiento, etc. Postiz ya implementa ese flujo, lo que puede ayudar a argumentar la auditoría.
- Los servicios SaaS que publican en TikTok (Buffer, Metricool, Blotato, etc.) lo hacen porque ya tienen su app auditada. Esa es la "alternativa" a la auditoría, pero suele implicar plan de pago o límites del plan gratuito.

### Gaps
- No encontré confirmación oficial de si los borradores de Upload to Inbox de clientes no auditados también acaban forzados a privado; por diseño, la privacidad la elige el usuario en la app.
- Tampoco encontré tasas de aprobación ni plazos oficiales de la auditoría para desarrolladores individuales en 2026.

## 4. Instagram Graph API (Reels) y Facebook Pages Reels API

### Takeaway
Ambas son gratuitas. Para tu propia cuenta basta con "Standard Access", sin App Review, siempre que tu usuario tenga un rol en la app de Meta y permisos sobre la Página o cuenta. Instagram exige una cuenta Business o Creator y una URL pública del video, o la subida resumable. Límites: Instagram admite 50 posts por API cada 24 h (algunas versiones de la documentación dicen 100). Facebook Reels admite 30 reels por API cada 24 h por Página.

### Cited Findings
- **Instagram, límite de publicación:**
  - Una página de Meta dice 50 publicaciones vía API en 24 h móviles, y el endpoint `content_publishing_limit` muestra quota 50 con `quota_duration` de 86400. — [IG User Content Publishing Limit](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit)
  - Otra versión de la página de Content Publishing indica 100. — [Content Publishing](https://developers.facebook.com/docs/instagram-platform/content-publishing/)
  - Conclusión: hay discrepancia; conviene consultar el endpoint en vivo.
- **Instagram, contenedores:** expiran a las 24 h, y una cuenta puede crear como máximo 400 contenedores en 24 h. — [IG User Media](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media)
- **Instagram, flujo Reels:**
  - Paso 1: `POST /<IG_ID>/media` con `media_type=REELS` y `video_url`, que debe ser una URL públicamente accesible, o con la subida resumable.
  - Paso 2: `POST /<IG_ID>/media_publish`.
  - Un reel publicado devuelve `media_type=VIDEO`; para distinguirlo hay que usar `media_product_type`.
  - [Content Publishing](https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/content-publishing); [Resumable uploads](https://developers.facebook.com/documentation/instagram-platform/content-publishing/resumable-uploads)
- **Permisos de Instagram:**
  - Con Instagram (Business) Login: `instagram_business_basic` + `instagram_business_content_publish`.
  - Con Facebook Login: `instagram_basic` + `instagram_content_publish` + `pages_read_engagement`, y el token debe pertenecer a alguien con tareas MANAGE o CREATE_CONTENT sobre la Página vinculada.
  - El App Review solo es necesario para Advanced Access, es decir, para usuarios sin rol en la app.
  - [Instagram Platform Overview](https://developers.facebook.com/documentation/instagram-platform/overview); [App Review for Instagram API](https://developers.facebook.com/docs/instagram-platform/app-review); [Zernio (secundaria)](https://zernio.com/instagram/app-review)
- **Facebook Reels, límite y destino:** 30 reels publicados vía API en 24 h móviles, y solo se puede publicar en Páginas, no en perfiles personales. — [Reels Publishing API](https://developers.facebook.com/docs/video-api/guides/reels-publishing); [singhamandeep.com](https://singhamandeep.com/?p=1532)
- **Facebook Reels, flujo:** `POST /{page-id}/video_reels` con `upload_phase=start` → subida del binario a `rupload.facebook.com` → `upload_phase=finish` con `video_state=PUBLISHED`. Admite reanudar subidas y requiere un Page access token de alguien con tarea CREATE_CONTENT. — [Reels Publishing API](https://developers.facebook.com/docs/video-api/guides/reels-publishing)
- **Facebook Reels, requisitos y fallos reportados:** el video debe tener una resolución mínima de 540p. En el foro hay reportes de videos atascados en "processing". — [Reels Publishing API](https://developers.facebook.com/documentation/video-api/guides/reels-publishing); [Meta dev community thread](https://developers.secure.facebook.com/community/threads/367576689140784/)

### Inferences
- **Configuración recomendada:**
  1. Convertir Instagram a cuenta Creator o Business y vincularla a una Página de Facebook, que se crea gratis.
  2. Crear una app de Meta de tipo Business con tu usuario como admin.
  3. Generar un Page token o un System User token de larga duración.
  4. Servir el MP4 desde el VPS por HTTPS (Nginx o Caddy) para usarlo como `video_url`.
  5. Publicar un solo video en IG Reels y en FB Reels desde n8n con nodos HTTP Request.
- Con 1 a 3 videos al día se está muy lejos de los límites de 30 y 50 por día.

### Gaps
- No encontré la lista oficial completa de especificaciones de FB Reels (duración, aspect ratio, tamaño); solo el mínimo de 540p.
- No pude resolver la discrepancia 50 frente a 100 del límite de Instagram.

## 5. Schedulers multi-plataforma self-hosted gratuitos y planes free de SaaS

### Takeaway
Postiz (AGPL-3.0) es la mejor opción para self-hosting en el VPS. Soporta YouTube, TikTok, Instagram, Facebook y más de 20 redes, tiene API pública y nodo para n8n, y Hostinger lo ofrece como aplicación de un clic. Aun así, el usuario tiene que crear sus propias apps de desarrollador en cada plataforma, así que las restricciones de las secciones 1 a 4 (sobre todo la auditoría de TikTok) siguen aplicando. Los planes gratuitos de Buffer y Metricool son limitados y no aportan automatización API fiable.

### Cited Findings
- **Postiz, licencia y plataformas:** el núcleo es AGPL-3.0 y es self-hostable. Plataformas listadas: X, LinkedIn, Facebook, Instagram, TikTok, Reddit, YouTube, Bluesky, Mastodon, Discord y otras (las cifras varían entre más de 20 y 33 según la fuente). Está disponible como app en Hostinger. — [GitHub gitroomhq/postiz-app](https://github.com/gitroomhq/postiz-app); [Hostinger: Postiz](https://www.hostinger.com/ph/applications/postiz)
- **Postiz, API pública:** se autentica con una API key (Settings > Developers > Public API) o con OAuth2. En self-host la base es `https://{NEXT_PUBLIC_BACKEND_URL}/public/v1`. El endpoint de crear post está limitado a 90 peticiones por hora (100 en la nube). — [Postiz Public API](https://docs.postiz.com/public-api/introduction)
- **Postiz, nodo n8n:** existe un community node oficial, `n8n-nodes-postiz`, y Postiz publica guías para combinarlo con n8n. — [GitHub gitroomhq/postiz-n8n](https://github.com/gitroomhq/postiz-n8n); [Postiz blog: use Postiz with n8n](https://postiz.com/blog/use-postiz-with-n-8-n)
- **Buffer Free:** 3 canales y 10 posts programados por canal. Una fuente menciona acceso API con unas 3,000 peticiones al mes en el plan gratuito, pero no está confirmado por Buffer. — [Buffer Free Plan Limits 2026](https://marcandrews.com/buffer-free-plan-limits-2026-exactly-what-you-get/); [hashtagtools](https://hashtagtools.io/blog/buffer-free-plan-limits-pricing-2026)
- **Metricool Free:** 1 marca y 20 posts publicados al mes; LinkedIn y X no están incluidos. — [Metricool Help: Free vs paid](https://help.metricool.com/main-differences-between-free-and-premium-plans-bl0v9)

### Inferences
- **Recomendación:** n8n + scripts propios para YouTube e IG/FB, que es lo más simple y no tiene dependencias. Postiz es opcional si se quiere una interfaz de calendario y un solo endpoint.
- Para TikTok sin auditoría, ninguna herramienta self-hosted evita el modo privado. Las únicas salidas son Upload to Inbox, aprobar la auditoría o un SaaS con app ya auditada.
- El plan free de Buffer (3 canales, 10 en cola) podría cubrir TikTok + YouTube + IG con 1 post al día si su API realmente está disponible en free. Hay que verificarlo.

### Gaps
- No encontré datos fiables sobre Mixpost Lite: plataformas, si incluye TikTok o YouTube, ni su licencia en 2026.
- No confirmé si Metricool Free incluye TikTok o YouTube, ni si Buffer Free expone API para publicar video.
- No consulté Later por falta de presupuesto de búsquedas.

## 6. Riesgos prácticos: spam, monetización con IA y ritmo recomendado

### Takeaway
El mayor riesgo no es la API sino la monetización. Desde jul-2025 la política de YPP de "contenido repetitivo" pasó a llamarse "inauthentic content" y se dirige a contenido masivo o hecho con plantillas, incluido el generado con IA. En jul-2026 YouTube la aclaró aún más en tres categorías. Para un canal automatizado con IA, cada video debe aportar valor diferenciado y no ser casi idéntico a los demás.

### Cited Findings
- **Jul-2025:** YouTube renombró "repetitious content" como "inauthentic content" y aclaró que incluye el contenido repetitivo o producido en masa. Lo describió como un cambio menor. — [TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/); [gHacks, 15-jul-2025](https://www.ghacks.net/2025/07/15/youtube-wont-allow-inauthentic-videos-to-be-monetized-no-more-ai-trash/); [Política YPP](https://support.google.com/youtube/answer/1311392?hl=en)
- **Jul-2026:** las pautas separan el contenido inauténtico en tres categorías:
  1. Genérico, repetitivo o basado en plantillas, incluidos canales que dependen mucho de IA o CGI para videos casi idénticos.
  2. Contenido perturbador o desagradable.
  3. Personajes de IA hablando de temas sensibles.
  - Usar IA para editar, escribir guion o producir sigue siendo monetizable si el video aporta valor único.
  - [TechCrunch 20-jul-2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/); [TechRepublic](https://techrepublic.com/article/news-youtube-ai-video-monetization-rules)
- **Ambigüedad:** la cobertura de prensa señala que YouTube sigue siendo vago sobre qué es "highly repetitive". — [TechCrunch](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)

### Inferences
- **Ritmo sugerido:** de 1 a 3 Shorts y como mucho 1 video largo al día por canal, con horas variadas mediante `publishAt`. Es una inferencia razonable, no una cifra oficial; ninguna plataforma publica un umbral anti-spam.
- **Metadatos:** marcar `containsSyntheticMedia` cuando el contenido sea realista, variar títulos y descripciones, y no reutilizar la misma plantilla visual y de voz de forma idéntica.
- **Revisión humana:** usar privado más `publishAt` deja margen para revisar.
- **TikTok y Meta:** un volumen alto desde cuentas nuevas puede limitar el alcance. Calentar la cuenta con uso manual al principio es recomendación habitual de la industria, pero no encontré fuentes oficiales.

### Gaps
- No encontré documentación oficial de umbrales anti-spam para uploads por API en ninguna plataforma.
