---
name: ai-keyword-search-volume-analyzer
description: >
  Obtiene el volumen de búsqueda en IA (AI Search Volume) de una lista de keywords
  con la API AI Keyword Search Volume de DataForSEO y devuelve una lista priorizada de
  oportunidades: keywords ordenadas por cuánto se buscan dentro de asistentes de IA
  (LLMs), de mayor a menor, con el histórico mensual de búsquedas en IA de cada keyword
  repartido en columnas de tendencia. Úsalo siempre que el usuario quiera volumen de
  búsqueda en IA / LLM para keywords: "volumen de búsqueda en IA", "saca el volumen
  de búsqueda en IA de estas keywords", "cuánto se busca en ChatGPT", "cuánto se
  buscan estos términos en IA", "volumen de keywords en IA", "demanda en LLMs de mi
  lista", "ordena estas keywords por volumen en IA", "qué temas tienen más búsquedas
  en IA", "AI SV de esta lista", o cuando entregue una lista de keywords (pegada, o un
  archivo .txt/.csv/.xlsx) y pregunte qué temas importan más para la visibilidad en
  IA/LLMs. Pide la lista, el mercado y el idioma, la envía por lotes a DataForSEO y
  luego escribe un CSV ordenado más un resumen en el chat. Esto es volumen de búsqueda
  en IA/LLMs, no volumen de búsqueda de Google Ads; para volumen/CPC clásico de Google
  usa un skill de Google Ads.
---

# Analizador de volumen de búsqueda de keywords en IA

## Qué produce este skill

| Salida | Qué es |
|--------|--------|
| `ai_search_volume_[YYYYMMDD].csv` | Una fila por keyword: `Keyword, Ubicación, Idioma, Volumen IA`, y luego una columna de tendencia por mes (`Volumen IA 2026-7`, `Volumen IA 2026-6`, …), el mes más reciente primero. **Ordenado por Volumen IA, de mayor a menor**: las primeras filas son las mayores oportunidades de búsqueda en IA. |
| Resumen en el chat | Cantidad de keywords, las principales oportunidades por Volumen IA, el rango de meses cubierto y la nota `Datos obtenidos con DataForSEO`, impreso en el chat, no en el archivo. |

**Qué significa "Volumen IA":** `ai_search_volume` es la estimación de DataForSEO de
cuántas veces se busca una keyword **dentro de asistentes de IA / LLMs** (p. ej.
herramientas tipo ChatGPT): una señal de demanda para trabajo de visibilidad en IA/GEO.
Es una métrica distinta del volumen de búsqueda de Google Ads; no mezcles las dos.

---

## El flujo de trabajo (resumen)

```
Leer keywords (pegadas / .txt / .csv / .xlsx)
   → confirmar ubicación + idioma
   → lotes (≤1000 por solicitud) → API AI Keyword Search Volume de DataForSEO
   → extraer keyword, ai_search_volume, ai_monthly_searches
   → ordenar por ai_search_volume DESC, pivotar los meses en columnas
   → escribir CSV + resumen en el chat
```

**Mantén bajo el costo de tokens haciendo la extracción en código.** La respuesta de
DataForSEO es extensa: un histórico mensual más campos de servicio por keyword. **No** la
vuelvas a leer, no elijas campos a mano ni la transcribas a una tabla. En su lugar, guarda
lo que devolvió la herramienta MCP en un archivo y deja que `scripts/build_report.py`
extraiga los tres campos que necesita, descarte el resto, pivote, ordene y escriba el
CSV. Tu único trabajo con la respuesta es pasarla al archivo una vez.

---

## Requisitos previos

- Debe haber un **MCP de DataForSEO** conectado y autenticado. Puede haber más de un MCP
  de DFS conectado: el skill encuentra la herramienta AI Keyword Search Volume por nombre
  y no por un prefijo fijo (Paso 3a), así que cualquiera de las variantes sirve. Si una
  llamada devuelve un 401 o un error de credenciales, detente y di: "Conecta y autentica
  el MCP de DataForSEO y vuelve a intentarlo." No inventes volúmenes.
