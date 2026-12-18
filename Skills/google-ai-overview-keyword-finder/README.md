# Buscador de keywords con AI Overview de Google

Toma una lista de keywords semilla, las expande en ideas de keywords relacionadas y
devuelve un CSV con **solo las keywords cuya SERP de Google en vivo muestra un AI
Overview**, ordenado por volumen de búsqueda, con la mayor oportunidad primero.

---

## Qué hace

Lee keywords semilla (pegadas o desde un `.txt`/`.csv`/`.xlsx`/Google Sheet), las
envía al endpoint **Google Keyword Ideas de DataForSEO Labs** con
`include_serp_info: true`, filtra del lado del servidor para conservar solo las ideas
cuya SERP contiene `ai_overview`, y luego extrae los campos útiles, deduplica, ordena
por volumen de búsqueda en Google y escribe un CSV limpio. Todo el trabajo pesado
(extracción, filtrado, deduplicación, orden, paso del historial mensual a columnas)
ocurre en un script, no en el contexto del modelo.

**Salida por ejecución:**

| Salida | Qué es |
|--------|--------|
| `ai_overview_keywords_[YYYYMMDD].csv` | Una fila por keyword cuya SERP contiene un `ai_overview`. Columnas: `Palabra clave, Volumen de búsqueda, Dificultad, Intención, CPC, Competencia, Elementos de la SERP, URL de la SERP`, luego señales extra (`Índice de competencia`, `Tendencia mensual/trimestral/anual %`, `Última actualización SERP`) y el historial mensual de volumen de búsqueda (`Vol. AAAA-MM`, el mes más reciente primero). **Ordenado por Volumen de búsqueda, de mayor a menor.** |
| Resumen en el chat | Cantidad de semillas, total de ideas de keywords devueltas, cuántas activan un AI Overview, las principales oportunidades por volumen y la nota `Datos obtenidos con DataForSEO`, impreso en el chat, no escrito en el archivo. |

El CSV queda como un **archivo de datos limpio**: sin marcas, sin notas, sin filas de
conclusiones. Toda la narrativa va en el resumen del chat.

---

## Requisitos previos: el MCP `api_request` (obligatorio)

**Este skill funciona solo con la herramienta MCP `api_request` de DataForSEO**: el
proxy REST autenticado genérico (ruta + cuerpo JSON, la autenticación la gestiona el
MCP). Es la única herramienta que puede enviar `include_serp_info: true`, y
`serp_info` es lo que revela si una keyword activa un AI Overview.

- La herramienta MCP tipada `dataforseo_labs_google_keyword_ideas` **no sirve**: no
  puede devolver `serp_info` e *ignora en silencio* el filtro de AI Overview, así que
  produciría una lista que nunca se comprobó realmente. El skill se niega a usarla.
- Si no hay ninguna herramienta `api_request` conectada, el skill se detiene y te pide
  conectarla. No hay vía alternativa.
- Un error 401 → conecta / vuelve a autenticar el MCP de DataForSEO y reintenta.

Sin paquetes de Python extra: el CSV se escribe solo con la biblioteca estándar. El
script se ejecuta con `py scripts/build_report.py ...`.

---

## Ejecútalo dentro de una carpeta de proyecto de Claude Code

Ejecuta este skill desde una **carpeta de proyecto** (la fuente de entrada y la
ubicación de salida por defecto) en vez de un directorio cualquiera. Por qué importa:

1. **Entrada desde archivo.** Si tu lista de semillas está en un `.txt`/`.csv`/`.xlsx`,
   el skill la lee directamente de la carpeta del proyecto, sin copiar y pegar.
2. **Reproducibilidad.** Misma carpeta → nombres coherentes
   `ai_overview_keywords_[fecha].csv`, así las ejecuciones sucesivas quedan una al
   lado de otra y se pueden comparar.
3. **Sin mezclar clientes.** Una carpeta por cuenta evita que las hojas de AI Overview
   de distintos clientes se mezclen.

Si no eliges carpeta, el CSV se escribe en la raíz de la carpeta del proyecto actual.

---

## Cómo activarlo

Di algo como:

- *"¿Cuáles de estas keywords activan un AI Overview de Google?"*
- *"Encuentra keywords con AI Overview a partir de estas semillas"*
- *"Expande estas semillas y dime cuáles muestran un AI Overview"*
- *"¿Dónde muestra Google un AI Overview para mis keywords de CRM?"*
- *"Oportunidades de keywords en AI Overview para el mercado de México"*

El skill pregunta por los datos que falten y confirma mercado e idioma **antes de
gastar créditos de la API**.

---

## Entradas

