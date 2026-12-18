# Endpoints de DataForSEO: primero en vivo, a lo largo del tiempo

Usa las herramientas de DataForSEO que estén conectadas. Puede haber dos conectores, uno
antiguo, **V1**, y uno más nuevo, **V3**; **si están los dos, usa V3; si no, el que haya**
(ver SKILL.md → "Elegir el conector"). Nunca fijes un prefijo de servidor en el código y nunca
mezcles conectores en un mismo análisis. DataForSEO es la **única** fuente de datos. **Los
créditos de la API no son una limitación**: optimiza memoria y velocidad, no número de
llamadas.

## Dos convenciones de llamada (verificadas)

Los dos conectores exponen los **mismos endpoints de DataForSEO**, pero se llaman de forma
distinta. **La respuesta es la misma en ambos casos**: un `items[]` plano de primer nivel; los
items orgánicos traen `type`, `url`, `rank_group` (+ `rank_absolute`, `domain`, `breadcrumb`),
así que `extract_domain_urls()` procesa ambos igual. Solo cambia la llamada:

- **V1**: una herramienta con nombre por endpoint. Ejemplo (SERP en vivo):
  `serp_organic_live_advanced({ keyword, location_name, language_code, depth })`.
- **V3**: una única herramienta genérica `api_request`. Ejemplo (SERP en vivo):
  `api_request({ method: "POST", path: "/v3/serp/google/organic/live/advanced",
  data: [{ keyword, location_name, language_code, depth }] })`. Fíjate en que `data` es un
  **array de objetos de tarea**. V3 también expone `docs_search` / `docs_index` para buscar
  cualquier ruta, admite la variante de SERP `/regular`, más ligera, y por defecto devuelve una
  respuesta optimizada para IA (más pequeña) (`noAiMode:false`).

**Mapa endpoint → ruta V3** (nombre de herramienta V1 ⇄ `path` de V3):

| Función | Herramienta V1 | Ruta V3 (POST, `data:[ {…} ]`) |
|---------|----------------|--------------------------------|
| SERP orgánica en vivo (fuente de verdad) | `serp_organic_live_advanced` | `/v3/serp/google/organic/live/advanced` (o `/regular`) |
| SERPs históricas (alternancia) | `dataforseo_labs_google_historical_serps` | `/v3/dataforseo_labs/google/historical_serps/live` |
| Intención de búsqueda | `dataforseo_labs_search_intent` | `/v3/dataforseo_labs/google/search_intent/live` |
| Volumen de búsqueda + CPC | `kw_data_google_ads_search_volume` | `/v3/keywords_data/google_ads/search_volume/live` |
| On-page (tipo de página) | `on_page_instant_pages` | `/v3/on_page/instant_pages` |

Si no estás seguro de una ruta de V3, confírmala con
`docs_search({ url: "serp/google/organic/live/advanced" })`. Los campos del cuerpo de la
petición (keyword, location_name, language_code, depth, date_from/date_to, keywords[]) son
los mismos que se documentan abajo para cada endpoint; solo cambia el envoltorio.

**Principio central: la SERP en vivo es la fuente de verdad, unida a lo largo del tiempo.**
La base de datos de Labs es una captura periódica: puede no incluir keywords para las que el
dominio realmente posiciona y no registrar una segunda página en competencia. Por eso el
estado de posicionamiento ("posiciona / no posiciona / conflicto") se decide **solo** a partir
de SERPs en vivo + históricas, nunca a partir de la base de datos de Labs.

**Regla de memoria (innegociable):** las respuestas crudas de SERP **nunca** deben entrar en
el contexto del orquestador. Descarga y parsea cada SERP **dentro de un subagente** (su
contexto absorbe la respuesta grande) y devuelve solo el fragmento compacto
`keyword → [(url, position)]` con los resultados **orgánicos** del dominio objetivo. Usa la
función incluida `extract_domain_urls()` para que sea un único paso estandarizado. Así el pico
de memoria se mantiene más o menos constante sin importar cuántas keywords tenga la lista.

---

## 1. `serp_organic_live_advanced`: detector principal (por keyword, profundidad 100)

