---
name: competitor-backlink-gap
description: >
  Genera una lista priorizada y lista para outreach de los dominios que enlazan a la
  competencia de un cliente pero no al cliente: la "brecha de enlaces" (link gap). Usa
  este skill siempre que el usuario diga cosas como "brecha de enlaces", "análisis de
  brecha de backlinks", "quién enlaza a mi competencia y no a mí", "prospectos de
  enlaces", "buscar prospectos de link building", "oportunidades de backlinks de la
  competencia", "armar una lista de prospectos", "dominios de los que nos faltan
  enlaces", "qué sitios enlazan a [competidor] y no a nosotros", "objetivos de outreach
  a partir de los backlinks de la competencia", "dónde estamos perdiendo en enlaces" o
  "link gap". Pide el dominio del cliente y los de la competencia, obtiene datos en vivo
  de DataForSEO desde 5 endpoints, puntúa y filtra los prospectos, y entrega un CSV de
  prospectos ordenado por prioridad más un resumen estratégico impreso directamente en
  el chat.
---

# Brecha de backlinks frente a la competencia

## Qué produce este skill

| Salida | Qué es |
|--------|--------|
| `[client]-link-gap-[YYYYMMDD].csv` | Lista completa de prospectos: una fila por dominio, ordenada por puntuación de prioridad, lista para entregar a un equipo de outreach |
| Resumen en el chat | Tamaño de la brecha, los 10 objetivos principales, desglose por competidor y conclusión con la siguiente acción, impreso directamente en el chat |

---

## Requisitos previos

- El **MCP de DataForSEO** debe estar conectado: el conector V1, el V3 o ambos.
  Si alguna llamada devuelve un 401 o un error de credenciales, detente de inmediato: "Conecta y autentica el MCP de DataForSEO y vuelve a intentarlo."
- No se necesitan herramientas ni paquetes adicionales: Claude escribe el CSV directamente.

---

## Paso 0 — Detectar el conector

Antes de cualquier otra cosa, determina qué conector de DataForSEO está disponible.

**Lógica de detección:**

1. Comprueba si hay un conector de DataForSEO que expone una herramienta genérica **`api_request`** (V3; acepta `method`, `path`, `data`).
2. Comprueba si hay un conector de DataForSEO que expone herramientas con nombre como **`backlinks_domain_intersection`** (V1).

**Decisión:**

| V3 disponible | V1 disponible | Acción |
|---|---|---|
| ✓ | cualquiera | Asigna `dfs_connector = "v3"`. Usa V3 para todas las llamadas. |
| ✗ | ✓ | Asigna `dfs_connector = "v1"`. Usa V1 para todas las llamadas. |
| ✗ | ✗ | Detente: "No se encontró ningún conector de DataForSEO. Conecta el MCP de DataForSEO en Claude Code (Configuración → Servidores MCP) y vuelve a intentarlo." |

Registra el resultado: `[INFO] Conector DataForSEO: [v3 | v1]`

**Referencia de llamadas por conector — usa esta tabla en todos los pasos 4A–4I:**

| Endpoint | Nombre de herramienta V1 | Ruta V3 (POST vía `api_request`) |
|---|---|---|
| Descubrimiento de competidores | `dataforseo_labs_google_competitors_domain` | `/v3/dataforseo_labs/google/competitors_domain/live` |
| Intersección de dominios | `backlinks_domain_intersection` | `/v3/backlinks/domain_intersection/live` |
| Redes de referencia | `backlinks_referring_networks` | `/v3/backlinks/referring_networks/live` |
| Ranks en bloque | `backlinks_bulk_ranks` | `/v3/backlinks/bulk_ranks/live` |
| Spam scores en bloque | `backlinks_bulk_spam_score` | `/v3/backlinks/bulk_spam_score/live` |
| Textos ancla | `backlinks_anchors` | `/v3/backlinks/anchors/live` |
| Keywords posicionadas | `dataforseo_labs_google_ranked_keywords` | `/v3/dataforseo_labs/google/ranked_keywords/live` |
| Resumen de páginas del dominio | `backlinks_domain_pages_summary` | `/v3/backlinks/domain_pages_summary/live` |
| Backlinks | `backlinks_backlinks` | `/v3/backlinks/backlinks/live` |
| Análisis de contenido | `content_analysis_search` | `/v3/content_analysis/search/live` |

**Cómo llamar vía V3 (`dfs_connector = "v3"`):**

Usa la herramienta `api_request` de DataForSEO con:
```json
{
  "method": "POST",
  "path": "/v3/backlinks/domain_intersection/live",
  "data": [{ ... mismo cuerpo que en V1 ... }]
}
```
Nota: V3 envuelve el cuerpo de la petición en un array `[{ ... }]`. La estructura de la respuesta es idéntica a la de V1: `tasks[0].result[0].items[]`.

**Cómo llamar vía V1 (`dfs_connector = "v1"`):**

Usa directamente la herramienta con nombre (p. ej., `backlinks_domain_intersection`) con el cuerpo como objeto JSON plano (sin envolverlo en un array).

Todos los ejemplos de llamada de los pasos 4A–4I muestran el cuerpo de V1: para V3 usa los mismos campos, envuélvelos en `[{ ... }]` y envíalos a la ruta correspondiente de la tabla anterior.

---

## Paso 0b — Leer los archivos de la cadena SEO (site-brief.md)

