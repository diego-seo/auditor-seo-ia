# Endpoints de DataForSEO: investigación de keywords + información de la SERP

Este skill llama a **uno de tres** endpoints de investigación de keywords de
DataForSEO (el usuario elige en el Paso 2), siempre a través de la herramienta MCP
genérica **`api_request`** (el proxy REST autenticado). El nombre de la herramienta en
tu sesión lleva como prefijo el id del MCP, p. ej. `mcp__<id>__api_request`.

## Los tres algoritmos: diferencias principales

| | Keyword Ideas | Keyword Suggestions | Related Keywords |
|---|---|---|---|
| Ruta | `.../keyword_ideas/live` | `.../keyword_suggestions/live` | `.../related_keywords/live` |
| Algoritmo | expansión por categoría | texto completo: ideas que **contienen** la semilla | grafo de "Búsquedas relacionadas" de Google |
| Entrada de semillas | **array** (≤200) | **un** `keyword` | **un** `keyword` |
| Ajuste de alcance | `closely_variants` (frase/amplia) | `exact_match` | `depth` 1–4 |
| `include_serp_info` | ✅ | ✅ | ✅ |
| Forma del item | campos en la raíz del item | campos en la raíz del item | campos anidados en **`keyword_data`** |
| Ruta de filtro | `keyword_info.…` / `serp_info.…` | igual | **`keyword_data.`**`keyword_info.…` / `keyword_data.serp_info.…` |

Los tres se verificaron en vivo: con `include_serp_info: true` devuelven `serp_info`, y
el filtro `serp_item_types has ai_overview` filtra de verdad (Related solo con el
prefijo `keyword_data.`; con el prefijo equivocado no devuelve nada, sin avisar).
Suggestions y Related reciben una sola semilla, así que haz un bucle por semilla y
concatena las respuestas. `build_report.py` lee los tres formatos (desenvuelve
`keyword_data`).

---

## Por qué `api_request` y no la herramienta tipada

Existen dos formas de MCP de DataForSEO:

| Herramienta MCP | ¿Devuelve `serp_info`? | ¿Sirve aquí? |
|-----------------|------------------------|--------------|
| `api_request` (proxy REST: `method` + `path` + `data`) | **Sí**, cuando el cuerpo define `include_serp_info: true` | **Sí: usa esta.** |
| `dataforseo_labs_google_keyword_ideas` (tipada) | **No**: no hay bloque `serp_info`, e *ignora en silencio* un filtro `serp_info.*` | **No.** |

La herramienta tipada no tiene parámetro `include_serp_info`. Peor aún, enviarle un
filtro `["serp_info.serp_item_types","has","ai_overview"]` **no** da error: devuelve
keywords normales sin ningún `serp_info`, así que obtendrías una lista que nunca se
comprobó realmente para AI Overview. Usa siempre `api_request` para este skill.

---

## A. Keyword Ideas (live): por defecto

**REST:** `POST https://api.dataforseo.com/v3/dataforseo_labs/google/keyword_ideas/live`

Devuelve ideas de keywords relevantes para las categorías de producto/servicio de las
keywords semilla, cada una con volumen de búsqueda, CPC, competencia, un historial de
12 meses, dificultad de keyword, intención de búsqueda y, con
`include_serp_info: true`, una captura `serp_info` con los tipos de elementos de la
SERP presentes (incluido `ai_overview`).

### El cuerpo exacto de la petición

`api_request` recibe `method`, `path` y `data` (una **lista con un objeto de tarea**):

```json
{
  "method": "POST",
  "path": "/v3/dataforseo_labs/google/keyword_ideas/live",
  "data": [
    {
      "keywords": ["crm software", "sales crm", "crm for small business"],
      "location_name": "United States",
      "language_code": "en",
      "include_serp_info": true,
      "filters": [
        ["keyword_info.search_volume", ">", 100],
        "and",
        ["serp_info.serp_item_types", "has", "ai_overview"]
      ],
      "order_by": ["keyword_info.search_volume,desc"],
      "limit": 1000
    }
  ]
}
```

### Parámetros de la petición