| Entrada | Por defecto | Notas |
|---------|-------------|-------|
| Keywords semilla | — | Obligatorio. Pegadas (una por línea / separadas por comas) o una ruta de archivo (`.txt`/`.csv`/`.xlsx`/Google Sheet). |
| Algoritmo de investigación | Keyword Ideas | **Keyword Ideas** (expansión amplia por categoría, muchas semillas a la vez), **Keyword Suggestions** (long tail que contiene la semilla, el más enfocado) o **Related Keywords** (el grafo de "búsquedas relacionadas" de Google, `depth` 1–4). Todos detectan AI Overview de la misma forma. |
| Ubicación | United States | Solo país. Se envía como `location_name` (p. ej. `"United States"`) o `location_code` (p. ej. `2840`). |
| Idioma | Inglés (`en`) | p. ej. inglés → `en`, español → `es`. |
| Opción del algoritmo | frase / off / depth 2 | Keyword Ideas → `closely_variants` (frase vs. amplia, por defecto frase); Suggestions → `exact_match` (por defecto off); Related → `depth` (por defecto 2). |
| Volumen de búsqueda mínimo | 100 | El umbral `search_volume >` (coincide con la petición de referencia). Súbelo solo si quieres términos de mayor demanda. |
| Filtro de relevancia | off | Opcional. `on` conserva solo las keywords que comparten la(s) palabra(s) temática(s) recurrente(s) de las semillas, recortando el ruido de categoría amplia que devuelve Keyword Ideas. Heurística por coincidencia de tokens: puede descartar un sinónimo que no comparta ninguna palabra con las semillas. |
| Carpeta de salida | carpeta del proyecto actual | Dónde se guarda el CSV. |

---

## Cómo funciona

1. **Leer semillas** (sin API): pegadas o desde archivo; quita espacios, elimina
   vacíos y duplicados exactos.
2. **Confirmar** algoritmo, mercado, idioma y volumen mínimo: un mercado equivocado
   cambia en silencio todos los resultados, así que se confirma antes de cualquier
   llamada de pago.
3. **Consultar**: vía `api_request` al endpoint elegido con `include_serp_info: true`,
   filtrando `search_volume > mín` **Y** `serp_item_types has ai_overview`, ordenado
   por volumen, `limit` 1000. Keyword Ideas toma toda la lista de semillas en una
   llamada; Suggestions y Related toman una semilla cada una (en bucle y luego
   concatenadas).
4. **Construir**: guarda la(s) respuesta(s) cruda(s) en JSON y ejecuta
   `py scripts/build_report.py`, que extrae los campos necesarios (desenvolviendo el
   `keyword_data` de Related), descarta cualquier fila sin `ai_overview` (una red de
   seguridad), deduplica por keyword, ordena por volumen, pasa el historial mensual a
   columnas y escribe el CSV. Opcionalmente aplica el **filtro de relevancia**
   (`--relevance on --seeds "..."`) para recortar términos fuera de tema.
5. **Entregar**: el CSV ordenado + un resumen en lenguaje claro en el chat.

La marca de AI Overview viene directamente de la captura de SERP en caché de
DataForSEO (`serp_info.serp_item_types`): no hay peticiones de SERP en vivo por
keyword.

---

## Endpoints de DataForSEO usados (vía `api_request`)

Uno de tres, según lo que elija el usuario en el Paso 2, todos con
`include_serp_info: true`:

| Endpoint | Propósito |
|----------|-----------|
| `POST /v3/dataforseo_labs/google/keyword_ideas/live` | Expansión amplia por categoría; **array** de semillas (≤200) |
| `POST /v3/dataforseo_labs/google/keyword_suggestions/live` | Long tail que contiene la semilla; **una semilla por llamada** |
| `POST /v3/dataforseo_labs/google/related_keywords/live` | Grafo de "búsquedas relacionadas" de Google, `depth` 1–4; **una semilla por llamada**, campos anidados en `keyword_data` |
| `GET /v3/dataforseo_labs/locations_and_languages` *(opcional)* | Validar un mercado/idioma ambiguo antes de gastar créditos |

Los cuerpos exactos de las peticiones y la ruta JSON de cada campo extraído (incluido
el prefijo `keyword_data.` de Related) están en `references/endpoints.md`.

---

## Archivos

```
google-ai-overview-keyword-finder/
├── SKILL.md               — instrucciones del skill (las lee Claude Code)
├── README.md              — este archivo
├── references/
│   └── endpoints.md       — la petición exacta + rutas de los campos extraídos
└── scripts/
    └── build_report.py    — extracción, filtro ai_overview, deduplicación, orden, CSV
```