Este skill forma parte de la cadena SEO del usuario (`site-brief-builder` → `keyword-fanout-map`
→ `arquitectura-web-seo` / `interlinking-builder`, más
`keyword-cannibalization-detector`). Antes de preguntar nada, busca **`site-brief.md`**
en el directorio de trabajo / Proyecto y rellena con él lo que puedas:

- `Dominio:` → Pregunta 1 (dominio del cliente).
- `### Competidores` (3 dominios) → Pregunta 2. Ofrécelos como primera opción
  ("Usar los 3 competidores de site-brief.md") antes del descubrimiento automático o la entrada manual.
- `País (location_code):` (`SEARCH_LOCATION_CODE`) e `Idioma (language_code):`
  (`SEARCH_LANGUAGE_CODE`) → guárdalos como `location_code` / `language_code` y deduce
  `location_name` (nombre del país en inglés) con la tabla de abajo. Pásalos a las dos
  llamadas que dependen del mercado: `dataforseo_labs_google_competitors_domain` (descubrimiento
  automático) y `dataforseo_labs_google_ranked_keywords` (4I). Sin ellos, DataForSEO usa por defecto
  Estados Unidos / en, lo cual es incorrecto para clientes de fuera de EE. UU. El conector V1 (`dfs-mcp`)
  solo acepta `location_name` + `language_code`; V3 (`api_request`) también acepta
  `location_code`. Si el brief no los incluye (o dice `⚠️ FALTA DATO`), o el código no está
  en la tabla, pregunta una sola vez el país y el idioma antes de esas llamadas; nunca lo adivines.

  | location_code | location_name |
  |---|---|
  | 2170 | Colombia |
  | 2484 | Mexico |
  | 2724 | Spain |
  | 2032 | Argentina |
  | 2152 | Chile |
  | 2604 | Peru |
  | 2218 | Ecuador |
  | 2840 | United States |
- Servicios / temas del brief → añade sus palabras significativas a `client_topic_terms`
  en 4I (ayuda a la relevancia temática cuando el cliente posiciona pocas keywords).

Muestra en un solo bloque lo que rellenaste y deja que el usuario lo corrija. Cualquier campo marcado
`⚠️ FALTA DATO` se trata como faltante. Si `site-brief.md` no existe, menciona una vez
que `site-brief-builder` puede crearlo y luego continúa con el Paso 1 normalmente.

## Paso 1 — Recopilar los datos de entrada

Haz al usuario las siguientes preguntas **de una en una**, esperando su respuesta antes de la siguiente
(omite las que ya se rellenaron en el Paso 0b).

**Pregunta 1 — Dominio del cliente:**
```
Dominio del cliente (dominio raíz, sin www ni https; p. ej., "acme.com"):
```

**Pregunta 2 — Dominios de la competencia:**

Usa la herramienta AskUserQuestion:
- Pregunta: "¿Cómo quieres definir los competidores?"
- Opciones:
  - "Buscarlos automáticamente (1 llamada a la API)" — descubre los 3 principales competidores a partir de las keywords de [client_domain]
  - "Introducirlos manualmente" — escribes tú los dominios

**Si elige "Buscarlos automáticamente":**

Llama a `dataforseo_labs_google_competitors_domain` con:
```json
{ "target": "[client_domain]", "location_name": "[location_name]", "language_code": "[language_code]" }
```
(V1: `location_name` + `language_code` del Paso 0b. V3: puedes enviar `location_code` en lugar de `location_name`.)

Toma los 3 primeros resultados según el número de keywords en común. Preséntalos para confirmación con AskUserQuestion:
- Pregunta: "Encontré estos competidores para [client_domain]. ¿Los usamos?"
- Opciones: "Sí, usar estos" / "No, los introduzco manualmente"
- Muestra los 3 dominios en el texto de la pregunta

Si el usuario confirma, guárdalos como lista de competidores y continúa.
Si elige "No", pasa a la entrada manual de abajo.

**Si elige "Introducirlos manualmente" (o rechazó los automáticos):**
```
Dominios de la competencia, separados por comas
(p. ej., "rival1.com, rival2.com, rival3.com"):
```
Lo ideal son 3–5 competidores: más que eso rara vez aporta prospectos nuevos y hace el análisis más difícil de leer.

Guarda `auto_discovery_used = true/false`; se usa en el bloque de confirmación.

**Pregunta 3 — Profundidad del análisis:**
```
¿Cuántos dominios analizar por competidor? (por defecto 100)
Más = más prospectos y mayor cobertura, pero cada competidor cuesta 1 llamada extra a la API.
```
Si lo deja en blanco, usa `100`. Guárdalo como `domains_per_competitor`.

**Pregunta 3b — Modo de prospección:**

Usa la herramienta AskUserQuestion:
- Pregunta: "¿Cómo seleccionamos los prospectos a partir de los backlinks de la competencia?"
- Opciones:
  - "Amplio — incluir cualquier dominio que enlace al menos a 1 competidor"
  - "Selectivo — solo dominios que enlacen a varios competidores (yo indico el número)"

Si selecciona "Selectivo", pregunta:
```
¿A cuántos competidores como mínimo debe enlazar un dominio? (2–[total_competitors], por defecto 2):
```
Valida: debe ser un entero entre 2 y el número total de competidores. Si lo deja en blanco, usa `2`. Si está fuera de rango, usa `2` por defecto y avísale al usuario.
Guárdalo como `min_competitor_overlap`. Si elige "Amplio", guarda `min_competitor_overlap = 1`.

