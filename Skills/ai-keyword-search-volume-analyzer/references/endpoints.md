# Endpoint de DataForSEO — AI Keyword Search Volume

Este skill usa **un** endpoint de DataForSEO (más una utilidad para validar ubicación e
idioma). Cada nombre de herramienta lleva como prefijo el id del MCP de DataForSEO en tu
sesión, p. ej. `mcp__<id>__ai_optimization_keyword_data_search_volume`.

---

## Principal — AI Keyword Search Volume

**Herramienta MCP:** `ai_optimization_keyword_data_search_volume`
**Equivalente REST:** `POST https://api.dataforseo.com/v3/ai_optimization/ai_keyword_data/keywords_search_volume/live`

Qué devuelve: para cada keyword, su uso estimado dentro de asistentes de IA / LLMs
(`ai_search_volume`) y un histórico mes a mes (`ai_monthly_searches`).

Llámalo a través del MCP de DataForSEO conectado que lo ofrezca. **No fijes en el código
el nombre de la herramienta ni el prefijo del servidor, y no dependas de la etiqueta local
del conector**: identifica el MCP por la forma de sus herramientas. Puede haber más de un
MCP de DFS conectado, con una de dos formas (ver SKILL.md, Paso 3a):

- **MCP proxy genérico — preferido.** Una herramienta `api_request` que llama a cualquier
  ruta de DataForSEO. Llamada: `method: "POST"`,
  `path: "/v3/ai_optimization/ai_keyword_data/keywords_search_volume/live"`,
  `data: [ { "language_code", "location_name", "keywords": [...] } ]`
  (el cuerpo es el array que se muestra más abajo). También incluye los ayudantes
  `docs_search` / `docs_index` para consultar los parámetros de cualquier endpoint. Úsalo
  siempre que esté conectado.
- **MCP de endpoints con nombre — alternativa.** Una herramienta dedicada
  `ai_optimization_keyword_data_search_volume` (parámetros `keywords`, `language_code`,
  `location_name`). Úsala solo cuando no haya un proxy conectado.

Ambos consultan el mismo endpoint y devuelven los mismos datos. Después, guarda la
respuesta en un archivo y deja que `scripts/build_report.py` extraiga los campos: no
transcribas la respuesta a mano. El script ya tolera ambos formatos de salida (el
envoltorio en bruto `tasks[].result[].items` que devuelve el proxy, y una lista aplanada),
así que funciona sea cual sea la variante que devolvió los datos.

### Parámetros de la solicitud

| Parámetro | Obligatorio | Notas |
|-----------|-------------|-------|
| `keywords` | sí | Array de cadenas de keywords. **Máximo 1000 por solicitud**: por encima, divide en lotes. |
| `language_code` | sí | p. ej. `en`, `es`, `de`. |
| `location_name` | no (por defecto `United States`) | Nombre completo de la ubicación, p. ej. `United States`, `Spain`, `Mexico`. |

Ejemplo de llamada MCP:

```
keywords:      ["iphone", "seo"]
language_code: "en"
location_name: "United States"
```

Cuerpo REST equivalente:

```json
[
  { "language_code": "en", "location_code": 2840, "keywords": ["iphone", "seo"] }
]
```

(La herramienta MCP acepta `location_name`; la API REST también acepta `location_code`,
p. ej. `2840` = Estados Unidos. Usa `location_name` con la herramienta MCP.)

### Respuesta — dónde están los datos

Los registros por keyword están en **`tasks[0].result[0].items`**. La herramienta MCP
puede entregarte directamente el objeto ya parseado; en ese caso, busca el array `items`.
Para cada item, lee exactamente:

| Campo | → Salida |
|-------|----------|
| `keyword` | Columna `Keyword` |
| `ai_search_volume` | Columna `Volumen IA` (volumen de búsqueda en IA actual) |
| `ai_monthly_searches[]` | Columnas de tendencia mensual: cada entrada es `{ year, month, ai_search_volume }` |

Ejemplo de item:

```json
{
  "keyword": "seo",
  "ai_search_volume": 13881,
  "ai_monthly_searches": [
    { "year": 2026, "month": 7, "ai_search_volume": 13881 },
    { "year": 2026, "month": 6, "ai_search_volume": 13560 },
    { "year": 2026, "month": 5, "ai_search_volume": 14628 }
  ]
}
```

`build_report.py` hace esta extracción en código: de la respuesta guardada conserva solo
`keyword`, `ai_search_volume` y `ai_monthly_searches` (los demás campos, como
`search_partners`, `location_code`, `language_code`, …, se descartan), y luego convierte
cada entrada de `ai_monthly_searches` en una columna con el encabezado
`Volumen IA <año>-<mes>` (p. ej. `Volumen IA 2026-7`), unificadas entre todas las keywords
y ordenadas del mes más reciente al más antiguo. No necesitas elegir campos tú mismo; solo
guarda la respuesta y ejecuta el script.

---

## Utilidad — ubicaciones e idiomas (opcional)

**Herramienta MCP:** `ai_opt_kw_data_loc_and_lang` (sin argumentos)

Devuelve las ubicaciones e idiomas válidos para el endpoint AI Keyword Data. Llámala solo
cuando la ubicación o el idioma del usuario sean ambiguos o no estés seguro de que estén
soportados; confirma la coincidencia antes de gastar créditos. No hace falta llamarla en
casos obvios como `United States` / inglés.
