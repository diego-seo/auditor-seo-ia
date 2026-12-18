---
name: google-ai-overview-keyword-finder
description: >
  Encuentra qué keywords activan un AI Overview de Google: expande keywords semilla
  con la API Keyword Ideas de DataForSEO Labs (include_serp_info), conserva solo las
  keywords cuya SERP contiene ai_overview y escribe un CSV ordenado por volumen de
  búsqueda. Úsalo cuando el usuario quiera encontrar keywords con AI Overview o hacer
  trabajo de GEO/SGE en Google: "qué keywords activan AI Overview", "keywords con AI
  Overview", "encontrar keywords con AI Overview", "dónde muestra Google un AI
  Overview", "oportunidades de keywords en AI Overview", "keywords SGE", "qué
  búsquedas muestran la vista creada con IA", o cuando entregue keywords semilla y
  pregunte cuáles muestran un AI Overview. Es detección de AI Overview en la SERP:
  no es volumen de búsqueda de Google Ads ni volumen de búsqueda en IA/LLM (ChatGPT).
---

# Buscador de keywords con AI Overview de Google

## Qué produce este skill

| Salida | Qué es |
|--------|--------|
| `ai_overview_keywords_[YYYYMMDD].csv` | Una fila por keyword **cuya SERP contiene un `ai_overview`**. Columnas, en orden: `Palabra clave, Volumen de búsqueda, Dificultad, Intención, CPC, Competencia, Elementos de la SERP, URL de la SERP`, luego señales extra (`Índice de competencia`, `Tendencia mensual/trimestral/anual %`, `Última actualización SERP`) y el historial mensual de volumen de búsqueda (`Vol. 2026-07`, `Vol. 2026-06`, …, el más reciente primero). **Ordenado por Volumen de búsqueda, de mayor a menor**: las primeras filas son las mayores oportunidades de AI Overview. |
| Resumen en el chat | Cantidad de semillas, cuántas ideas de keywords volvieron, cuántas activan un AI Overview, las principales oportunidades por volumen y la nota `Datos obtenidos con DataForSEO`, impreso en el chat, no escrito en el archivo. |