**Pregunta 4 — Tipos de enlace, parte 1:**

Usa la herramienta AskUserQuestion con `multiSelect: true`:
- Pregunta: "¿Qué tipos de enlace quieres prospectar? (parte 1 de 2)"
- Opciones:
  - "Editorial" — menciones orgánicas y enlaces contextuales dentro de artículos
  - "Artículo de invitado" — el autor aportó un artículo y enlazó desde él
  - "Patrocinio" — colocación pagada o patrocinada
  - "Listado / Directorio" — páginas de categoría, directorios, listas curadas

**Pregunta 5 — Tipos de enlace, parte 2:**

Usa la herramienta AskUserQuestion con `multiSelect: true`:
- Pregunta: "¿Qué tipos de enlace quieres prospectar? (parte 2 de 2)"
- Opciones:
  - "Página de recursos" — páginas de "enlaces útiles" o "herramientas que recomendamos"
  - "UGC / Foro" — contenido generado por usuarios, foros, Reddit, comentarios
  - "Insignia / Widget" — widgets insertables, premios, certificaciones
  - "Listo — usar solo lo que seleccioné arriba"

Combina las selecciones de la parte 1 y la parte 2 en `selected_link_types`, mapeando cada opción a su etiqueta interna (`editorial`, `guest_post`, `sponsorship`, `directory`, `resource_page`, `ugc_forum`, `badge_widget`).
Si se elige "Listo — usar solo lo que seleccioné arriba" (con o sin otras selecciones de la parte 2), no la añadas a la lista de tipos: es solo una señal de navegación.
Si el usuario no selecciona nada en ninguna de las dos partes, trátalo como "Todos los tipos" y omite el filtro del Paso 5E.

**Aviso de volumen:**

Tras recopilar `selected_link_types`, si el número total de tipos seleccionados es ≤ 2, imprime en el chat:
```
Atención: seleccionaste un conjunto reducido de tipos de enlace ([type1], [type2]). Tras la
clasificación, puede que pocos prospectos pasen el filtro. Considera aumentar la profundidad
a 200–300 por competidor para tener más material con el que trabajar.
```
Luego continúa; no vuelvas a hacer la pregunta de profundidad.

**Pregunta 6 — Umbral de spam:**
```
Spam score máximo a incluir (0–100). Los dominios por encima se descartan como basura.
El valor por defecto es 30: pulsa Enter para aceptarlo o escribe un número:
```
Si lo deja en blanco, usa `30`.

**Pregunta 7 — Carpeta de salida:**
```
¿Dónde guardo el CSV? Pulsa Enter para guardarlo en la carpeta actual del proyecto,
o escribe una ruta (p. ej., "reports" para una subcarpeta, o una ruta absoluta):
```
Si lo deja en blanco, guarda directamente en la carpeta actual del proyecto.

**Pregunta 8 — Módulos opcionales:**

Usa la herramienta AskUserQuestion con `multiSelect: true`:
- Pregunta: "¿Qué módulos opcionales quieres ejecutar? (cada uno añade llamadas a la API)"
- Opciones:
  - "Oportunidades de enlaces rotos — encontrar páginas caídas de la competencia que aún reciben enlaces"
  - "Menciones sin enlace — encontrar sitios que mencionan a la competencia sin enlazarla"
  - "Omitir los módulos opcionales"

Si se selecciona "Omitir los módulos opcionales" (con o sin otras selecciones), trátalo como si no se hubiera seleccionado ningún módulo.
Guárdalo como `run_broken_links = true/false` y `run_unlinked_mentions = true/false`.

---

## Paso 2 — Validar los datos de entrada

Antes de cualquier llamada a la API, comprueba:

| Campo | Regla |
|-------|-------|
| Dominio del cliente | Sin `https://`, sin `/`, sin espacios. Quita `www.` si lo tiene. |
| Competidores | Mismas reglas de formato que el cliente. Se requiere al menos 1. |
| Umbral de spam | Entero 0–100. Si está fuera de rango, usa 30 por defecto y avísale al usuario. |
| Unicidad | El dominio del cliente no debe aparecer en la lista de competidores. Si aparece, detente y pide al usuario que lo corrija. |

Elimina los espacios al inicio y al final de cada dominio. Si después de eso un dominio sigue pareciendo mal formado, detente y dile al usuario exactamente cuál y por qué.

---

## Paso 3 — Confirmar el alcance

Muestra este bloque:

```
------------------------------------------------------
BRECHA DE BACKLINKS FRENTE A LA COMPETENCIA — revisa antes de continuar
------------------------------------------------------

Cliente:          [client_domain]
Competidores:     [comp1], [comp2], [comp3]
Profundidad:      [domains_per_competitor] dominios por competidor
Modo:             [Amplio (≥1 competidor) | Selectivo (≥[min_competitor_overlap] competidores)]
Tipos de enlace:  [selected_link_types unidos por ", " — o "Todos" si no se seleccionó ninguno]
Filtro de spam:   ≤ [spam_threshold]
Salida:           [output_folder o "carpeta actual del proyecto"]

PETICIONES A LA API PREVISTAS
  [si auto_discovery_used: "  Descubrimiento de competidores:   ✓ ya realizado"]
  Intersección de dominios — por competidor: [N]  (1 por competidor, paginada si > 1 000 dominios)
  Redes de referencia — cliente:             1    (agrupación por propietario)
  Ranks en bloque:                      1–[ceil(prospects/1000)]  (lotes de 1 000, tras deduplicar)
  Spam scores en bloque:                1–[ceil(prospects/1000)]  (lotes de 1 000, tras deduplicar)

  Textos ancla:                         [N]  (1 por competidor)
  Keywords posicionadas — cliente:      1    (puntuación de relevancia temática)
  [si run_broken_links:]
  Resumen de páginas del dominio:       [N]  (1 por competidor, detección de páginas rotas)
  Backlinks de páginas caídas:          hasta [N×10]  (varía según el número de páginas rotas)
  [si run_unlinked_mentions:]
  Búsqueda de análisis de contenido:    [N+1]  (cliente + cada competidor como keyword)
  -----------------------------------------------
  Total (núcleo):             ~[2×N + 3] peticiones a la API como mínimo
  [si run_broken_links:]  + ~[N + N×avg_broken_pages] adicionales
  [si run_unlinked_mentions:] + [N+1] adicionales
  [si auto_discovery_used: "+ 1 ya usada para el descubrimiento"]

------------------------------------------------------
```

