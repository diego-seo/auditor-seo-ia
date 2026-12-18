# Fase 5 — Línea base en Google y en la IA

Lo anterior es lo mínimo para ser considerado. Ahora se mide **dónde está hoy** el sitio, en Google y en las respuestas de IA. Sin línea base, dentro de unos meses no habrá forma de saber si algo funcionó. (El agente no hace el seguimiento: deja la foto de hoy para que se pueda comparar en la próxima auditoría.)

---

## Parte A — Google

### A.1 Posición de cada money page

- **Search Console (vía Composio o MCP directo)** ya registra la posición media de cada búsqueda: no hace falta un rastreador de posiciones. Toma las keywords de dinero de la fase 1 y anota dónde posiciona hoy cada money page.
- **DataForSEO Labs** (no depende de Search Console, sirve también para competidores): `ranked_keywords` (todas las keywords de un dominio con su posición) y `relevant_pages` (reparto de rankings y tráfico estimado por página).
- Si no coinciden, **manda Search Console**.

### A.2 CTR frente a posición

Si una página está en el top 3 pero recibe muchos menos clics que otras del sitio en la misma posición, algo de la intención, el título o el snippet no conecta. Google recuerda en qué resultados hace clic la gente (en el juicio antimonopolio se describió el sistema Navboost, que memoriza datos de clics): una página que posiciona pero que la gente ignora es un problema a corregir pronto.

Skill de apoyo: **`gsc-opportunities`** (matriz posición × CTR).

**Hazlo a nivel de consulta y separa la marca.** Por página, la posición media mezcla consultas. Y las páginas que salen como enlaces de sitio bajo la portada en las búsquedas de marca (contacto, quiénes somos…) tienen posición 1–3 y CTR bajísimo sin que sea un problema: el clic se lo lleva la portada. Es gratis: usa la exportación consulta × página de Search Console que ya se descargó.

### A.3 Canibalización

Dos o más páginas propias compitiendo por la misma búsqueda: Google no distingue cuál posicionar y quedan dos páginas débiles en vez de una fuerte.

- En Search Console: para cada keyword de dinero, pestaña Páginas. Si dos o tres páginas propias se turnan, hay canibalización.
- Barrido completo con DataForSEO: `ranked_keywords` del dominio y marcar las keywords con más de una URL propia. Confirmar en vivo con la SERP (`serp/google/organic`) y, si hace falta, ver el histórico con Historical SERPs.

Skill de apoyo: **`keyword-cannibalization-detector`**.

### A.4 AI Overview y Modo IA de Google

- `serp/google/organic/live/advanced` indica si la búsqueda muestra **AI Overview** y qué fuentes cita.
- `serp/google/ai_mode/live/advanced` devuelve la respuesta del **Modo IA** con sus referencias. **Si SerpApi está conectado, el Modo IA se mide con SerpApi** (gratis, ver A.5) y este endpoint no se usa.
- Anota, por keyword de dinero: ¿hay AI Overview?, ¿cita al sitio?, ¿cita a competidores?

Skill de apoyo: **`google-ai-overview-keyword-finder`**.

### A.5 Modo IA con SerpApi (gratis, si está conectado)

Guía de instalación: `documentacion/08-serpapi.md`. Plan gratuito: 250 búsquedas al mes y 50 por hora; las que fallan, dan error o salen de la caché no cuentan.

**Vía.** Composio (`SERPAPI_QUERY_GOOGLE_AI_MODE`, parámetros `query`, `country_code`, `language_code`, `location`, `device`, `no_cache`), el MCP oficial de SerpApi o `scripts/ai_mode_serpapi.py consultar` (clave en la variable `SERPAPI_API_KEY`). Si hay dos vías, pregunta cuál usar. **No uses `SERPAPI_SEARCH` de Composio**: devuelve solo 5 resultados y no acepta país ni idioma. La SERP normal, el AI Overview y «Otras preguntas» siguen con DataForSEO.

**Las 8 preguntas.** 7 sin la marca y 1 de control:

1. Categoría pura: «¿Cuál es el mejor [categoría] para [segmento] en [país]?»
2. Dolor o caso de uso: «¿Qué opciones hay para [problema concreto] en [segmento]?»
3. Norma o regulación local: «Necesito cumplir con [norma], ¿qué opciones hay?» *(si no aplica, otra de caso de uso)*
4. Tarea operativa: «¿Qué me sirve para [tarea diaria del comprador]?»
5. Alternativas: «¿Qué alternativas a [competidor líder] hay en [país]?»
6. Precio: «¿Cuánto cuesta [producto o servicio] para una empresa de [tamaño]?»
7. Geografía: «¿Qué [categoría] hay en [ciudad]?» o una norma de otro país
8. **Control:** «¿Qué es [marca] y qué opinan de ella?» (**no cuenta en el puntaje**: siempre sale positivo)