- Python 3 (solo biblioteca estándar, ejecutado con `py`) genera el CSV.

---

## Reglas de interacción

Pide los datos que falten **de uno en uno** y espera la respuesta antes de seguir: un
mercado o idioma equivocado cambia en silencio todos los números, así que vale la pena
confirmar en vez de suponer. Opciones cerradas (p. ej. elegir la ubicación resuelta entre
candidatas) → usa `AskUserQuestion`. La lista de keywords y las respuestas de texto
libre → pregunta en texto normal.

Si el primer mensaje del usuario ya trae las keywords, el mercado y el idioma, no vuelvas
a preguntar: confirma que los tienes y sigue.

---

## Paso 1 — Leer las keywords

Acepta cualquiera de estas opciones, según lo que ofrezca el usuario:

- **Texto pegado**: una keyword por línea, o separadas por comas.
- **Una ruta de archivo** en la carpeta del proyecto: `.txt`, `.csv` o `.xlsx`. Léelo y
  extrae la columna de keywords (en CSV/XLSX, la columna llamada `Keyword` si existe; si
  no, la primera columna; omite la fila de encabezado y las celdas vacías).
- **Google Sheets**: léelo directamente si tienes alguna forma de acceder y pide al usuario
  que lo pegue/exporte solo como último recurso. En orden de preferencia: (1) una
  herramienta de Google Sheets / Drive conectada, si está disponible en la sesión; (2) el
  navegador, si el usuario tiene sesión iniciada en Google: abre la URL de la hoja y lee
  la columna de keywords; (3) una hoja compartida por enlace o pública: descarga su
  exportación CSV
  (`https://docs.google.com/spreadsheets/d/<ID>/export?format=csv&gid=<GID>`). Solo si
  ninguna de estas llega a la hoja (sin conector, sin navegador con sesión, enlace no
  compartido) pide al usuario que pegue las keywords o que comparta/exporte la hoja. Nota:
  lo que necesita acceso es *leer la hoja*; la herramienta de DataForSEO nunca toca Sheets.

Normaliza lo mínimo: quita espacios sobrantes, elimina líneas vacías y duplicados exactos.
Por lo demás, respeta la redacción del usuario: son las cadenas exactas que se envían a la
API. Guárdalas como `keywords` y recuerda `input_count`.

Si no queda ninguna keyword utilizable, detente y pide una lista real: nunca envíes una
solicitud vacía.

## Paso 2 — Confirmar ubicación e idioma

La API necesita una **ubicación** y un **idioma**. Pídelos (salvo que ya los hayan dado):

- **Ubicación**: un nombre completo de país/ubicación, p. ej. `United States`, `Spain`,
  `Mexico`. El parámetro de la API es `location_name` (por defecto `United States`).
- **Idioma**: resuélvelo a un `language_code`, p. ej. inglés → `en`, español → `es`.

Si no estás seguro de que una ubicación o un idioma estén soportados, llama a
`ai_opt_kw_data_loc_and_lang` (sin argumentos) para listar las ubicaciones e idiomas
válidos, y confirma la mejor coincidencia con el usuario mediante `AskUserQuestion` antes
de gastar créditos. Guarda `location_name`, `language_code` y las etiquetas legibles
`location` / `language` (estas etiquetas van en las columnas Ubicación/Idioma de la salida).

## Paso 3 — Obtener los datos con la herramienta MCP

### 3a. Encontrar la herramienta AI Keyword Search Volume (funciona con cualquiera de los MCP de DataForSEO)

Puede haber más de un MCP de DataForSEO conectado, y el prefijo del id de servidor cambia
en cada conexión, así que **no fijes un nombre de herramienta en el código ni dependas de
la etiqueta local del conector** (las elige el usuario y no son portables). Identifica el
MCP por la *forma de las herramientas* que expone. Existen dos formas y este skill
soporta ambas:

