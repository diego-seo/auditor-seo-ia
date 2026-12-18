# Analizador de volumen de búsqueda de keywords en IA

Envía una lista de keywords a la **API AI Keyword Search Volume de DataForSEO** y convierte
el resultado en una **lista priorizada de oportunidades**: keywords ordenadas por cuánto se
buscan dentro de asistentes de IA (LLMs), de mayor a menor, con el histórico mensual de
búsquedas en IA de cada keyword repartido en columnas de tendencia.

Aquí "Volumen IA" es **demanda de búsqueda en IA/LLMs** (una señal de GEO / visibilidad en
IA), *no* volumen de búsqueda de Google Ads: es otra métrica, con otro endpoint.

---

## Qué hace

```
Leer keywords (pegadas / .txt / .csv / .xlsx)
   → confirmar ubicación + idioma
   → lotes (≤1000/solicitud) → API AI Keyword Search Volume de DataForSEO
   → extraer keyword, ai_search_volume, ai_monthly_searches   (en código)
   → ordenar por Volumen IA DESC, pivotar los meses en columnas
   → escribir CSV + resumen en el chat
```

**La extracción se hace en código.** La respuesta de DataForSEO es extensa (un histórico
mensual más campos de servicio por keyword). En vez de volver a leerla o armar la tabla a
mano, el skill guarda la respuesta de la herramienta MCP en un archivo y deja que
`scripts/build_report.py` conserve solo los tres campos que necesita, descarte el resto,
pivote, ordene y escriba el CSV; así el modelo no gasta tokens transcribiendo números y
solo vuelve un resumen corto.

**Salida por ejecución:**

| Salida | Qué es |
|--------|--------|
| `ai_search_volume_[YYYYMMDD].csv` | `Keyword, Ubicación, Idioma, Volumen IA`, y luego una columna por mes (`Volumen IA 2026-7`, `Volumen IA 2026-6`, …), el más reciente primero. Ordenado por Volumen IA, de mayor a menor. |
| Resumen en el chat | Cantidad de keywords, principales oportunidades, rango de meses, nota de DataForSEO. |

---

## Requisitos previos

- Un **MCP de DataForSEO** conectado y autenticado. Un 401 significa: conectar/volver a autenticar y reintentar.
- Python 3 (biblioteca estándar), ejecutado con `py`: el CSV se escribe directamente, sin paquetes extra.

**Funciona con cualquiera de las variantes del MCP de DataForSEO**: el skill identifica el
MCP por la *forma de sus herramientas* (no por el nombre local del conector) y encuentra la
herramienta en tiempo de ejecución, así que no importa qué conector tengas ni cómo esté
etiquetado. Si ambos están conectados, se prefiere el proxy genérico:

| Forma del MCP | Prioridad | Cómo lo llama el skill |
|---------------|-----------|------------------------|
| **Proxy genérico** (herramienta `api_request`) | preferido | `api_request` → `POST /v3/ai_optimization/ai_keyword_data/keywords_search_volume/live` |
| **Endpoints con nombre** (herramientas por endpoint) | alternativa | la herramienta `ai_optimization_keyword_data_search_volume` |

Ambos consultan el mismo endpoint y devuelven los mismos datos; `build_report.py` interpreta cualquiera de los dos formatos de salida.

---

## Cómo activarlo

- *"Saca el volumen de búsqueda en IA de estas keywords"*
- *"¿Cuánto se buscan estos términos en IA / ChatGPT?"*
- *"Ordena esta lista de keywords por volumen de búsqueda en IA"*
- *"¿Cuáles de estos temas tienen más búsquedas en IA?"*
- *"Volumen IA de esta lista: España, español"*

El skill pregunta el mercado y el idioma si no los indicas, y confirma una ubicación
ambigua antes de gastar créditos.

---

## Entradas

| Entrada | Por defecto | Notas |
|---------|-------------|-------|
| Keywords | — | Obligatorio. Pegadas (una por línea / separadas por comas) o una ruta `.txt`/`.csv`/`.xlsx`. |
| Ubicación | United States | Nombre completo del país (`location_name`). |
| Idioma | — | p. ej. español → `es`. |
| Salida | carpeta actual del proyecto | CSV. |

Google Sheets se lee directamente cuando hay una forma de acceder: una herramienta de
Sheets/Drive conectada, una sesión iniciada en el navegador o la exportación CSV de una hoja
compartida por enlace/pública. Solo si ninguna de esas vías llega a la hoja tendrás que
pegarla o exportarla. (La herramienta de DataForSEO nunca toca Sheets; lo que necesita
acceso es la *lectura*.)

---

## Archivos

```
ai-keyword-search-volume-analyzer/
├── SKILL.md                  — instrucciones del skill (las lee Claude Code)
├── README.md                 — este archivo
├── references/
│   └── endpoints.md          — el endpoint AI Keyword Search Volume + rutas de los campos
└── scripts/
    └── build_report.py       — extrae campos, pivota los meses en columnas, ordena y escribe el CSV
```

## El script por separado

`build_report.py` lee la respuesta guardada de DataForSEO/MCP (el envoltorio en bruto
`tasks[].result[].items`, un objeto `result`, una lista simple de items o el formato
compacto `{location, language, items}`; la extracción se hace en código) y escribe la hoja
ordenada:

```bash
py scripts/build_report.py --input response.json --out ai_search_volume.csv \
  --location "España" --language Español
```