Reglas:
- Las 7 primeras **no nombran al cliente**. Se mide si aparece cuando nadie lo nombró.
- Escritas como escribe el comprador, en frase completa, no como keyword.
- **Una sola variable por pregunta** (si cambian la norma y el país a la vez, no se sabe qué movió la respuesta).
- **Texto congelado** en `datos/serp-ia/prompts-ai-mode.json` (`[{"id", "texto", "tipo", "control"}]`) y leído de ahí, nunca reescrito. Las marcas y variantes del cliente y los competidores van en `datos/serp-ia/marcas.json`.

**La consulta.** `gl` (país) es obligatorio o la respuesta se vuelve genérica. Ubicación a nivel de ciudad. `no_cache: true` en la medición (nunca junto a `async: true`). **3 corridas por pregunta** = 24 búsquedas por auditoría: pide confirmación diciendo cuántas búsquedas gratuitas gastas. Guarda cada respuesta completa en `datos/serp-ia/ai-mode/` con nombre `ai-mode-p<id>-r<n>-<fecha>.json`. Ante un 401 o un 429, para la tanda entera (no reintentes pregunta a pregunta).

**La lectura** (`py scripts/ai_mode_serpapi.py analizar --respuestas datos/serp-ia/ai-mode --prompts datos/serp-ia/prompts-ai-mode.json --marcas datos/serp-ia/marcas.json --salida datos/serp-ia`):

- La marca se busca en `text_blocks` (párrafos, listas y tablas), **nunca en `reconstructed_markdown`** ni en los títulos de las fuentes. Los marcadores `[Inicio del resaltado]` y `[Fin del resaltado]` se quitan antes de buscar.
- **Ojo:** Google enlaza algunos nombres dentro de las listas y la API los pierde **también en `text_blocks`**, no solo en el markdown. Se ve como una frase que empieza raro («…desde [ciudad]: y [marca] son…»). Si la marca no aparece y hay huecos así, el resultado es **no concluyente**: revísalo a mano en `search_metadata.google_ai_mode_url`, nunca lo des por «no mencionada».
- Normaliza antes de comparar (minúsculas, sin tildes ni espacios) y usa las variantes de `marcas.json`.
- **Mencionada** (nombre en el texto) y **citada** (dominio en `references[].link`) se registran por separado.
- **Posición** = orden de aparición frente a los competidores seguidos. No la inventes si la marca no sale. Como en el resto de la IA, es un dato secundario: lo que vale es la frecuencia.
- Con 3 corridas se reporta lo que pasa en la mayoría (la moda), no una respuesta suelta.
- Compara `search_parameters.location_used` con `location_requested`: si difieren, anótalo; esa medición no es comparable con otra.

**Puntaje:** visibilidad = preguntas sin marca con «mencionada» ÷ 7. Citación = preguntas sin marca con «citada» ÷ 7.

**Cómo interpretarlo (va al informe):**
- **Citada y no mencionada → alerta.** La IA aprendió del tema con la web del cliente y recomendó a otro. No se arregla con más contenido, sino con money pages que respondan la pregunta en vez de explicar el tema.
- **Fuentes repetidas = plan de trabajo.** Un dominio que aparece en 3 o más preguntas es de donde la IA saca la categoría. Clasifica cada fuente: directorio (pedir ficha), comparador o ranking (entrar), medio, o sitio de competidor (nada que hacer). Lleva las clave a la fase 4 (confianza).
- **Una medición no es una tendencia.** Solo se compara con otra auditoría si las preguntas, el país, la ciudad y el dispositivo son idénticos y las dos se hicieron sin caché.

---

## Parte B — IA (ChatGPT, Claude, Gemini)

Dos preguntas distintas:
1. **¿La IA conoce la marca de memoria?** (lo que aprendió al entrenarse)
2. **¿La encuentra y la recomienda cuando busca en la web?**

**Regla de oro:** una sola respuesta no dice nada. Un estudio con 600 voluntarios (SparkToro) encontró menos de 1 probabilidad entre 100 de obtener dos veces la misma lista de marcas. **La métrica válida es la frecuencia de aparición en muchas corridas; "la posición en la IA" no es una métrica fiable.** (Ver `fuentes.md`.)

### B.1 Los prompts

Por defecto, **12 prompts** con las preguntas que haría un comprador, escritos a partir de las keywords de las money pages. Mezcla tipos:

- Categoría: "mejor [producto] para [caso de uso / industria] en [país]".
- Comparativa: "alternativas a [competidor principal]". Un prompt que nombra al cliente ("[marca] vs [competidor]") solo vale como **control**: se guarda aparte y no cuenta en el puntaje de visibilidad, porque si la pregunta nombra la marca la respuesta siempre habla de ella.
- Decisión: "cuánto cuesta [producto]", "qué [producto] tiene [integración]".

Si el presupuesto obliga a usar menos prompts, **conserva al menos uno de cada tipo**: categoría, sector o caso de uso, local (si el negocio lo es) y «alternativas a [competidor principal]». Este último suele ser el que mejor muestra cómo ve la IA a la marca.

Valídalos con el usuario y guárdalos en `proyecto.md`. Para priorizarlos, `ai_optimization/ai_keyword_data/keywords_search_volume/live` da el volumen de uso estimado en IA de cada keyword.

### B.2 ¿La conoce de memoria? — LLM Responses

Consulta al modelo **sin búsqueda web** y pregunta por la marca ("¿Qué es [marca]? ¿A qué se dedica?").

- `ai_optimization/chat_gpt/llm_responses/live`
- `ai_optimization/claude/llm_responses/live`
- `ai_optimization/gemini/llm_responses/live`

Repite **20 veces por modelo** y cuenta: en cuántas la reconoce bien, en cuántas la confunde con otra y en cuántas no la identifica. Una marca que la IA ya conoce arranca con ventaja: un estudio de la Universidad de Toronto vio que ChatGPT incluyó una marca en sus propias búsquedas el 67% de las veces cuando ya la recomendaba de memoria, frente al 11% cuando no.

### B.3 ¿La encuentra cuando busca? — LLM Scraper

Devuelve la respuesta real de la interfaz, buscando en la web (`force_web_search: true`):

- `ai_optimization/chat_gpt/llm_scraper/live/advanced`
- `ai_optimization/gemini/llm_scraper/live/advanced`

**Claude no tiene scraper de su búsqueda:** para Claude se usa LLM Responses con los mismos prompts (y búsqueda web si el endpoint la ofrece), indicándolo en el informe.

Cada llamada admite una sola tarea: son N llamadas por prompt. Por defecto **20 corridas por prompt** (la literatura recomienda 60–100 para conclusiones firmes; ofrece subir si el presupuesto lo permite). Guarda cada respuesta en `datos/ia/` etiquetada con motor, prompt y número de corrida. Campos clave:

| Campo | Para qué |
|---|---|
| `markdown` | Respuesta completa: ¿nombra la marca?, ¿en qué lugar de la lista? |
| `sources` | Fuentes citadas en la respuesta final (dominio, URL, título, fecha) |
| `search_results` | Todo lo que consultó, incluido lo descartado |
| `fan_out_queries` | Las búsquedas que lanzó por detrás (se usan en la fase 6) |
| `brand_entities` | Marcas mencionadas, con categoría y URLs |

### B.4 Puntaje de visibilidad (se calcula, no viene hecho)

Tres métricas sobre las respuestas guardadas:

1. **Tasa de mención:** % de corridas en que aparece la marca.
2. **Posición media en la lista:** cuando aparece, en qué puesto (como dato secundario, nunca como titular).
3. **Tasa de citación propia:** cuántas URLs citadas son del sitio y **cuáles** (¿money pages o solo posts del blog?).

**Cómo se calcula:** guarda las corridas de los prompts en `datos/ia/prompts/` y las del test de memoria en `datos/ia/memoria/` (el nombre de cada archivo debe incluir `chatgpt`, `claude` o `gemini` si la respuesta no trae la ruta del endpoint) y ejecuta:

```
py scripts/visibilidad_ia.py --carpeta "Proyectos/<dominio>/datos/ia/prompts" --memoria "Proyectos/<dominio>/datos/ia/memoria" --marca "<marca>" --variantes "<variante1>,<variante2>" --dominio <dominio> --salida "Proyectos/<dominio>/datos"
```

Produce: `ia-visibilidad-*.csv` (las tres métricas por prompt y motor), `ia-dominios-citados-*.csv` (fuentes dominantes, fase 4), `ia-marcas-*.csv` (competidores que nombra la IA), `ia-fan-out-*.csv` (preguntas de la fase 6), `ia-memoria-*.csv` (respuestas para clasificar **leyéndolas**: reconoce / confunde / no identifica; el script no lo decide) e `ia-bloque-informe-*.json`, que se copia tal cual en `visibilidad_ia` del `informe.json` (añade a mano `memoria` con los recuentos y `nota`). Revisa a mano unas cuantas respuestas: si la marca tiene un nombre común, ajusta las variantes para evitar falsos positivos.