Luego usa la herramienta AskUserQuestion:
- Pregunta: "¿Ejecutamos el análisis?"
- Opciones: "Sí, ejecutar" / "No, cancelar"

No hagas ninguna llamada a la API hasta que el usuario seleccione "Sí, ejecutar". Si selecciona "No, cancelar", pregúntale qué quiere cambiar.

---

## Paso 4 — Obtener los datos

Haz cada llamada en orden. Imprime una línea de estado breve después de cada una:
`[OK] Intersección de dominios obtenida — 847 dominios en la brecha`

Nunca vuelvas a consultar datos ya obtenidos. Si una llamada falla, anótalo y continúa cuando sea posible;
detente solo si falla la llamada de intersección (4A), ya que todo lo demás depende de ella.

### 4A — Encontrar la brecha de enlaces

Llama a `backlinks_domain_intersection` **una vez por competidor**; NO pases todos los competidores en un solo array `targets` (eso devuelve solo la intersección AND: dominios que enlazan a *todos* los objetivos a la vez).

Para **cada competidor**, llama con paginación:
```json
{
  "targets": ["comp1.com"],
  "exclude_targets": ["client.com"],
  "limit": 1000,
  "offset": 0
}
```

Repite con `offset += 1000` hasta que el resultado esté vacío o devuelva menos de 1 000 filas. Guarda en caché cada página; nunca la vuelvas a pedir en la misma ejecución.

**Estructura real de la respuesta** — los resultados vienen anidados así:
`tasks[0].result[0].items[]`, donde cada item tiene:
- `domain` — el dominio raíz que enlaza (nombre del campo: `domain` o `target` según la versión de la API; revisa el primer item y usa el que venga relleno)
- `rank` — autoridad del dominio
- `intersections_count` (o `summary.intersections_count`) — a cuántos de los `targets` enlaza este dominio (aquí siempre 1, ya que pasamos un solo objetivo)
- `dofollow_links`, `nofollow_links`, `first_seen`

**Construir el mapa de la brecha:**

Por cada conjunto de resultados de un competidor, añade cada dominio que enlaza a `gap_map[domain]` → conjunto de competidores a los que enlaza.

Guarda en caché todos los datos por competidor en `comp_referring[competitor]`; se reutilizan en 4E sin llamadas adicionales a la API.

**Aplicar el filtro de modo:**

Elimina de `gap_map` cualquier dominio donde `len(gap_map[domain]) < min_competitor_overlap`.

**Calcular competitor_count** para cada dominio restante:
```
competitor_count = len(gap_map[domain])
links_to_competitors = lista separada por comas de los competidores de gap_map[domain]
```

**Registro al terminar:**
```
[OK] Mapa de la brecha construido — [N] dominios únicos que enlazan, en [M] competidores
[OK] Tras el filtro de modo (≥[min_competitor_overlap] competidores): quedan [K] prospectos
```

Si K = 0: detente. "No se encontraron prospectos con el umbral de coincidencia actual. Prueba a cambiar al modo Amplio o a añadir más competidores."

Guarda los dominios que sobreviven como lista `raw_prospects` con los campos: `domain`, `competitor_count`, `links_to_competitors`.

### 4B — Deduplicar y agrupar prospectos

Ejecútalo antes de las llamadas en bloque para minimizar peticiones innecesarias. Objetivo: una fila por cada relación de outreach única.

**Paso 1 — Agrupar subdominios en su dominio raíz (eTLD+1)**

Para cada dominio de `raw_prospects`, extrae el eTLD+1 (p. ej., `blog.example.co.uk` → `example.co.uk`; `user.github.io` → `user.github.io`: conserva el subdominio en plataformas de alojamiento como github.io, blogspot.com o wordpress.com, donde cada subdominio = un sitio distinto).

Fusiona las entradas que resuelvan a la misma raíz: conserva la de mayor `rank`, suma sus `dofollow_links` y `nofollow_links`, conserva el `first_seen` más antiguo y une sus conjuntos `links_to_competitors`.

Registro: `[INFO] Se agruparon [N] subdominios en [M] dominios raíz`

**Paso 2 — Eliminar duplicados de una misma red de propietario**

Llama a `backlinks_referring_networks` una vez para el dominio del cliente y obtener los clústeres de red conocidos:
```json
{ "target": "[client_domain]", "limit": 100 }
```