- **MCP proxy genérico — preferido.** Expone una herramienta `api_request` que puede
  llamar a cualquier ruta de DataForSEO (más ayudantes `docs_*`), en lugar de una
  herramienta por endpoint. Es la forma más nueva y potente, así que úsala siempre que
  esté conectada. Llámala como en **3b (proxy genérico)** más abajo.
- **MCP de endpoints con nombre — alternativa.** Expone una herramienta dedicada por
  endpoint: busca una herramienta cuyo nombre (después del prefijo `mcp__<server-id>__`)
  sea exactamente `ai_optimization_keyword_data_search_volume`, o que contenga tanto
  `ai_keyword_data` como `keywords_search_volume`. Úsala como en **3b (herramienta con
  nombre)** más abajo.

**Regla de selección:** si hay una herramienta proxy `api_request` conectada, úsala. Si
no, usa la herramienta de endpoint con nombre. Para comprobarlo, haz una búsqueda rápida
de herramientas con `api_request` (encuentra el proxy) y con
`ai_keyword_data keywords_search_volume` (encuentra la herramienta con nombre). Si no hay
ninguna disponible, detente y dile al usuario que ningún MCP de DataForSEO conectado
ofrece una herramienta AI Keyword Search Volume.

### 3b. Llamarla (en lotes de ≤1000 keywords)

La API acepta **hasta 1000 keywords por solicitud**. Si `keywords` tiene más de 1000,
divídelas en lotes de 1000 y haz una llamada por lote, sea cual sea la herramienta.

**Proxy genérico (`api_request`) — preferido.** Haz un POST a la ruta del endpoint con el
cuerpo de tarea de DataForSEO (ojo: `data` es un **array de objetos de tarea**):

```
<la herramienta api_request>
  method: "POST"
  path:   "/v3/ai_optimization/ai_keyword_data/keywords_search_volume/live"
  data:   [ { "language_code": "<language_code>",
             "location_name":  "<location_name>",
             "keywords":       [ ...hasta 1000 keywords... ] } ]
```

**Herramienta con nombre — alternativa (cuando no hay proxy conectado):**

```
<la herramienta encontrada>
  keywords:       [ ...hasta 1000 keywords... ]
  location_name:  "<location_name>"      # p. ej. "United States"
  language_code:  "<language_code>"      # p. ej. "en"
```

El proxy devuelve la respuesta REST en bruto (`tasks[].result[].items`); la herramienta
con nombre devuelve los mismos datos, a veces ya aplanados. En cualquier caso, guarda lo
que llegue y deja que `scripts/build_report.py` lo extraiga: maneja ambos formatos.

**Variantes de parámetros:** la mayoría de las versiones aceptan `keywords` +
`language_code` + `location_name`. Si una versión pide en cambio `location_code` (p. ej.
`2840` = Estados Unidos) o `language_name` (p. ej. `English`), proporciónalos: resuelve los
códigos con `ai_opt_kw_data_loc_and_lang` (MCP con nombre) o con una consulta
`docs_search` (proxy). Pasa solo los campos que acepte la llamada elegida.

## Paso 4 — Guardar la respuesta y generar el CSV (extracción en código)

No analices la respuesta a mano: el script de generación hace la extracción, así que no
gastas tokens transcribiendo números mensuales a una tabla.

Guarda lo que devolvió la herramienta en un archivo JSON (p. ej. `response.json`).
**Pásalo tal cual: no lo edites a mano ni cambies sus claves.** El script acepta la
respuesta en el formato que te dé la herramienta: el envoltorio en bruto con
`tasks[].result[].items`, un objeto `result` o una lista simple de items. Conserva solo
`keyword`, `ai_search_volume` y `ai_monthly_searches`, descarta todos los demás campos,
pivota los meses en columnas, ordena por Volumen IA de mayor a menor y deja al final
cualquier keyword sin volumen, con las celdas vacías.