| Parámetro | Obligatorio | Notas |
|-----------|-------------|-------|
| `keywords` | sí | Array de cadenas semilla. **Máximo 200 semillas por petición**: por encima, en lotes. |
| `language_code` | sí | p. ej. `en`, `es`, `de`. |
| `location_name` | uno de nombre/código | Solo país, p. ej. `"United States"`. |
| `location_code` | uno de nombre/código | Numérico, p. ej. `2840` = Estados Unidos. Este o `location_name`. |
| `closely_variants` | recomendado | Modo de búsqueda. `true` = **concordancia de frase** (ideas que contienen la frase semilla: enfocadas/pertinentes); `false` = **concordancia amplia** (ideas de categoría más amplias). **Valor por defecto de la API: `false`**; defínelo en `true` explícitamente para una lista enfocada. Es la principal palanca de relevancia; pregúntala al usuario en el Paso 2. |
| `ignore_synonyms` | opcional | `true` devuelve solo keywords principales, excluyendo variantes muy similares. Una palanca extra de deduplicación; déjalo sin definir salvo que el usuario quiera una lista más ajustada y sin sinónimos. |
| `include_serp_info` | **sí para este skill** | `true`: sin él, `serp_info` es `null` y el filtro `ai_overview` no coincide con nada. |
| `filters` | sí aquí | `search_volume > <mín>` **Y** `serp_item_types has ai_overview`. Máximo 8 condiciones de filtro. El operador `"has"` comprueba la pertenencia al array `serp_item_types`. |
| `order_by` | recomendado | `["keyword_info.search_volume,desc"]`: las mayores oportunidades primero. |
| `limit` | recomendado | **Máximo 1000** por petición. Pagina el resto con `offset` (0, 1000, 2000, …) si hace falta. |
| `offset` | no | Salta los primeros N resultados: para paginar más allá de `limit`. |

### Respuesta: dónde están los datos

`api_request` devuelve el resultado de la tarea con un array **`items`** en la raíz
(también puede llegar como el sobre completo `tasks[0].result[0].items`; el script lee
ambos). `total_count` es cuántas ideas coincidieron con los filtros en total. Para cada
item, los campos que extrae este skill:

> **`noAiMode`: déjalo desactivado (por defecto `false`).** `api_request` usa por
> defecto la respuesta `.ai`, y ese subconjunto optimizado para IA ya contiene **todos
> los campos de la tabla de abajo** (verificado con respuestas reales de
> `keyword_ideas/live`). Definir `noAiMode: true` devuelve el esquema completo (campos
> extra que el skill descarta) y puede aumentar bastante el tamaño de la respuesta y
> del contexto. Define `noAiMode: true` solo si alguna vez falta en una respuesta `.ai`
> real un campo concreto que el skill necesita; si no, nunca.

| Columna de salida | Ruta JSON (por item) |
|-------------------|----------------------|
| Palabra clave | `keyword` |
| Volumen de búsqueda | `keyword_info.search_volume` |
| CPC | `keyword_info.cpc` |
| Competencia | `keyword_info.competition_level`  (LOW / MEDIUM / HIGH) |
| Índice de competencia | `keyword_info.competition`  (0–1) |
| Tendencia mensual/trimestral/anual % | `keyword_info.search_volume_trend.{monthly,quarterly,yearly}` |
| Historial mensual (`Vol. AAAA-MM`) | `keyword_info.monthly_searches` |
| Dificultad | `keyword_properties.keyword_difficulty` |
| Intención | `search_intent_info.main_intent` |
| Elementos de la SERP | `serp_info.serp_item_types`  (array, unido con `, `) |
| URL de la SERP | `serp_info.check_url` |
| Última actualización SERP | `serp_info.last_updated_time` |

Fíjate en la peculiaridad de formato que el script ya resuelve: a través del proxy
MCP, `monthly_searches` llega como un **dict** `{"2026-06": 480, …}`; la API REST
cruda lo devuelve como una **lista** de `{year, month, search_volume}`. Ambos se
normalizan a columnas mensuales, la más reciente primero.

Item de ejemplo (recortado a los campos extraídos):

```json
{
  "keyword": "customer feedback survey",
  "keyword_info": {
    "search_volume": 301000, "cpc": 65.58,
    "competition": 0.12, "competition_level": "LOW",
    "search_volume_trend": { "monthly": -45, "quarterly": -63, "yearly": -100 },
    "monthly_searches": { "2026-06": 480, "2026-05": 880 }
  },
  "keyword_properties": { "keyword_difficulty": 28 },
  "search_intent_info": { "main_intent": "informational" },
  "serp_info": {
    "serp_item_types": ["ai_overview", "organic", "images", "people_also_ask"],
    "check_url": "https://www.google.com/search?q=customer%20feedback%20survey&...",
    "last_updated_time": "2026-05-14 18:25:48 +00:00"
  }
}
```

`build_report.py` hace esta extracción en código: guarda la respuesta y ejecuta el
script (`py scripts/build_report.py ...`); no elijas campos a mano.