Luego agrupa `raw_prospects` por subred IP (`/24`) usando los datos de IP del dominio si están disponibles en la respuesta de 4A. Si dos prospectos comparten subred `/24` y ninguno pertenece a un gran proveedor de alojamiento legítimo conocido (Cloudflare, AWS, Google, Fastly, etc.), márcalos como de la misma red y conserva solo el representante de mayor rank.

Registro: `[INFO] Se agruparon [N] dominios de la misma red en [M] representantes`

**Tras ambos pasos:** actualiza `raw_prospects` con la lista deduplicada antes de pasar a las llamadas en bloque.

### 4C — Puntuaciones de autoridad (backlinks_bulk_ranks)

Extrae todos los dominios prospecto únicos de `raw_prospects`.
Divídelos en lotes de 1 000. Para cada lote, llama a `backlinks_bulk_ranks`:
```json
{
  "targets": ["domain1.com", "domain2.com", "..."],
  "rank_scale": "one_hundred"
}
```

`rank_scale: "one_hundred"` fuerza el rango 0–100 (por defecto es 0–1000). Es necesario para que la fórmula de la puntuación de prioridad funcione correctamente.

Estructura real de la respuesta: `tasks[0].result[0].items[]`; cada item tiene `target` (el dominio) y `rank`.

Fusiona todos los lotes en una sola tabla de búsqueda: `{ domain: rank }`. Guarda los faltantes/nulos como `0`.

### 4D — Spam scores (backlinks_bulk_spam_score)

Divide la misma lista de dominios prospecto en lotes de 1 000. Para cada lote, llama a `backlinks_bulk_spam_score`:
```json
{ "targets": ["domain1.com", "domain2.com", "..."] }
```

Estructura real de la respuesta: `tasks[0].result[0].items[]`; cada item tiene `target` y `spam_score`.

Extrae por dominio: `spam_score` (0–100; más alto = más spam).
Fusiona todos los lotes en una sola tabla de búsqueda: `{ domain: spam_score }`. Guarda los faltantes/nulos como `0`.

### 4E — Contexto por competidor

Los datos por competidor ya se obtuvieron y guardaron en caché en 4A (`comp_referring[competitor]`). **No** los vuelvas a pedir.

A partir de las páginas en caché, construye una tabla de búsqueda plana con todos los competidores:
```
referring_ctx[domain] = {
  dofollow_links,   ← del item de intersección
  nofollow_links,
  first_seen        ← el first_seen más antiguo entre todos los competidores a los que enlaza este dominio
}
```

Si un dominio aparece bajo varios competidores, conserva el `first_seen` más antiguo y suma `dofollow_links` / `nofollow_links` de todos ellos.

Se usa para anotar el tipo de enlace y la fecha de primera detección de cada prospecto.

### 4F — Contexto de anclas (backlinks_anchors)

Para **cada competidor**, llama a `backlinks_anchors`:
```json
{
  "target": "comp1.com",
  "limit": 100,
  "order_by": ["referring_domains,desc"]
}
```

Extrae: `anchor`, `referring_domains` (cuántos dominios usan esta ancla).
Conserva las 5 anclas principales por competidor según `referring_domains`.
Construye: `{ competitor: [{ anchor, count }, ...] }`.
Sirve para darle al equipo de outreach contexto sobre cómo otros sitios presentan sus enlaces.

### 4G — Oportunidades de enlaces rotos *(ejecutar solo si `run_broken_links = true`)*

Para **cada competidor**, llama a `backlinks_domain_pages_summary`:
```json
{ "target": "comp1.com", "limit": 100, "order_by": ["broken_backlinks,desc"] }
```

Filtra las páginas con `broken_backlinks > 0`. Conserva las 10 principales por competidor según `broken_backlinks`.

Para cada página caída, llama a `backlinks_backlinks` para obtener sus enlaces entrantes:
```json
{
  "target": "[dead_page_url]",
  "limit": 50,
  "filters": [["dofollow", "=", true]],
  "order_by": ["rank,desc"]
}
```

Extrae por cada enlace entrante: `domain` (dominio que enlaza), `url_from` (URL de la página que enlaza), `anchor`.

Aplica el filtro de spam a los dominios que enlazan. Excluye cualquier dominio que ya esté en `raw_prospects` (ya capturado como prospecto de la brecha).

Escribe un CSV aparte: `[output_folder]/[client]-broken-link-prospects-[YYYYMMDD].csv`
```
referring_domain,domain_rank,linking_page_url,anchor,dead_competitor_url,competitor,broken_backlinks_on_page
```

Registro: `[OK] Módulo de enlaces rotos: [N] páginas caídas de la competencia con [M] dominios únicos que las enlazan`

### 4H — Menciones sin enlace *(ejecutar solo si `run_unlinked_mentions = true`)*

Para el dominio del cliente y cada competidor, llama a `content_analysis_search`:
```json
{
  "keyword": "[client_domain o competitor_domain]",
  "limit": 100,
  "filters": [["content_info.noindex", "=", false]]
}
```

Para cada resultado, extrae: `page_url`, `domain`, `content_info.rating`, `main_domain_rank`, `content_info.date_published`.

Descarta:
- Páginas de dominios que ya están en `raw_prospects` (ya son prospectos de la brecha con enlace)
- Páginas del propio dominio del cliente o de los dominios de la competencia

Deduplica por dominio: conserva la página de mayor rank de cada dominio.

Escribe un CSV aparte: `[output_folder]/[client]-unlinked-mentions-[YYYYMMDD].csv`
```
mention_domain,domain_rank,page_url,mentioned_entity,date_published,content_rating
```

