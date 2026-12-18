# Lista de control: lo que pide la guía en cada fase

Recórrela **al cerrar cada fase** y otra vez antes de generar el informe. Cada punto termina en uno de tres sitios:

- un hallazgo (correcto, atención o bloqueante) con su evidencia,
- `sin_datos` en `informe.json`, con el motivo y qué acceso haría falta,
- o "no aplica", con una línea de por qué (en el hallazgo de la fase).

**Ningún punto se queda sin destino.** Lo que no se hizo y no se avisa es el error más grave de un informe (ver `Memoria/errores.md`, 2026-12-17).

## Fase 1 — Money pages
- [ ] Los 7 tipos de keyword de dinero: producto, funcionalidades, industrias, casos de uso, **comparativas**, precio, integraciones (o su equivalente: ubicación en servicios locales).
- [ ] Completados con Labs **y** con autocompletado / búsquedas relacionadas / «Otras preguntas».
- [ ] ¿Cada keyword tiene página? Tabla con la situación de cada una.
- [ ] **Comparativas:** una página honesta por competidor real. No se descartan por volumen bajo en Google: se valoran por su peso en la IA (prompt «alternativas a [competidor]»).

## Fase 2 — Acceso
- [ ] Search Console: seguridad y acciones manuales (solo en la interfaz: si no hay acceso, `sin_datos`).
- [ ] Search Console: ajuste «IA generativa en la Búsqueda» en «Incluir» (solo en la interfaz).
- [ ] Money pages indexadas (inspección de URL).
- [ ] Snippets no bloqueados (`nosnippet`, `max-snippet:0`) en las money pages.
- [ ] robots.txt: cada bot de IA (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, Claude-User, PerplexityBot, Perplexity-User), CCBot, comentarios que no hacen nada.
- [ ] Prueba por user-agent de todos esos bots (y decir que es por user-agent, no por IP).
- [ ] Cloudflare / AI Crawl Control (o "no usa Cloudflare").
- [ ] HTML inicial frente a renderizado en todas las money pages (`scripts/comparar_render.py`): noindex, canonical, title, H1, enlaces y datos estructurados en el HTML del servidor.
- [ ] JavaScript: página sin JS frente a con JS, **con captura** para el cliente.
- [ ] Bing: sitio verificado, sitemap enviado, IndexNow, informe AI Performance.
- [ ] Logs: bots de búsqueda de IA en las money pages, qué reciben, IP verificadas (o `sin_datos`).
- [ ] Código HTTP de las URL que citan las IA (`visibilidad_ia.py` lo hace).

## Fase 3 — Salud
- [ ] Errores 5xx y 429.
- [ ] Páginas huérfanas entre las importantes.
- [ ] Bucles y cadenas de redirección, también en las URL del sitemap.
- [ ] Filtro: ¿impide encontrar, leer o entender una página importante? Lo demás, al anexo.

## Fase 4 — Confianza
- [ ] **Huecos de enlaces:** qué sitios de confianza enlazan a los competidores y no al cliente (intersección de dominios o Bing «Similar sites»). No basta con contar dominios.
- [ ] Menciones de marca (LLM Mentions; para países distintos de EE. UU. usa la plataforma `google`).
- [ ] Schema Organization en la portada, con sameAs hacia LinkedIn, YouTube, Wikipedia si existe y los directorios que consulta la IA.

## Fase 5 — Línea base
- [ ] Posición actual de cada keyword de dinero (Search Console y Labs).
- [ ] **CTR frente a posición**, a nivel de consulta y **sin marca** (las páginas que salen como enlaces de sitio bajo la portada tienen CTR bajo y no es un problema).
- [ ] **Canibalización:** consultas sin marca con más de una URL propia.
- [ ] Prueba de memoria en cada motor.
- [ ] Prompts con búsqueda web, varias corridas, con al menos un prompt de cada tipo: categoría, sector o caso de uso, local (si aplica) y «alternativas a [competidor]».
- [ ] **IA de Google:** AI Overview (SERP con `load_async_ai_overview`) y Modo IA (`serp/google/ai_mode`) para las búsquedas de money pages.
- [ ] **Modo IA con SerpApi** (si está conectado): 7 preguntas sin marca + 1 de control congeladas en `prompts-ai-mode.json`, 3 corridas sin caché, analizadas con `ai_mode_serpapi.py`. Alertas «citada sin mencionar» y «no concluyente» revisadas; fuentes repetidas clasificadas y llevadas a la fase 4.
- [ ] Copilot: `sin_datos` (no hay herramienta).
- [ ] Tasa de mención, posición, citación propia (y qué páginas cita: ¿money pages?).
- [ ] Panel de fuentes y Mention Gap.
- [ ] Evolución en el tiempo (LLM Mentions `historical`) o motivo para no pedirla.
- [ ] Volumen de búsqueda en IA para priorizar los prompts.

## Fase 6 — Cobertura
- [ ] Preguntas de: fan-out de las IA, «Otras preguntas» de la SERP, seguimientos del AI Overview, consultas de Search Console con qué/cómo/cuál/cuánto.
- [ ] Careo pregunta por pregunta con cada money page (Content Parsing o Decodo).
- [ ] Destino de cada pregunta: en la money page, página propia o artículo de apoyo.
- [ ] La pregunta principal, respondida arriba de la página.

## Fase 7 — Enfoque
- [ ] Mapa de cercanía al centro (opcional) o revisión a mano si el blog es pequeño.
- [ ] Tandas de posts y listas autopromocionales.
- [ ] Enlaces internos de los posts en tema hacia las money pages.

## Informe
- [ ] La evidencia es el dato mismo (cifra, fragmento, captura), no la ruta de un archivo interno.
- [ ] Los KPI de IA dicen cuántas corridas hay detrás.
- [ ] Los estudios que respaldan un hallazgo se citan dentro de él (`references/fuentes.md`).