**Propósito:** decidir si el dominio posiciona y dónde, en vivo. Ejecútalo para **todas las
keywords de entrada**: sin prefiltro de base de datos, sin triaje.

**Petición:**
```json
{ "keyword": "seo api", "location_name": "San Francisco,California,United States",
  "language_code": "en", "depth": 100 }
```
- `depth: 100`: lo bastante profundo para captar páginas más abajo y cualquier grupo del
  mismo host en la SERP.
- `location_name` puede ser país / región / ciudad.
- El MCP solo expone la variante `advanced`: úsala aquí. En código independiente, prefiere
  `serp/google/organic/live/regular` (los mismos `domain`/`url`/posición orgánicos, respuesta
  más pequeña); recurre a `advanced` solo si `regular` no está disponible.

**Parseo (en el subagente):** de `items[]`, conserva `type == "organic"` (featured_snippet se
funde con su gemelo orgánico), solo las filas del dominio objetivo, y devuelve
`(url, rank_group)` (`rank_absolute` como respaldo). Descarta AI Overview, PAA, vídeos,
búsquedas relacionadas y todos los metadatos por elemento: ese volumen es el coste de memoria
y el informe nunca lo usa. Las señales de tipo de página (`breadcrumb`/`price`/`rating`) se
pueden conservar **solo** si también clasificas el tipo de página en el worker; si no, el tipo
de página se deduce después a partir de la URL/slug + el mapa de URLs opcional.

---

## 2. `dataforseo_labs_historical_serps`: señal de alternancia (por keyword señalada)

**Propósito:** reconstruir la vista en el tiempo. Por el host-crowding, una sola SERP en vivo
suele mostrar solo una URL por dominio, así que subdetecta la competencia real entre varias
páginas. Trae la SERP de la keyword en varias fechas pasadas y **une todas las URLs del
dominio vistas a lo largo del tiempo.** Si Google sigue intercambiando qué página posiciona
entre fechas, esa inestabilidad es una señal fuerte de canibalización que una sola captura no
puede ver.

**Petición:**
```json
{ "keyword": "seo api", "location_name": "United States", "language_code": "en",
  "date_from": "2025-08-01", "date_to": "2026-08-01" }
```
- Aquí `location_name` es a nivel de país.
- Mantén `date_to − date_from` dentro de ~12 meses: una ventana más amplia devuelve
  `Invalid Field: 'date_from'` (40501).

**Formato de respuesta VERIFICADO, y es muy distinto entre V3 y V1:**

Ambos devuelven una **lista de capturas con fecha**; la fecha es `datetime` a nivel de
**captura**, y cada captura tiene su propio `items[]` anidado (los resultados de la SERP en esa
fecha).

- **V3 (`api_request` → `/v3/dataforseo_labs/google/historical_serps/live`): items
  COMPLETOS, con URL.** Primer nivel `{ ..., "items": [ capturas ] }`; cada captura
  `{ "datetime", "items": [ … ] }`; cada item orgánico tiene `type`, `rank_group`,
  `rank_absolute`, `domain`, **`url`**, `relative_url`, `main_domain`, `title`, `etv`, …
  Es exactamente lo que necesita el modelo en el tiempo: alternancia real por URL.
  ```json
  { "items": [
    { "datetime": "2025-12-03 …",
      "items": [ { "type":"organic","rank_group":4,"domain":"microsoft.com",
                   "url":"https://www.microsoft.com/…/planner/project-management" } ] } ] }
  ```
- **V1 (`dataforseo_labs_google_historical_serps`): items RECORTADOS, SIN URL.** Cada item
  orgánico solo tiene `type`, `title`, `domain`, `rank_absolute`: **sin `url` ni
  `rank_group`**. El wrapper MCP de V1 los descarta.