---

## B. Keyword Suggestions (live)

**REST:** `POST https://api.dataforseo.com/v3/dataforseo_labs/google/keyword_suggestions/live`

Expansión de texto completo: devuelve keywords long tail que **contienen** la frase
semilla (las palabras pueden aparecer en cualquier orden, con palabras extra antes,
después o en medio). Es el algoritmo más pertinente por construcción: verificado en
vivo, las semillas de CRM devolvieron solo variantes `crm … software`, sin ruido de
otras categorías.

- Recibe un **único** `keyword` (cadena), no un array → **bucle por semilla**.
- La forma del item es **plana**, idéntica a Keyword Ideas: `keyword`, `keyword_info`,
  `keyword_properties`, `search_intent_info`, `serp_info` en la raíz del item. Mismas
  rutas de campos, mismos filtros (`keyword_info.…`, `serp_info.…`).
- Ajuste de alcance: `exact_match` (bool, por defecto `false`). También admite
  `ignore_synonyms`.
- `include_serp_info: true` obligatorio (igual que en todos).

```json
{ "method": "POST", "path": "/v3/dataforseo_labs/google/keyword_suggestions/live",
  "data": [ {
    "keyword": "crm software",
    "location_name": "United States", "language_code": "en",
    "exact_match": false,
    "include_serp_info": true,
    "filters": [["keyword_info.search_volume", ">", 100], "and",
                ["serp_info.serp_item_types", "has", "ai_overview"]],
    "order_by": ["keyword_info.search_volume,desc"], "limit": 1000
  } ] }
```

---

## C. Related Keywords (live)

**REST:** `POST https://api.dataforseo.com/v3/dataforseo_labs/google/related_keywords/live`

Recorre en profundidad el elemento "Búsquedas relacionadas" de Google a partir de la
semilla. Útil para descubrir el vecindario semántico que el propio Google muestra.

- Recibe un **único** `keyword` → **bucle por semilla**. `location`/`language`
  obligatorios.
- Ajuste de alcance: `depth` 1–4 (por defecto `2`). Rendimiento máximo por nivel:
  1≈8, 2≈72, 3≈584, 4≈4680.
- **La forma del item es anidada:** cada item es `{ "keyword_data": { keyword,
  keyword_info, keyword_properties, serp_info, search_intent_info … },
  "related_keywords": [...], "depth": N }`. Los campos que necesita este skill están
  dentro de **`keyword_data`**.
- **Los filtros y `order_by` deben usar el prefijo `keyword_data.`**, p. ej.
  `keyword_data.keyword_info.search_volume`, `keyword_data.serp_info.serp_item_types`.
  Verificado: con el prefijo, el filtro `ai_overview` funciona; sin él, no devuelve
  nada.
- `build_report.py` desenvuelve `keyword_data` automáticamente, así que las columnas
  de salida son idénticas a las de los otros algoritmos.

```json
{ "method": "POST", "path": "/v3/dataforseo_labs/google/related_keywords/live",
  "data": [ {
    "keyword": "crm software",
    "location_name": "United States", "language_code": "en",
    "depth": 2,
    "include_serp_info": true,
    "filters": [["keyword_data.keyword_info.search_volume", ">", 100], "and",
                ["keyword_data.serp_info.serp_item_types", "has", "ai_overview"]],
    "order_by": ["keyword_data.keyword_info.search_volume,desc"], "limit": 1000
  } ] }
```

---

## Utilidad: ubicaciones e idiomas (opcional)

Solo cuando una ubicación o un idioma sea ambiguo o no estés seguro de que esté
soportado, búscalo antes de gastar créditos, con el mismo proxy:

```
mcp__<id>__api_request
  method: "GET"
  path:   "/v3/dataforseo_labs/locations_and_languages"
```

Confirma la coincidencia con el usuario (`AskUserQuestion`) antes de la llamada de pago
a Keyword Ideas. No hace falta llamarla para casos obvios como United States / inglés.

---

## Sin alternativa: `api_request` es obligatorio

Este skill **no tiene vía alternativa**. Si no hay conectado un MCP de DataForSEO del
tipo `api_request`, detente y pide al usuario que lo conecte (ver SKILL.md → Requisitos
previos). No intentes reproducir la detección de AI Overview con las herramientas
tipadas: la tipada `dataforseo_labs_google_keyword_ideas` no puede devolver
`serp_info` e ignora en silencio el filtro `serp_info`, así que cualquier resultado
obtenido así no sería fiable.