**Código HTTP de las URL citadas (gratis, va incluido).** El script pide cada URL del sitio que citan las IA y sigue las redirecciones. Lo deja en `ia-estado-urls-*.csv` y añade la columna "Respuesta HTTP" a la tabla "Páginas del sitio que cita la IA". Con `--estado todas` revisa también las URL de terceros (directorios y competidores); con `--estado no` se salta la comprobación.

| Resultado | Etiqueta | Qué hacer |
|---|---|---|
| 200 | Correcto | Nada |
| 301/302 → 200 | Atención | La IA cita una URL vieja: actualizar enlaces internos y sitemap a la URL final. Si redirige a la portada u otra página no equivalente, es un error |
| 404, 410, 5xx, dominio que no existe | Bloqueante | La cita se desperdicia: restaurar la página o redirigir (301) a su equivalente. **Entra al plan en el bloque Acceso** |
| 401, 403, 429, conexión cortada | Sin datos | La web rechaza peticiones automáticas: no prueba que esté rota. Si es del sitio del cliente, comprobarla a mano en el navegador |
| Certificado SSL no válido | Atención | Revisar el certificado: los bots pueden descartar la página |

**El hallazgo está en el desglose por prompt, no en el promedio.** Patrón típico: la marca aparece en el 80–90% del prompt que describe lo que hace bien y en el 0% de "alternativas a [competidor grande]". Significa que la IA sabe quién es, pero no la tiene en la categoría donde se decide la compra.

### B.5 Fuentes y Mention Gap — LLM Mentions

Base agregada de menciones de DataForSEO (plataformas `chat_gpt` y `google` para AI Overview). **Siempre `limit: 100`.**

- `llm_mentions/target_metrics/live`: menciones y volumen en IA de la marca o el dominio, con desgloses por dominio fuente y por marca.
- `llm_mentions/top_mentioned_domains/live` y `top_mentioned_pages/live`: qué dominios y páginas aparecen más asociados al tema (el "panel de fuentes").
- `llm_mentions/top_mentioned_brands/live`: qué marcas dominan la categoría.
- `llm_mentions/search_mentions/live`: menciones una a una.
- **Mention Gap:** con `target` (hasta 10 entidades) y `search_filter: include/exclude`, pide los dominios que mencionan al competidor **excluyendo** los que ya mencionan a la marca. Lo que queda es la lista de outreach.

### B.6 Evolución hacia atrás (sin seguimiento propio)

- `llm_mentions/historical/live`: menciones y volumen en IA mes a mes.
- `llm_mentions/timeseries_delta/live` y `timeseries_new_lost/live`: cambios entre fechas y menciones ganadas/perdidas.

---

## Coste orientativo (confírmalo antes de lanzar)

Con 12 prompts × 20 corridas, tarifas de `documentacion/03-dataforseo.md`:

| Pieza | Cálculo | Orientativo |
|---|---|---|
| Scraper ChatGPT + Gemini | 12 × 20 × 2 = 480 llamadas | ~0,58 USD en cola estándar; ~1,90 USD en live |
| Memoria (LLM Responses) | 20 × 3 modelos = 60 tareas | Céntimos de DataForSEO + lo que cobre cada modelo |
| Claude con los 12 prompts | 12 × 20 = 240 tareas | ~0,05 USD por corrida con búsqueda web (claude-sonnet-5-5, observado en 2026-12): ~12 USD. Es la pieza más cara: reduce corridas de Claude si las respuestas se repiten |
| LLM Mentions | ~6 llamadas × 100 filas | ~1,20 USD. Ojo: la plataforma `chat_gpt` solo tiene datos de EE. UU. en inglés; para otros países usa `google` (AI Overviews), cuya base puede ser pequeña |
| AI Overview + Modo IA | 10 búsquedas de money pages + 3 preguntas en Modo IA | ~0,05 USD |
| Modo IA con SerpApi | 8 preguntas × 3 corridas = 24 búsquedas | **0 USD** (del cupo gratuito de 250 al mes) |

Una petición de LLM Mentions con 1.000 filas cuesta ~1,10 USD: con el límite suelto en varios endpoints el total se dispara. Lo que cobra cada modelo en LLM Responses no es fijo: estímalo con una prueba pequeña y anótalo en `Memoria/apis.md`.

## Resultado de la fase

- Google: posición, CTR y canibalización por money page; AI Overview/Modo IA por keyword.
- IA: reconocimiento de memoria por modelo; tasa de mención, posición media y citación propia **por prompt y por motor**; fuentes dominantes; Mention Gap.
- Todo en `datos/` y resumido para el informe.