**Parseo (en el subagente), según el conector:**
- **V3:** para cada captura, toma `datetime` como fecha y pasa el `items[]` anidado de la
  captura directamente a `extract_domain_urls()` (trae `url` + `rank_group`, así que funciona
  exactamente igual que la SERP en vivo). Emite una observación por captura:
  `{date, urls:[{url,position}]}`. **Verificado en vivo:** en "project management software",
  el histórico de V3 mostró a microsoft.com alternando `/planner/project-management` ↔
  `/planner/simple-project-management`, y a reddit.com alternando dos hilos: canibalización
  real que el motor marca como *strong* (candidato fuerte).
- **V1:** `extract_domain_urls()` descartaría todos los items (no hay `url`). No se puede
  recuperar la página exacta. Recurre a una señal aproximada (cambio de posición/título a
  nivel de dominio entre fechas) u omite el histórico en V1 y apóyate en la observación en
  vivo.

**Ambos conectores:**
- La cobertura es por keyword y **irregular**: solo las keywords monitorizadas tienen
  histórico; las demás devuelven `[]` (p. ej. "womens sneakers" no devolvió nada en una
  ventana de 4 meses). Si está vacío, sigue solo con la observación en vivo.
- Mantén `date_to − date_from` dentro de ~12 meses (una ventana más amplia → `Invalid Field:
  'date_from'`, 40501). Las capturas son irregulares (~cada 1–2 meses).

Es una fuente de *capturas* históricas (no la "verdad" de un momento concreto; eso es la SERP
en vivo) y se usa para la señal de alternancia en el tiempo. Ejecútala para las keywords en
las que la SERP en vivo ya mostró que el dominio posiciona. **Prefiere V3**: solo V3 hace
funcionar el modelo de alternancia por URL.

---

## 3. `dataforseo_labs_search_intent`: intención (1 llamada en lote)

Para todas las keywords candidatas a la vez (≤1000). Sin ubicación; `language_code`
obligatorio. Idiomas admitidos: `ar, zh-TW, cs, da, nl, en, fi, fr, de, he, hi, it, ja, ko,
ms, nb, pl, pt, ro, ru, es, sv, th, uk, bg, hr, sr, sl, bs`. Si no está admitido → ejecútalo
en `en` y anótalo. Extrae `keyword_intent.label` + `probability` (la probabilidad es la que
activa la anulación de una etiqueta débil por el tipo de página).

---

## 4. `kw_data_google_ads_search_volume`: volumen + CPC (1 llamada en lote)

Devuelve `search_volume` **y `cpc`**; ambos alimentan `value_at_risk`. El CPC es lo que sube
en la prioridad los términos B2B de alto valor y bajo volumen. (El volumen/CPC también
aparecen en `keyword_info` en algunas respuestas de SERP/Labs; reutilízalos si ya los
tienes.)

---

## 5. `on_page_instant_pages`: comprobación del tipo de página (opcional, último recurso)

Solo para una URL cuyo tipo sigue siendo `ambiguous` tras el mapa de URLs + la heurística del
slug, y solo para un candidato en vivo. `Product`/`Offer` + precio → comercial;
`Article`/`BlogPosting` + autor/fecha → informativa. Guarda el resultado en caché por URL.

---

## Retirados del flujo (no usar para la detección)

| Endpoint | Por qué se retiró |
|----------|-------------------|
| `ranked_keywords` | Captura de base de datos; poco fiable para saber "si posiciona". Ahora todas las keywords de entrada se comprueban en vivo, así que sería una respuesta grande descargada, parseada y descartada sin ningún beneficio. (Solo haría falta para *sembrar* un universo de keywords en un futuro modo "todo el dominio, sin lista".) |
| `page_intersection` | Hereda el hueco de la base de datos **y** el punto ciego del host-crowding; la unión en el tiempo a partir de SERPs en vivo + históricas lo reemplaza. |
| `relevant_pages` | La detección lee las URLs del dominio en la SERP en vivo; el tipo de página sale de la URL/slug + las señales de la SERP + el mapa de URLs opcional. |

**Flujo resultante:** `serp_organic_live_advanced` (todas las keywords, profundidad 100) ·
`historical_serps` (alternancia, keywords señaladas) · `search_intent` +
`google_ads_search_volume` (enriquecimiento). Menos endpoints, todos en vivo / en el tiempo,
todos parseados en workers → más rápido y con memoria plana.