Registro: `[OK] Menciones sin enlace: [N] dominios únicos mencionan al cliente o a la competencia sin enlazar`

### 4I — Perfil temático del cliente (dataforseo_labs_google_ranked_keywords)

Llama a `dataforseo_labs_google_ranked_keywords` una vez para el dominio del cliente:
```json
{ "target": "[client_domain]", "location_name": "[location_name]", "language_code": "[language_code]", "limit": 50, "order_by": ["keyword_data.search_volume,desc"] }
```

Extrae las 50 keywords principales. A partir de ellas, construye un conjunto `client_topic_terms`: las palabras significativas de cada keyword (quita las stopwords — inglés: the, a, an, for, of, to, in, and, or, with, by, on, at, from; español: el, la, los, las, un, una, unos, unas, de, del, al, a, en, y, o, con, por, para, sin, sobre, que, como, mi, tu, su, es; quita las tildes antes de comparar). Guárdalo como un conjunto plano de términos en minúsculas.

Ejemplo: si el cliente posiciona "herramienta comprobador backlinks", "api seo", "rastreador posiciones" → `client_topic_terms = {"herramienta", "comprobador", "backlinks", "api", "seo", "rastreador", "posiciones"}`.

Se usa para calcular `topical_relevance` en el Paso 5A. Si la llamada falla o devuelve 0 resultados, asigna `client_topic_terms = {}` y continúa; `topical_relevance` valdrá 50 por defecto para todos los prospectos.

---

## Paso 5 — Puntuar, filtrar y ordenar

### 5A — Calcular la puntuación de prioridad

Para cada prospecto de `raw_prospects`, calcula cinco puntuaciones parciales y luego combínalas:

**Puntuaciones parciales (cada una 0–100):**

```
authority_score = rank  (de la tabla de 4C, 0–100)

competitor_count_score = round(competitor_count / total_competitors × 100)

freshness_score =
  100  si first_seen_linking ≥ hoy − 90 días
   60  si first_seen_linking ≥ hoy − 180 días
   20  en otro caso (o si first_seen es nulo)

getability_score =
  link_type_tag == "directory"     → 90
  link_type_tag == "resource_page" → 80
  link_type_tag == "guest_post"    → 70
  link_type_tag == "ugc_forum"     → 60
  link_type_tag == "editorial"     → 40
  link_type_tag == "sponsorship"   → 30
  link_type_tag == "badge_widget"  → 20
  en otro caso                     → 50

topical_relevance:
  Toma el nombre del dominio prospecto (sin el TLD) y el texto de sample_anchor.
  Cuenta cuántos términos de client_topic_terms aparecen en esa cadena combinada.
  topical_relevance = min(100, match_count × 25)
  Si client_topic_terms está vacío → topical_relevance = 50
```

**Puntuación de prioridad combinada:**
```
priority_score = round(
  0.30 × authority_score
  + 0.25 × topical_relevance
  + 0.20 × competitor_count_score
  + 0.15 × getability_score
  + 0.10 × freshness_score
, 1)
```


Rango: 0–100.

### 5B — Calcular la puntuación de viabilidad

Para cada prospecto, calcula `attainability_score` (0–100): qué tan realista es conseguir este enlace:

```
link_type_ease =
  link_type_tag == "directory"     → 100
  link_type_tag == "resource_page" → 90
  link_type_tag == "guest_post"    → 70
  link_type_tag == "ugc_forum"     → 60
  link_type_tag == "badge_widget"  → 50
  link_type_tag == "editorial"     → 30
  link_type_tag == "sponsorship"   → 20
  en otro caso                     → 50

rank_inverse = max(0, 100 - domain_rank)

dofollow_ratio = round(dofollow_links / max(dofollow_links + nofollow_links, 1) × 100)

attainability_score = round(
  0.40 × link_type_ease
  + 0.30 × rank_inverse
  + 0.30 × dofollow_ratio
, 1)
```

### 5C — Filtrar la basura

Elimina cualquier prospecto con `spam_score > spam_threshold`.
Registra cuántos se filtraron: `[INFO] Se filtraron N dominios con spam_score > [threshold]`

### 5D — Ordenar y limitar

Ordena los prospectos restantes por `priority_score` de mayor a menor.
Conserva las 200 primeras entradas.

### 5E — Clasificar el tipo de enlace

Para cada prospecto que quede tras 5D, asigna una `link_type_tag` según las señales disponibles en `referring_ctx` (4E, construido con los items de `backlinks_domain_intersection` guardados en 4A: `dofollow_links`, `nofollow_links`, `first_seen`) y el contexto de anclas de 4F. No hace falta ninguna llamada nueva.

Usa esta tabla de señales (aplica la primera regla que coincida):