- **Un lote:** guarda el resultado de la herramienta en `response.json`.
- **Varios lotes:** junta los items devueltos en una sola lista JSON `[ item, item, … ]`
  y guárdala: el script también lee una lista simple.

Luego ejecuta (`--location` / `--language` son las etiquetas de las columnas Ubicación /
Idioma del CSV; usa los valores legibles del Paso 2):

```bash
py scripts/build_report.py \
  --input response.json \
  --out ai_search_volume_[YYYYMMDD].csv \
  --location "<location>" \
  --language "<language>"
```

El script imprime un resumen compacto (cantidad de keywords, cuántas tienen Volumen IA,
las keywords principales): léelo; no necesitas abrir el CSV ni volver a leer la
respuesta. Guarda el archivo en la carpeta que elija el usuario (por defecto: la carpeta
actual del proyecto).

Si la API no devuelve datos para una keyword, se conserva con el Volumen IA vacío: nunca
supongas valores. Consulta `references/endpoints.md` para ver la forma de la solicitud y
de la respuesta y las rutas de los campos.

Las columnas de salida son `Keyword, Ubicación, Idioma, Volumen IA`, y luego una columna
por cada mes presente en los datos (`Volumen IA 2026-7`, `Volumen IA 2026-6`, …), el más
reciente primero.

## Paso 5 — Entregar el resumen

Imprime un resumen breve en el chat (mantén limpio el archivo: sin notas ni filas de
conclusiones en el CSV):

```
─────────────────────────────────────────────
VOLUMEN DE BÚSQUEDA EN IA — [ubicación] / [idioma]
[fecha_de_ejecución]
─────────────────────────────────────────────
Keywords:         [input_count] recibidas  →  [output_count] con datos
Rango de meses:   [más antiguo] … [más reciente]

PRINCIPALES OPORTUNIDADES (por volumen de búsqueda en IA)
  #   Keyword                       Volumen IA
  ─────────────────────────────────────────
  1.  [keyword]                     [ai_sv]
  ...  (hasta 10)

[si alguna keyword no tuvo datos: "[n] keyword(s) no devolvieron volumen de búsqueda en
IA; se conservan al final de la hoja con valores vacíos."]

Archivo: [ruta_csv]

Datos obtenidos con DataForSEO
─────────────────────────────────────────────
```

---

## Manejo de errores

| Situación | Acción |
|-----------|--------|
| Ningún MCP de DFS conectado ofrece la herramienta AI Keyword Search Volume | Detente. Dile al usuario que no hay ninguna herramienta compatible disponible y pídele que conecte un MCP de DataForSEO que la ofrezca. |
| Error 401 / de credenciales de DataForSEO | Detente de inmediato. Pide al usuario que conecte/vuelva a autenticar el MCP de DataForSEO y luego reintenta. |
| Lista de keywords vacía tras el Paso 1 | Detente. No llames a la API. Pide una lista real. |
| La ubicación o el idioma no se resuelven | Llama a `ai_opt_kw_data_loc_and_lang`, presenta las opciones válidas y confirma antes de gastar créditos. |
| Más de 1000 keywords | Divide en lotes de 1000; una llamada MCP por lote; guarda los items combinados como una sola lista JSON para el script. |
| Una keyword no devuelve `ai_search_volume` | Consérvala, deja vacía la celda de Volumen IA y cuéntala en el resumen: nunca estimes. |
| Google Sheets como entrada | Léelo directamente si puedes (herramienta de Sheets/Drive, navegador con sesión iniciada o exportación CSV de una hoja compartida/pública). Pide al usuario que lo pegue o exporte solo si ninguna de esas vías llega a la hoja. La salida sigue siendo CSV. |

---

## Archivos de referencia

- `references/endpoints.md`: el endpoint AI Keyword Search Volume de DataForSEO:
  parámetros de la solicitud, límite por lote y las rutas exactas de los campos de la
  respuesta. Léelo antes de la primera consulta.