El objetivo de la hoja es una lista priorizada de **dónde competir por visibilidad en
AI Overview**: términos de búsqueda reales que ya muestran un AI Overview hoy, con la
mayor demanda primero. El Paso 2 deja que el usuario elija el **algoritmo de
investigación**: Keyword Ideas (expansión amplia por categoría), Keyword Suggestions
(long tail que contiene la semilla) o Related Keywords (el grafo de "búsquedas
relacionadas" de Google). Los tres devuelven `serp_info`, así que la detección de AI
Overview es idéntica en todos. Hay disponible un **filtro de relevancia** opcional del
lado del cliente (Paso 4) como pulido secundario.

---

## El flujo (de un vistazo)

```
Leer keywords semilla (pegadas / .txt / .csv / .xlsx / Google Sheet)
   → confirmar Algoritmo + Ubicación + Idioma + opción del algoritmo + volumen mínimo
   → DataForSEO Labs, endpoint elegido (include_serp_info: true):
        Keyword Ideas (array de semillas)  |  Suggestions / Related (una semilla por llamada)
        filtro search_volume > mín  Y  serp_item_types HAS ai_overview,
        orden por search_volume desc, limit 1000
   → guardar respuesta(s) → scripts/build_report.py
        (extrae campos, desenvuelve keyword_data, conserva solo filas con ai_overview,
         deduplica, ordena, filtro de relevancia opcional para recortar ruido de categoría)
   → escribir CSV + resumen en el chat
```

Lee `references/endpoints.md` antes de la primera llamada: tiene el cuerpo exacto de
la petición, las rutas de los campos y cómo encontrar la herramienta MCP correcta.

---

## Requisitos previos: este skill funciona SOLO con el MCP `api_request`

**Este skill funciona exclusivamente con la herramienta MCP `api_request` de
DataForSEO**: el proxy REST autenticado genérico (ruta + cuerpo JSON, la autenticación
la gestiona el MCP). Es la única herramienta que puede enviar
`include_serp_info: true`, y **`serp_info` es lo que nos dice si una keyword activa un
AI Overview.** No hay ninguna vía soportada sin ella.

**Si no hay una herramienta `api_request` en la sesión, detente.** No intentes
ejecutarlo de otra forma. Dile al usuario: "Este skill requiere el MCP `api_request`
de DataForSEO (el proxy REST que admite `include_serp_info`). Conéctalo y vuelve a
intentarlo."

**Nunca la sustituyas por la herramienta tipada `dataforseo_labs_google_keyword_ideas`.**
**No** expone `include_serp_info` y devuelve items **sin ningún bloque `serp_info`**;
además *ignora en silencio* un filtro `serp_info.serp_item_types` en vez de dar error,
así que devolvería keywords que nunca se comprobaron realmente para AI Overview. Eso es
un resultado falso, el peor tipo posible, y es exactamente por eso que este skill está
atado a `api_request`.

- El nombre de la herramienta en tu sesión lleva como prefijo el id del MCP, p. ej.
  `mcp__<id>__api_request`. Si hay varios MCP de DataForSEO conectados, elige el que
  exponga `api_request`; si ninguno lo expone, detente como se indica arriba.
- Un error 401 / de credenciales → detente, pide al usuario que autentique ese MCP y
  vuelve a intentarlo. Nunca inventes volúmenes ni estado de AI Overview.
- Python 3 (solo biblioteca estándar) construye el CSV: no hacen falta paquetes extra.

---

## Reglas de interacción

Usa `AskUserQuestion` para las opciones fijas (algoritmo, ubicación, idioma y la opción
del algoritmo); pregunta en texto libre por la lista de keywords y otras respuestas
abiertas.

**Pregunta siempre la ubicación y el idioma; nunca los supongas.** Un mercado o idioma
equivocado cambia en silencio cada keyword y cada resultado de AI Overview, así que
`United States` / inglés se ofrecen como opciones preseleccionadas, pero el usuario
debe confirmarlas; no avances con ellas en silencio. El **algoritmo** también se
pregunta (Keyword Ideas preseleccionado por defecto). **El volumen mínimo es
opcional**: aplica el valor por defecto `100` sin preguntar, y solo pregunta si el
usuario lo menciona.

Si el primer mensaje del usuario ya indica el mercado, el idioma o el algoritmo,
tómalos como respondidos: confirma y sigue, en vez de volver a preguntar. Solo hay que
preguntar por los campos que el usuario no haya dado.

---

## Paso 1: Leer las keywords semilla

Acepta lo que ofrezca el usuario, en este orden:

- **Texto pegado**: una keyword por línea, o separadas por comas.
- **Una ruta de archivo**: `.txt`, `.csv` o `.xlsx`. Toma la columna de keywords (la
  columna llamada `Keyword` o `Palabra clave` si existe; si no, la primera columna;
  omite la fila de encabezado y las celdas vacías).
- **Google Sheets**: léela directamente si puedes, y pide al usuario que la pegue o
  exporte solo como último recurso. En orden de preferencia: (1) una herramienta
  conectada de Google Sheets / Drive, si está disponible; (2) el navegador, cuando el
  usuario tiene sesión iniciada en Google: abre la hoja y lee la columna de keywords;
  (3) una hoja compartida por enlace o pública: descarga su exportación CSV
  (`https://docs.google.com/spreadsheets/d/<ID>/export?format=csv&gid=<GID>`). Solo si
  ninguna de estas llega a la hoja, pide al usuario que la pegue o la comparta.

Normaliza un poco: quita espacios sobrantes, elimina líneas vacías y duplicados
exactos. Por lo demás, respeta la redacción del usuario: estas son las cadenas semilla
que se envían a la API. Guárdalas como `seeds` y recuerda `seed_count`.

Cuántas semillas van por llamada a la API depende del algoritmo elegido en el Paso 2:
**Keyword Ideas acepta hasta 200 semillas por petición** (por encima de eso, en
lotes); **Keyword Suggestions y Related Keywords aceptan una semilla por petición**,
así que se hace un bucle por semilla (una lista de N semillas = N llamadas; avisa del
coste cuando N sea grande). Si no queda ninguna semilla utilizable, detente y pide una
lista real: nunca envíes una petición vacía.

## Paso 2: Confirmar algoritmo, ubicación, idioma y volumen mínimo

Confirma esto de entrada con `AskUserQuestion` (opciones fijas), con preguntas cortas
y claras como las de ubicación e idioma, para que el alcance quede definido **antes**
de la llamada y no haya que disculparse después:

- **Algoritmo de investigación**: qué endpoint genera el universo de keywords. Los
  tres devuelven `serp_info`, así que la detección de AI Overview funciona igual en
  todos; se diferencian en *cómo* expanden las semillas **y en cuántas semillas
  aceptan por petición a la API**. Pregúntalo con un `AskUserQuestion` de tres
  opciones, y **la descripción de cada opción DEBE indicar su límite de keywords por
  petición**: el usuario lo necesita para juzgar el coste antes de elegir, así que no
  es opcional ni algo que se pueda resumir. Usa estas etiquetas y descripciones tal
  cual (la descripción es el texto después de la raya):

  - **Keyword Ideas** *(por defecto)*: Expansión amplia por categoría. **Acepta hasta 200 keywords por petición a la API** (toda la lista de semillas en una sola llamada).
  - **Keyword Suggestions**: Keywords long tail que contienen tu frase semilla (la más enfocada). **Acepta 1 keyword por petición a la API.**
  - **Related Keywords**: El grafo de "Búsquedas relacionadas" de Google, hasta la profundidad elegida. **Acepta 1 keyword por petición a la API.**

  Por defecto **Keyword Ideas** (coincide con la petición de referencia). La capacidad
  por petición es una diferencia real de coste y tiempo, no una nota al pie: Keyword
  Ideas cubre una lista de 200 semillas en **una** llamada, mientras que Suggestions y
  Related toman **una semilla por llamada**, así que una lista de N semillas cuesta
  **N llamadas**; dilo cuando el usuario elija una de esas con muchas semillas. Ver
  el Paso 3 para la petición de cada algoritmo.
- **Ubicación**: **pregunta siempre; nunca la supongas.** Envía `location_name` (solo
  un país, p. ej. `"United States"`, `"United Kingdom"`, `"Spain"`, `"Mexico"`) **o**
  `location_code` (p. ej. `2840` = Estados Unidos). Ofrece `United States` como opción
  preseleccionada, pero el usuario debe confirmarla: un valor por defecto silencioso
  cambia en silencio todos los resultados. Guarda una etiqueta legible para el
  resumen.
- **Idioma**: **pregunta siempre; nunca lo supongas.** `language_code`, p. ej. inglés
  → `en`, español → `es`. Ofrece inglés (`en`) como opción preseleccionada, pero
  confírmalo.
- **Opción del algoritmo**: el único ajuste de relevancia/alcance que pertenece al
  algoritmo elegido; pregúntalo solo para ese algoritmo:
  - **Keyword Ideas → `closely_variants`** (frase vs. amplia). `true` = ideas
    construidas alrededor de las palabras de tu semilla (más ajustado); `false` = ideas
    de categoría más amplias (más alcance). **Por defecto `true`** (el valor por
    defecto de la API es `false`, así que defínelo explícitamente). Límite honesto: la
    concordancia de frase conserva cualquier idea que contenga una *palabra* de la
    semilla, así que un solo token amplio en una semilla sigue colando ruido:
    `sales crm` aporta `sales`, que arrastra `black friday sales`. (Verificado en vivo:
    recortó semillas de CRM de 5.483 a 3.858 y redujo la deriva entre categorías, pero
    las filas con `sales` se mantuvieron.)
  - **Keyword Suggestions → `exact_match`** (por defecto `false`). `true` conserva solo
    la frase exacta (con palabras antes/después); `false` permite las palabras de la
    semilla en cualquier orden. Suggestions ya es "contiene la frase", así que es el
    algoritmo más pertinente por construcción: necesita poco ajuste extra.
  - **Related Keywords → `depth`** 1–4 (**por defecto `2`**). Rendimiento aproximado:
    1≈8, 2≈72, 3≈584, 4≈4680 keywords. Más profundidad = más alcance y más créditos.
- **Volumen de búsqueda mínimo** *(opcional, no hace falta preguntarlo)*: el umbral
  `search_volume >`. Por defecto `100` (coincide con la petición de referencia);
  aplícalo sin preguntar y cámbialo solo si el usuario pide otro umbral.

**Filtro de relevancia (Paso 4, opcional, todos los algoritmos).** Un post-filtro del
lado del cliente que conserva solo las keywords que comparten el *tema* de las
semillas: palabras compartidas por ≥2 semillas (para `crm software` / `sales crm` /
`crm for small business` el tema es `crm`, así que elimina el ruido del token `sales`
que los ajustes del servidor dejan pasar). Contrapartida: al ser una coincidencia de
tokens, puede descartar un sinónimo que no comparte ninguna palabra con las semillas
(p. ej. `customer relationship management software` no tiene el token `crm`). Úsalo
solo cuando el algoritmo elegido aún deje filas claramente fuera de tema; Suggestions
rara vez lo necesita.

Define el alcance con estas palancas **en el origen** y luego presenta los resultados
sin rodeos. Si queda algo de ruido, no escribas un párrafo lamentándolo: di en una
línea qué lo ajustaría (una semilla más limpia, concordancia de frase o el filtro de
relevancia) y sigue.

Si una ubicación o un idioma es ambiguo o no estás seguro de que esté soportado,
búscalo con `api_request` antes de gastar créditos: haz GET de la lista de ubicaciones
e idiomas de DataForSEO Labs (`/v3/dataforseo_labs/locations_and_languages`) o de la
lista de ubicaciones de Google Ads, y confirma la mejor coincidencia con
`AskUserQuestion`. No la llames para casos obvios como United States / inglés.

## Paso 3: Obtener keywords + información de la SERP (según el algoritmo elegido)

`include_serp_info: true` no es negociable en **ningún** algoritmo: sin él,
`serp_info` es `null` y **nada** coincide con el filtro `ai_overview`. El operador
`"has"` sobre `serp_item_types` es lo que conserva solo las SERP con AI Overview.
`limit` tiene un máximo de 1000; pagina con `offset` si `total_count` lo supera y el
usuario quiere el long tail.

Usa la petición del algoritmo elegido en el Paso 2. **Cuidado con dos trampas:**
Suggestions y Related reciben **un solo `keyword`** (no un array `keywords`): haz un
bucle por semilla y concatena las respuestas en una sola lista JSON para el script. Y
Related anida sus campos en `keyword_data`, así que **sus filters/order_by necesitan el
prefijo `keyword_data.`** (verificado: con el prefijo equivocado no devuelve nada, sin
avisar).

**A. Keyword Ideas** (por defecto): una llamada para toda la lista de semillas (≤200):

```
path: "/v3/dataforseo_labs/google/keyword_ideas/live"
data: [ {
  "keywords": [ ...hasta 200 semillas... ],
  "location_name": "United States",          // o "location_code": 2840
  "language_code": "en",
  "closely_variants": true,                  // Paso 2: true = frase, false = amplia (API por defecto false)
  "include_serp_info": true,
  "filters": [["keyword_info.search_volume", ">", 100], "and",
              ["serp_info.serp_item_types", "has", "ai_overview"]],
  "order_by": ["keyword_info.search_volume,desc"],
  "limit": 1000
} ]
```

**B. Keyword Suggestions**: una llamada **por semilla** (items planos, mismas rutas de
campos):

```
path: "/v3/dataforseo_labs/google/keyword_suggestions/live"
data: [ {
  "keyword": "crm software",                 // UNA semilla: bucle sobre la lista
  "location_name": "United States",
  "language_code": "en",
  "exact_match": false,                      // opción del Paso 2
  "include_serp_info": true,
  "filters": [["keyword_info.search_volume", ">", 100], "and",
              ["serp_info.serp_item_types", "has", "ai_overview"]],
  "order_by": ["keyword_info.search_volume,desc"],
  "limit": 1000
} ]
```

**C. Related Keywords**: una llamada **por semilla**; los campos van anidados en
`keyword_data`, así que **toda ruta de filter/order_by lleva el prefijo
`keyword_data.`**:

```
path: "/v3/dataforseo_labs/google/related_keywords/live"
data: [ {
  "keyword": "crm software",                 // UNA semilla: bucle sobre la lista
  "location_name": "United States",
  "language_code": "en",
  "depth": 2,                                // opción del Paso 2 (1≈8 … 4≈4680 keywords)
  "include_serp_info": true,
  "filters": [["keyword_data.keyword_info.search_volume", ">", 100], "and",
              ["keyword_data.serp_info.serp_item_types", "has", "ai_overview"]],
  "order_by": ["keyword_data.keyword_info.search_volume,desc"],
  "limit": 1000
} ]
```

El script lee los tres formatos (desenvuelve `keyword_data` automáticamente), así que
incluso puedes mezclar respuestas de distintos algoritmos en la misma lista de entrada.

**Deja `noAiMode` sin definir (por defecto `false`); no lo actives por defecto.** La
respuesta `.ai` por defecto ya trae todos los campos que extrae este skill
(`keyword_info.search_volume/.cpc/.competition/.competition_level/.monthly_searches/`
`.search_volume_trend`, `keyword_properties.keyword_difficulty`,
`search_intent_info.main_intent` y `serp_info.serp_item_types/.check_url/`
`.last_updated_time`, todos confirmados en el subconjunto `.ai`). `noAiMode: true`
solo devuelve el esquema completo (campos extra que el skill descarta) y puede
aumentar mucho el tamaño de la respuesta (y del contexto). Ponlo en `true` **solo**
si alguna vez falta realmente en una respuesta real un campo que el skill necesita;
si no, nunca.

Guarda exactamente lo que devolvió la herramienta en un archivo JSON (p. ej.
`response.json`). **Pásalo tal cual: no lo edites a mano, no cambies claves ni
transcribas los historiales mensuales extensos.** Si hay varios lotes, reúne los
objetos devueltos en una sola lista JSON `[ {...}, {...} ]` y guárdala: el script
aplana y deduplica una lista de respuestas por lote.

## Paso 4: Construir la hoja (extracción en código)

No analices la respuesta a mano: trae un historial mensual, pujas, estadísticas de
backlinks y más por cada keyword. Deja que el script haga el trabajo determinista para
no gastar tokens volviendo a teclear números:

```bash
py scripts/build_report.py \
  --input response.json \
  --out ai_overview_keywords_[YYYYMMDD].csv \
  --location "United States" \
  --language English
```

El script conserva solo los campos necesarios, **descarta cualquier fila cuyo
`serp_item_types` no contenga `ai_overview`** (una red de seguridad por si algún lote
vino sin filtrar), deduplica por keyword (conservando la instancia con más volumen),
ordena por volumen de búsqueda descendente, pasa el historial mensual a columnas y
escribe el CSV. Imprime un resumen compacto (cantidad conservada, keywords
principales): léelo; no hace falta reabrir el archivo ni releer la respuesta.

**Opcional: filtro de relevancia.** Si el usuario quiere la lista centrada en el tema
de las semillas (recomendado cuando las primeras filas crudas están dominadas por
términos amplios de categoría), añade:

```bash
  --relevance on --seeds "crm software,sales crm,crm for small business"
```

Pasa **las mismas frases semilla** usadas en el Paso 3. El script conserva entonces
solo las keywords que comparten la(s) palabra(s) temática(s) recurrente(s) de las
semillas e informa la(s) palabra(s) del tema y cuántas descartó. Las palabras del tema
ignoran las tildes ("médico" = "medico") y omiten las palabras funcionales del inglés,
el español y el portugués ("de", "la", "para", "do", …), así que un "de" compartido
por dos semillas en español ya no deja pasar cualquier idea del tipo "x de y"
(corregido el 16/12/2026). Esta es la solución al problema de "la fila de mayor volumen
es basura fuera de tema": el filtro de AI Overview por sí solo no sabe nada de
relevancia. Mantenlo **desactivado por defecto**; actívalo solo cuando el usuario pida
una lista enfocada o las semillas compartan un tema evidente. Recuerda la advertencia
del Paso 2: un sinónimo relevante sin tokens en común (p. ej.
`customer relationship management software` frente a un tema `crm`) se descartará;
así que, ante la duda, ejecútalo una vez sin el filtro y ofrece la versión filtrada.

La salida es siempre un **CSV**: pasa una ruta `--out` que termine en `.csv`. Guárdalo
en la carpeta que elija el usuario (por defecto: la carpeta del proyecto actual). Si
más adelante el usuario lo quiere en Excel o Google Sheets, puede importar el CSV allí;
el entregable de este skill es el CSV.

## Paso 5: Entregar el resumen

Imprime un resumen breve en el chat (mantén el archivo limpio: sin notas ni filas de
conclusiones en la hoja):

```
─────────────────────────────────────────────
KEYWORDS CON AI OVERVIEW DE GOOGLE — [ubicación] / [idioma]
[fecha_de_ejecución]
─────────────────────────────────────────────
Semillas:               [seed_count]
Activan AI Overview:    [output_count]   (volumen de búsqueda > [min_volume][; indica el tope si se alcanzó])
Filtro de relevancia:   [off | on — tema: [palabras]; descartadas N fuera de tema]

PRINCIPALES OPORTUNIDADES (por Volumen de búsqueda)
  #   Palabra clave                           Volumen    Dif. Intención
  ────────────────────────────────────────────────────────────────────
  1.  [keyword, truncada a ~38 caracteres]    [ 12,100]  [62] [commercial]
  ...  (hasta 10)

Archivo: [ruta]

Datos obtenidos con DataForSEO
─────────────────────────────────────────────
```

Mantén las columnas alineadas: **trunca la keyword a ~38 caracteres** (añade `...`) y
**alinea el volumen a la derecha** para que las keywords largas no desplacen los
números. Formatea los números con separador de miles en el *resumen* (p. ej.
`12,100`); deja el *archivo* numérico (p. ej. `12100`) para que se pueda ordenar y
filtrar bien en una hoja de cálculo. El script ya imprime un top 10 alineado
exactamente en este formato: puedes tomarlo directamente de ahí.

**Dos cosas que hay que señalar con honestidad cuando apliquen:**
- **Tope de filas.** Si la ejecución alcanzó el límite de 1.000 filas (`total_count`
  era mayor), dilo: existen más keywords con AI Overview por debajo del corte. Ofrece
  paginar el long tail (`offset`) o subir el volumen mínimo.
- **Ruido de categoría (si el filtro de relevancia estaba desactivado).** Si las
  primeras filas están dominadas por términos fuera de tema (p. ej. las semillas eran
  de CRM pero la primera fila es `black friday sales`), señálalo y ofrece volver a
  ejecutar con `--relevance on` para obtener una lista enfocada y pertinente.

---

## Manejo de errores

| Situación | Acción |
|-----------|--------|
| No hay herramienta `api_request` (p. ej. solo la herramienta tipada de keyword ideas) | Detente: el skill solo funciona con `api_request`. No recurras a la herramienta tipada (no puede devolver `serp_info` y descarta en silencio el filtro de AI Overview). Pide al usuario que conecte el MCP `api_request` de DataForSEO y vuelve a intentarlo. |
| Error 401 / de credenciales de DataForSEO | Detente. Pide al usuario que autentique el MCP de DataForSEO y vuelve a intentarlo. |
| Lista de semillas vacía tras el Paso 1 | Detente. No llames a la API. Pide una lista de semillas real. |
| La ubicación / el idioma no se resuelve | Busca valores válidos con `api_request` (locations_and_languages), presenta opciones y confirma antes de gastar créditos. |
| > 200 semillas | Divide en lotes de ≤200 por petición; guarda las respuestas de los lotes como una sola lista JSON para el script. |
| `total_count` ≫ 1000 y el usuario quiere el long tail | Pagina con `offset` (0, 1000, …) hasta lo que necesite; concatena las respuestas. |
| Se devolvieron cero filas | Es legítimo: este conjunto de semillas / mercado puede no tener keywords con AI Overview por encima del umbral. Dilo; sugiere bajar el volumen mínimo o ampliar las semillas. Nunca inventes filas. |
| A una keyword le falta un campo (p. ej. sin `keyword_difficulty`) | Conserva la fila y deja esa celda vacía; nunca estimes. |

---

## Archivos de referencia

- `references/endpoints.md`: los tres algoritmos comparados, la petición exacta de
  cada uno (vía `api_request`), la ruta JSON de cada campo extraído (incluido el
  prefijo `keyword_data.` de Related), el requisito de información de la SERP y por qué
  nunca debe usarse la herramienta MCP tipada. Léelo antes de la primera consulta.