| Etiqueta | Señales a buscar |
|-----|---------------------|
| `editorial` | `dofollow_links > 0`, sin señales de pago/patrocinio en el ancla, el ancla es una frase descriptiva (no solo la marca), no es una ruta de directorio ni de foro |
| `guest_post` | el ancla contiene "by [author]", "por [autor]", "guest", "invitado", "contributor", "colaborador"; o la ruta de la URL contiene `/guest`, `/write-for-us`, `/contribute`, `/colabora`, `/escribe-para-nosotros` |
| `sponsorship` | el ancla o la URL contiene "sponsor", "patrocin", "partner", "advertisement", "publicidad", "paid", "pagado"; o `nofollow_links > 0` combinado con un ancla comercial |
| `directory` | la ruta de la URL contiene `/directory`, `/directorio`, `/listings`, `/category`, `/categoria`, `/companies`, `/empresas`; o el dominio es claramente un directorio de nicho |
| `resource_page` | la ruta de la URL contiene `/resources`, `/recursos`, `/links`, `/enlaces`, `/tools`, `/herramientas`, `/recommended`; o el título de la página sigue el patrón "mejores X", "top X", "best X" |
| `ugc_forum` | el dominio es un foro conocido (reddit.com, quora.com, stackexchange.com, etc.); o la URL contiene `/forum`, `/foro`, `/thread`, `/comment`, `/r/` |
| `badge_widget` | el ancla es solo el nombre de una marca + "badge"/"insignia"/"award"/"premio"/"certified"/"certificado"; o `dofollow_links + nofollow_links` de `referring_ctx` es muy alto desde un solo dominio (patrón de widget insertado) |
| `unknown` | ninguna de las señales anteriores coincide con claridad |

Si las señales son ambiguas, prefiere la etiqueta más conservadora y añade `(posible [other_tag])`, p. ej., `editorial (posible guest_post)`.

**Detección de candidatos "añádeme" (add-me):**

Tras asignar `link_type_tag`, marca `add_me_candidate = true` en cualquier prospecto donde:
- `link_type_tag` sea `resource_page`, O
- `competitor_count >= 2` (la página ya enlaza a varios competidores), O
- el ancla o la ruta de la URL contenga alguno de: `best`, `mejores`, `top`, `tools`, `herramientas`, `alternatives`, `alternativas`, `vs`, `list`, `lista`, `compare`, `comparar`, `comparison`, `comparativa`, `roundup`, `recopilacion`, `review`, `resena`, `opiniones`

Son los prospectos con mayor tasa de conversión: la página ya es una lista curada y añadir al cliente encaja de forma natural.

**Paso de filtrado:** tras etiquetar todos los prospectos, si `selected_link_types` no está vacío, elimina cualquier prospecto cuya `link_type_tag` (ignorando el paréntesis) no esté en `selected_link_types`.

Registro: `[INFO] [N] prospectos conservados tras el filtro de tipo de enlace ([selected_link_types]); [M] eliminados`

Si el filtro elimina todos los prospectos, detente:
"Todos los prospectos quedaron fuera por el filtro de tipo de enlace. Prueba a seleccionar más tipos o a aumentar la profundidad."

### 5F — Anotar cada prospecto

Para cada prospecto restante, arma la fila final:

| Columna | Origen | Notas |
|--------|--------|-------|
| `priority_rank` | posición en la lista ordenada | 1 = el mejor |
| `prospect_domain` | 4A | |
| `priority_score` | 5A | puntuación combinada 0–100 |
| `attainability_score` | 5B | 0–100, qué tan alcanzable es el enlace |
| `topical_relevance` | componente de 5A | 0–100, coincidencia temática con el cliente |
| `domain_rank` | tabla de 4C | puntuación de autoridad |
| `spam_score` | tabla de 4D | más bajo = más limpio |
| `links_to_competitors` | intersecciones de 4A | lista separada por comas de los competidores a los que enlaza este dominio |
| `competitor_count` | número de intersecciones | a cuántos de tus competidores respalda este dominio |
| `link_type` | tabla de 4E | "dofollow", "nofollow" o "mixed" |
| `link_type_tag` | 5E | tipo de enlace clasificado |
| `add_me_candidate` | 5E | true si es página de recursos o un listado con varios competidores |
| `first_seen_linking` | tabla de 4E | fecha más antigua en que este dominio enlazó a algún competidor |
| `sample_anchor` | 4F | ancla más común usada para el primer competidor al que enlaza |
| `outreach_note` | generada | ver abajo |

**Fórmula de la nota de outreach** (generada automáticamente, una frase, en español):
- Si `competitor_count >= 3`: "Enlaza a [N] de tus competidores: alta relevancia temática, prioridad alta de outreach."
- Si `domain_rank >= 70`: "Dominio de alta autoridad (rank [X]): merece un pitch personalizado."
- Si `link_type == "dofollow"` y `domain_rank >= 50`: "Enlace dofollow desde un sitio con autoridad: valor SEO directo."
- Por defecto: "Enlaza a [competitor]. Revisar manualmente."

---

## Paso 6 — Escribir el CSV

Escribe el archivo CSV con la herramienta Write en:
`[output_folder]/[client]-link-gap-[YYYYMMDD].csv`

Donde `[output_folder]` es lo que el usuario indicó en la Pregunta 7 del Paso 1, o la carpeta actual del proyecto si lo dejó en blanco.

El CSV debe tener esta fila de encabezado seguida de una fila por prospecto:
```
priority_rank,prospect_domain,priority_score,attainability_score,topical_relevance,domain_rank,spam_score,links_to_competitors,competitor_count,link_type,link_type_tag,add_me_candidate,first_seen_linking,sample_anchor,outreach_note
```

Ordena las filas por `link_type_tag` ascendente y, dentro de cada grupo de etiqueta, por `priority_score` descendente.

- `links_to_competitors`: enciérralo entre comillas si contiene comas
- Todos los campos con comas o comillas deben ir entrecomillados según RFC 4180
- Codificación: UTF-8

---

## Paso 7 — Entregar

Imprime directamente en el chat:

```
─────────────────────────────────────────────────
BRECHA DE BACKLINKS FRENTE A LA COMPETENCIA — [client_domain]
[run_date]
─────────────────────────────────────────────────

TAMAÑO DE LA BRECHA
  [total_gap_domains] dominios enlazan a tu competencia pero no a ti
  [after_filter] prospectos de calidad tras el filtro de spam (≤ [spam_threshold])
  los 200 mejores prospectos en el CSV, ordenados por puntuación de prioridad

POR TIPO DE ENLACE
  [por cada etiqueta presente en los prospectos finales — mostrar solo los tipos seleccionados, o todos si es "Todos":]
  [tag]          [N] prospectos
  ...
  [unknown]      [N] prospectos  ← mostrar solo si > 0

MATRIZ DE PRIORIDAD  (umbral de priority_score: 50 | umbral de viabilidad: 50)
  Valor alto + Viabilidad alta   →  [N] prospectos  ← empieza aquí
  Valor alto + Viabilidad baja   →  [N] prospectos  ← apuesta a largo plazo
  Valor bajo + Viabilidad alta   →  [N] prospectos  ← victorias rápidas si hay tiempo
  Valor bajo + Viabilidad baja   →  [N] prospectos  ← descartar

OPORTUNIDADES "AÑÁDEME"  ([N] en total — páginas que ya listan a la competencia)
  #   Dominio                   Punt.   DR   Enlaza a
  ──────────────────────────────────────────────────
  1.  [domain]                  [score] [dr] [competitors]
  2.  [domain]                  [score] [dr] [competitors]
  ... (hasta 5 filas, ordenadas por priority_score)

TOP 10 PROSPECTOS
  #   Dominio                   Punt.   DR   Enlaza a
  ──────────────────────────────────────────────────
  1.  [domain]                  [score] [dr] [competitors]
  2.  [domain]                  [score] [dr] [competitors]
  ... (hasta 10 filas)

DÓNDE ESTÁ LA BRECHA
  [comp1] — [N] dominios lo enlazan a él pero no a ti
  [comp2] — [N] dominios lo enlazan a él pero no a ti
  ...

CONCLUSIÓN
  [winning_competitor] tiene la mayor ventaja en enlaces, con [N] dominios de
  referencia exclusivos. Empieza el outreach con las 20 primeras filas del CSV:
  céntrate en Priority Score ≥ 60 con enlaces dofollow para el impacto más rápido en DR.

CSV: [csv_path]
[si run_broken_links: "Prospectos de enlaces rotos: [broken_link_csv_path] ([N] prospectos)"]
[si run_unlinked_mentions: "Menciones sin enlace: [unlinked_csv_path] ([N] dominios)"]

Datos SEO obtenidos mediante DataForSEO
─────────────────────────────────────────────────
```

**Traspaso al resto de la cadena SEO** — después del resumen, sugiere:

- **Faltan activos enlazables** (los prospectos enlazan a guías/herramientas/estudios de la competencia
  que el cliente no tiene; ver anclas de 4F y páginas caídas de 4G) → `keyword-fanout-map` para definir
  el activo que falta; en el informe se recomienda crearlo antes del outreach (el agente no lo redacta).
- **Dónde deben aterrizar los enlaces conseguidos** → `interlinking-builder`, para que las páginas que
  reciban nuevos backlinks transmitan autoridad a las páginas de negocio.
- **Competidores de `site-brief.md` desactualizados** (el descubrimiento automático encontró otros) → ofrece
  actualizar `### Competidores` del brief mediante `site-brief-builder`.

---

## Gestión de errores

| Situación | Acción |
|-----------|--------|
| 4A devuelve 0 prospectos tras el filtro de modo | Detente. "No se encontraron prospectos con el umbral de coincidencia actual (≥[min_competitor_overlap] competidores). Prueba a cambiar al modo Amplio o a añadir más competidores." |
| 4A devuelve 0 prospectos en modo Amplio | Detente. "No se encontró brecha de enlaces: puede que [client] ya tenga enlaces de las mismas fuentes que estos competidores. Prueba a añadir más competidores o comprueba que los dominios sean correctos." |
| 4A devuelve 401 | Detente de inmediato. "Conecta o vuelve a autenticar el MCP de DataForSEO y vuelve a intentarlo." |
| Un endpoint concreto falla (no 401) | Registra `[WARN]`, deja ese campo como null/unknown en las filas afectadas y continúa |
| 401 de DataForSEO en cualquier llamada | Detente de inmediato. "Conecta o vuelve a autenticar el MCP de DataForSEO y vuelve a intentarlo." |
| Todos los prospectos filtrados por spam | Detente. "Los [N] prospectos tenían un spam score por encima de [threshold]. Prueba a subir el umbral o a añadir competidores con perfiles de enlaces más limpios." |
| Todos los prospectos filtrados por tipo de enlace | Detente. "Todos los prospectos quedaron fuera por el filtro de tipo de enlace ([selected_link_types]). Prueba a seleccionar más tipos o a aumentar la profundidad." |
| Falla la escritura del CSV | Indica al usuario la ruta exacta y el error, y pregunta si quiere reintentar |
| 4G no encuentra páginas rotas | Registra `[INFO] Módulo de enlaces rotos: no se encontraron páginas caídas de la competencia` y omite el CSV |
| 4H no encuentra menciones sin enlace | Registra `[INFO] Módulo de menciones sin enlace: no se encontraron resultados` y omite el CSV |
