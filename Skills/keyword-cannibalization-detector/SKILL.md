---
name: keyword-cannibalization-detector
description: >
  Detecta canibalización de keywords real: un mismo sitio que posiciona más de una de sus
  propias páginas para una consulta. Usa este skill siempre que el usuario diga cosas como
  "canibalización de keywords", "mis páginas compiten entre sí", "mis páginas compiten por
  la misma keyword", "dos de mis páginas posicionan para un mismo término", "auditoría o
  revisión de canibalización", "qué páginas mías compiten", "estoy repartiendo autoridad",
  "debería consolidar estas páginas", "por qué posicionan dos URLs para X", o pida revisar
  una lista de keywords en busca de autocompetencia. Revisa cada keyword contra la SERP de
  Google en vivo (nunca una base de datos desactualizada) y une las URLs del dominio que
  posicionan en capturas en vivo e históricas para detectar páginas que compiten a lo largo
  del tiempo. Ordena los conflictos por valor estimado en riesgo y entrega un informe PDF
  priorizado más una lista de trabajo en CSV.
---

# Detector de canibalización de keywords

Todo el valor de este skill está en *no señalar como canibalización lo que no lo es*. Que
dos páginas aparezcan para una keyword es normal y suele ser inofensivo. La canibalización
real es: **el dominio tiene más de una página propia compitiendo por una misma consulta**.
Y como el Google actual suele mostrar una sola URL por dominio en cada SERP, la señal suele
ser que Google *alterna* qué página posiciona según la búsqueda y la fecha, sin dejar que
ninguna se consolide. Este skill lo detecta revisando la SERP **en vivo** de cada keyword y
uniendo las URLs del dominio en capturas en vivo + históricas, leídas **a través** de la
intención de la keyword y el tipo de página, y luego valoradas por el valor en riesgo. El
estado de posicionamiento siempre se respalda con datos en vivo, nunca con una base de datos.

---

**DIRECTIVA DE EJECUCIÓN: LEE ESTO PRIMERO**

Este skill es un protocolo estricto. Sigue cada paso exactamente como está escrito.

- **No te saltes pasos.** Cada paso existe por una razón. Si un paso dice "espera la respuesta del usuario", espera.
- **No sustituyas endpoints.** Usa solo los tipos de endpoint indicados. No llames a ninguna otra herramienta de DataForSEO.
- **No inventes datos.** Si un endpoint no devuelve datos, regístralo y continúa; nunca estimes ni supongas valores.
- **No añadas extras no pedidos.** Nada de secciones adicionales, recomendaciones extra fuera del formato de salida definido ni herramientas más allá de las especificadas.
- **Si algo no está claro**, vuelve a leer el paso correspondiente. No improvises.

---

## Qué produce este skill

| Salida | Qué es |
|--------|--------|
| `[domain]_cannibalization_[YYYYMMDD].pdf` | Informe de diagnóstico: recuentos de resumen, una tabla de conflictos ordenada por prioridad y una sección por cada keyword señalada con veredicto, motivo y solución en lenguaje claro |
| `[domain]_cannibalization_[YYYYMMDD].csv` | Lista de trabajo accionable: una fila por keyword candidata, con posiciones, tipos de página, veredicto, clics/valor en riesgo, motivo y una solución concreta recomendada |
| Resumen en el chat | Recuentos principales y los conflictos más importantes por valor en riesgo, mostrados en el chat |

## Cómo se reparte el trabajo (lee esto)

La **lógica de diagnóstico vive en el código**, no en tu cabeza. Tú traes los datos de
DataForSEO, se los pasas a dos scripts incluidos e interpretas el resultado. Es deliberado:
la matriz de veredictos, las cuentas de CTR/valor, el deduplicado y las reglas de tipo de
página son deterministas y tienen tests unitarios (`scripts/test_core.py`), así que la misma
SERP siempre da el mismo veredicto.

- `scripts/cannibalization.py analyze <fetched.json> <data.json>`: el motor. Lee los datos
  que trajiste y escribe el JSON de análisis **y la lista de trabajo en CSV**.
- `scripts/build_report.py <data.json>`: genera el PDF a partir de ese JSON de análisis.

Tu trabajo: recoger los datos de entrada, repartir la descarga de SERPs entre **subagentes**
que devuelvan solo el extracto compacto, armar un único `fetched.json`, ejecutar los dos
scripts y pulir la redacción en lenguaje claro donde el criterio ayude. No recalcules a mano
veredictos, prioridades ni gravedad: eso es cosa del núcleo.

**Mantener la memoria plana: la regla central.** Las respuestas crudas de DataForSEO son
grandes (una SERP en vivo con profundidad 100 ocupa decenas de KB y casi todo, AI Overview,
People Also Ask, vídeos, búsquedas relacionadas, metadatos por elemento, no se usa en el
informe) y **nunca deben entrar en tu contexto (el del orquestador).** En su lugar, descarga
y parsea **dentro de un subagente**: el subagente llama a la(s) herramienta(s) de SERP, pasa
`items[]` a la función incluida `extract_domain_urls()` y devuelve solo
`keyword → [(url, position)]` con los resultados orgánicos del dominio objetivo. La respuesta
grande nace y muere en el subagente; tu contexto crece solo con el extracto diminuto, así que
el pico de memoria se mantiene más o menos constante tanto si la lista tiene diez keywords
como diez mil. Nota sobre el formato de respuesta: los resultados están en `items[]` de
primer nivel; el `rank_group` de un item `organic` es su posición orgánica (1, 2, 3…) y
`rank_absolute` cuenta también los bloques de shopping u otros que haya encima. El motor usa
`rank_group`.

---

## Requisitos previos

- **Debe estar conectado un conector de DataForSEO.** Si una llamada devuelve un 401 / error
  de credenciales, detente: "Conecta y autentica DataForSEO y vuelve a intentarlo."
- **Python con `reportlab`** para el PDF (`pip install reportlab` si falta). El núcleo y el
  CSV solo necesitan la biblioteca estándar.
- **En este equipo Windows, ejecuta los scripts con `py`** (p. ej.
  `py scripts/cannibalization.py …`): aquí `python` / `python3` son accesos directos de la
  Microsoft Store. `reportlab` ya está instalado.

## Elegir el conector: V1 o V3 (haz esto primero)

Puede haber **dos** conectores MCP de DataForSEO disponibles: uno antiguo, **V1**, y uno más
nuevo, **V3**. Antes de cualquier llamada, revisa tus herramientas disponibles y decide cuál
usar. Esta elección **no** cambia la lógica de detección, solo dónde se llaman los mismos
endpoints:

- Si **V1 y V3 están conectados → usa V3** para todas las llamadas a DataForSEO del análisis.
- Si **solo hay uno conectado → usa ese.**
- **Nunca mezcles** conectores en un mismo análisis y **nunca fijes un prefijo de servidor**
  en el código: el prefijo cambia según el conector y la sesión. Identifica cada herramienta
  por la *función* de su endpoint, no por su prefijo.
- Anota el conector elegido en el registro del análisis y en la línea de alcance del informe
  (p. ej. "Conector DataForSEO: V3").

Los dos conectores llaman a los **mismos** endpoints de forma distinta, pero devuelven la
**misma** respuesta (un `items[]` plano; los items orgánicos traen `url` + `rank_group`), así
que el motor y `extract_domain_urls()` no cambian en ningún caso. Los nombres de endpoint de
este skill son **funciones**, no nombres fijos de herramientas:

- **V1**: una herramienta con nombre por endpoint, p. ej.
  `serp_organic_live_advanced({keyword, location_name, language_code, depth})`.
- **V3**: una única herramienta genérica `api_request`; el endpoint se elige con `path` y el
  cuerpo se pasa como **array de objetos de tarea**, p. ej.
  `api_request({method:"POST", path:"/v3/serp/google/organic/live/advanced",
  data:[{keyword, location_name, language_code, depth}]})`. V3 también tiene `docs_search`
  para buscar cualquier ruta y admite la SERP `/regular`, más ligera.

Consulta `references/endpoints.md` → "Dos convenciones de llamada" para ver el mapa completo
herramienta V1 ⇄ ruta V3. Los campos que necesita el motor son idénticos en ambos (`url` +
`rank_group` orgánicos, `date` de la captura, `label` + `probability` de intención,
`search_volume`, `cpc`); si V3 llegara a renombrar un campo, mapéalo a lo que espera el motor,
no cambies el motor.

---

## Paso 0: Leer los archivos de la cadena SEO (site-brief.md, 01-keyword-map.csv)

Este skill forma parte de la cadena SEO del usuario (`site-brief-builder` →
`keyword-fanout-map` → `arquitectura-web-seo` /
`interlinking-builder`). Antes de preguntar nada, busca estos archivos en el directorio de
trabajo / Proyecto y rellena con ellos los datos de entrada. Pregunta solo lo del Paso 1 cuya
respuesta todavía falte.

- **`site-brief.md`** (de `site-brief-builder`):
  - `Dominio:` → P1 Dominio (normalízalo según el Paso 2).
  - `País (location_code):` (`SEARCH_LOCATION_CODE`) e `Idioma (language_code):`
    (`SEARCH_LANGUAGE_CODE`) → P3. El conector V1 (`dfs-mcp`) solo acepta `location_name`
    (nombre del país en inglés), no el código numérico: mapéalo con la tabla de abajo; V3
    (`api_request`) acepta `location_code` directamente. Si el código no está en la tabla o
    un campo dice `⚠️ FALTA DATO`, haz la P3 (o busca el nombre con
    `kw_data_google_ads_locations`); nunca lo adivines.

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
  - Servicios / secciones listados en el brief → úsalos para preparar un borrador del mapa
    de tipos de página de la P5.
- **`01-keyword-map.csv`** (de `keyword-fanout-map`, columnas
  `cluster,keyword,intent,role,search_volume,ai_search_volume,competition,cpc`):
  ofrécelo como lista de keywords de la P2. Por defecto toma las filas con `role` = primary o
  secondary (omite `skip`). Reutiliza su `intent`, `search_volume` y `cpc` solo como
  referencia: igualmente haz las llamadas en vivo de los Pasos 4–6, porque el estado de
  posicionamiento debe salir de SERPs en vivo. La columna `cluster` te dice qué keywords
  *debían* compartir una misma URL: dos URLs del dominio para keywords del **mismo** cluster
  son una señal fuerte de canibalización.

Muestra lo que rellenaste en un solo bloque ("De site-brief.md: dominio …, ubicación …,
idioma …; de 01-keyword-map.csv: N keywords") y deja que el usuario lo corrija. Si no existe
ninguno de los dos archivos, menciona una sola vez que `site-brief-builder` puede crear el
brief y continúa con el Paso 1 normalmente.

## Paso 1: Recoger los datos de entrada

Haz estas preguntas **de una en una**, esperando respuesta antes de la siguiente (omite las
que ya se rellenaron en el Paso 0).

**P1 — Dominio:**
```
Dominio objetivo (dominio raíz, sin https:// ni www; p. ej. "acme.com"):
```

**P2 — Keywords:**
```
Keywords a revisar: una por línea, separadas por comas, o la ruta a un archivo .txt/.csv
de keywords (una por línea). Son las consultas en las que quieres comprobar si hay
canibalización.
```

**P3 — Ubicación e idioma:**
```
Ubicación e idioma de la SERP (p. ej. "Spain / Spanish", "Mexico / Spanish",
"California,United States / English"):
```

**P4 — Alcance de subdominios:**
```
¿Incluyo los subdominios (p. ej. docs.acme.com, help.acme.com) como parte del mismo sitio,
o solo el dominio raíz? [solo-raíz / incluir-subdominios] (por defecto: solo-raíz):
```

**P5 — Mapa de tipos de página (opcional pero recomendado):**
```
Opcional: un mapa ruta→tipo para que los tipos de página sean exactos y no estimados, p. ej.
  /apis/* = commercial, /pricing* = commercial, /blog/* = informational
Pulsa Enter para omitirlo: deduciré los tipos a partir de las señales de la SERP y los slugs
(y puedo preparar un borrador del mapa a partir de tus páginas principales).
```

**P6 — Carpeta de salida:**
```
¿Dónde guardo el informe y el CSV? Pulsa Enter para usar la carpeta del proyecto actual,
o escribe una ruta:
```

---

## Paso 2: Validar y normalizar

| Campo | Regla |
|-------|-------|
| Dominio | Quita `https://`, `www.` y la `/` final. Pásalo a minúsculas. Si aún tiene una ruta o espacios, detente y pregunta. |
| Keywords | Recorta cada una; descarta vacías y duplicados exactos (sin distinguir mayúsculas). Informa el número tras deduplicar. Si te dieron un archivo, léelo. Si hay >200 keywords, avisa del coste y confirma antes de seguir. |
| Ubicación | Conviértela al formato `location_name` de DataForSEO (separado por comas, de lo más específico a lo más general). |
| Idioma | Mapéalo a un `language_code` de dos letras (Spanish→`es`, English→`en`, etc.). `search_intent` solo admite un conjunto fijo de idiomas (ver `references/endpoints.md`); si no lo admite, ejecuta la intención en `en` y anótalo. |

---

## Paso 3: Confirmar el alcance (control de gasto)

Muestra este bloque de alcance (también será la etiqueta de alcance del informe) y luego pide
confirmación con `AskUserQuestion`. Los créditos de la API no son una limitación: este control
es sobre el alcance, no sobre el gasto.

```
------------------------------------------------------
CANIBALIZACIÓN DE KEYWORDS: revisar antes de ejecutar
------------------------------------------------------
Dominio:     [domain]  (subdominios: [solo raíz / incluidos])
Keywords:    [N] (tras deduplicar)
Ubicación(es):[location_name(s)]        Idioma: [language_code]
Conector:    [V1 / V3]   (se prefiere V3 si ambos están conectados)
Fecha/hora:  [hora del análisis en ISO8601]
Salida:      [output_folder o "carpeta del proyecto actual"]

PLAN  (primero en vivo, a lo largo del tiempo; los créditos no son una limitación)
  SERP en vivo, profundidad 100:    todas las keywords ([N])   ← fuente de verdad
  SERPs históricas:                 keywords que posicionan    ← señal de alternancia en el tiempo
  Intención de búsqueda (en lote):  1
  Volumen + CPC (en lote):          1
  Toda la descarga y el parseo de SERPs se hace en subagentes; solo vuelve (url, posición).
------------------------------------------------------
```

Usa `AskUserQuestion`: "¿Ejecuto el análisis?" → "Sí, ejecutar" / "No, cancelar".
**No** hagas ninguna llamada a la API hasta que el usuario elija "Sí, ejecutar". Admite **una
o varias** ubicaciones objetivo (repite la detección por ubicación); etiqueta siempre la
salida con la(s) ubicación(es), el idioma, el alcance raíz o subdominios y la fecha/hora
indicada arriba.

---

## Paso 4: SERP en vivo para cada keyword (repartida entre subagentes)

El estado de posicionamiento sale **solo** de la SERP en vivo, nunca de una estimación de la
base de datos de Labs. Revisa **todas** las keywords de entrada; no hay ningún paso de triaje
para saltarse alguna (los créditos no son una limitación y, de todos modos, la base de datos
no sería fiable para saber si algo posiciona).

Divide la lista de keywords en bloques y lanza **un subagente por bloque**. Dale a cada
subagente esta tarea (con esta intención literal):

> Para cada keyword, llama al endpoint de SERP orgánica en vivo **del conector que elegí
> (V1/V3)** con `depth: 100`, el `location_name` y el `language_code` indicados. V1:
> `serp_organic_live_advanced({...})`; V3:
> `api_request({method:"POST", path:"/v3/serp/google/organic/live/advanced", data:[{...}]})`.
> Pasa el `items[]` de la respuesta a
> `extract_domain_urls(items, domain, include_subdomains, url_map)` de
> `scripts/cannibalization.py`. Devuelve **solo** una lista JSON compacta:
> `[{ "keyword": ..., "urls": [{"url","position","type"}] }, ...]` con los resultados
> orgánicos del dominio objetivo. **No** devuelvas la SERP cruda, AI Overview, PAA, vídeos ni
> ningún otro elemento. Si la SERP de una keyword da error (distinto de 401), devuélvela con
> `"urls": []` y una nota `"error"`; un 401 aborta.

Las respuestas grandes se quedan dentro de los subagentes; a ti solo vuelven las listas
compactas de `(url, position)`. Aquí se usa `depth: 100` (no una confirmación superficial)
para capturar las páginas profundas y cualquier grupo apilado del mismo dominio para la unión
en el tiempo. Registra cualquier keyword que el subagente haya omitido o recortado; nunca
descartes resultados en silencio.

Una keyword cuya SERP en vivo muestra el dominio **en cualquier posición** es *posiciona-aquí*;
pásala al Paso 5. Una keyword en la que el dominio no aparece en el top 100 en vivo es,
efectivamente, `not ranking` (no posiciona).

---

## Paso 5: SERPs históricas para la señal de alternancia (también repartidas)

Como Google suele mostrar una URL por dominio en cada SERP, una sola captura en vivo
subdetecta la competencia entre varias páginas. Para cada keyword *posiciona-aquí*, trae SERPs
históricas y une las URLs del dominio en el tiempo. Reparte esto entre subagentes del mismo
modo:

> Para cada keyword, llama al endpoint de SERPs históricas **del conector que elegí (V1/V3)**
> (V1: `dataforseo_labs_google_historical_serps({...})`; V3:
> `api_request({method:"POST", path:"/v3/dataforseo_labs/google/historical_serps/live", data:[{...}]})`)
> con `date_from`/`date_to` abarcando unos 6–12 meses, `location_name` a nivel de país y
> `language_code`. La respuesta es una lista de capturas con fecha; cada captura tiene un
> `datetime` y su propio `items[]` anidado. **En V3** esos items incluyen `url` +
> `rank_group`, así que pasa el `items[]` de cada captura a `extract_domain_urls` y emite una
> observación por captura con el `datetime` de la captura como fecha. **En V1** los items
> **no tienen `url`** (solo `domain`/`title`/`rank_absolute`): no se pueden resolver las
> páginas, así que omite el histórico en V1 y apóyate en la observación en vivo. Ver
> `endpoints.md` §histórico. Ejecuta `extract_domain_urls` y devuelve **solo**
> `[{ "keyword": ..., "observations": [{"date","urls":[{"url","position"}]}] }, ...]`.
> Descarta todo lo demás.

Combina las observaciones históricas de cada keyword con su observación en vivo (etiqueta la
de en vivo como `"date": "live"`). El resultado por keyword es un conjunto de capturas con
fecha: justo lo que el motor une para ver si el dominio tiene varias páginas y si Google
**alterna** entre ellas. Si `historical_serps` no devuelve nada para una keyword, sigue solo con
la observación en vivo (el motor funciona igual; simplemente no se puede confirmar la
alternancia).

---

## Paso 6: Enriquecer las keywords que posicionan (dos llamadas en lote)

Para las keywords *posiciona-aquí*, en lote:

**6A — Intención:** `dataforseo_labs_search_intent` (`language_code`). Guarda el
`keyword_intent.label` **y la `probability`** de cada keyword: el motor necesita la
probabilidad para decidir si una página comercial que posiciona anula una etiqueta de
intención débil.

**6B — Volumen + CPC:** `kw_data_google_ads_search_volume` (`location_name`, `language_code`).
Guarda `search_volume` **y `cpc`**: el CPC hace subir en la prioridad los términos de alto
valor y bajo volumen. (Si el volumen/CPC ya vino en un campo de la SERP o en `keyword_info`,
reutilízalo.)

**Los tipos de página** no requieren llamadas extra por defecto: el mapa de URLs (Paso 1, P5)
más los patrones de slug cubren la mayoría de las URLs. Solo si una URL en competencia sigue
siendo `ambiguous` puedes gastar en ella una llamada a `on_page_instant_pages`. Ver
`references/decision-matrix.md` §2.

---

## Paso 7: Ejecutar el motor

Arma un único `fetched.json` y deja que el núcleo haga todo el diagnóstico (veredictos,
cuentas de CTR/valor, deduplicado, prioridad, CSV). **No calcules tú veredictos, brechas ni
prioridades.**

Formato de `fetched.json`: cada keyword lleva sus **observations** (los extractos compactos
de los Pasos 4–5, en vivo + históricos):
```json
{
  "meta": {
    "domain": "acme.io", "date": "YYYY-MM-DD",
    "location": "[location_name]", "language": "[language_code]",
    "include_subdomains": false,
    "url_map": {"/apis/*": "commercial", "/blog/*": "informational"},
    "out_path": "[folder]/acme.io_cannibalization_YYYYMMDD.pdf",
    "csv_out":  "[folder]/acme.io_cannibalization_YYYYMMDD.csv"
  },
  "keywords": [
    {
      "keyword": "api seo",
      "observations": [
        {"date": "live",    "urls": [{"url": "https://acme.io/apis/seo", "position": 5}]},
        {"date": "2026-04", "urls": [{"url": "https://acme.io/blog/que-es-una-api-seo", "position": 8}]}
      ],
      "intent_label": "informational", "intent_probability": 0.60,
      "search_volume": 40, "cpc": 28.0
    }
  ]
}
```
(Cada observación puede llevar en su lugar los `serp_items` crudos y el motor los extraerá,
pero es preferible pasar las `urls` ya parseadas para que nada grande pase por tu contexto.)
Luego ejecuta:
```bash
py scripts/cannibalization.py analyze fetched.json data.json
```
Escribe `data.json` (el análisis) **y la lista de trabajo en CSV** (`meta.csv_out`). Lee
`data.json` para obtener los veredictos, `n_pages`, `rotating`, `best_pos`, `clicks_at_risk`,
`value_at_risk`, el orden de prioridad y los motivos de cada caso.

El núcleo emite textos de `reason` / `recommendation` sólidos y anclados en los datos, ya en
español. Puedes **pulir su redacción** para el informe (p. ej. señalar que es una SERP de
marca, o que una pareja categoría + producto debería diferenciarse en lugar de fusionarse),
pero **no** cambies el veredicto ni las cifras.

Los valores de `verdict` en `data.json` y en el CSV son claves internas en inglés; al
mostrarlos en el chat usa siempre su etiqueta en español:

| Valor interno | Etiqueta visible |
|---|---|
| `strong candidate` | Candidato fuerte |
| `investigate` | Investigar |
| `harmless overlap` | Solapamiento inofensivo |

---

## Paso 8: Lista de trabajo en CSV (ya escrita)

El CSV lo genera el Paso 7 en `meta.csv_out`. Columnas: prioridad, keyword, intenciones,
volumen, CPC, clics/valor en riesgo, veredicto, n_pages, rotating, rotation_count,
n_snapshots, best_pos, las dos páginas (url/posición/tipo), todas las URLs del dominio vistas
en el tiempo, motivo y acción recomendada. No hay que armar nada a mano: solo confirma que
existe.

---

## Paso 9: Generar el informe PDF

```bash
py scripts/build_report.py data.json
```
Genera el PDF en `meta.out_path`, en español: un bloque de resumen (revisadas; recuentos de
limpias / candidato fuerte / investigar / solapamiento inofensivo), una tabla de prioridad
ordenada por **valor en riesgo** y luego una sección por cada keyword señalada (candidato
fuerte o investigar) con todas las URLs del mismo dominio con su posición y tipo de página,
la intención, los clics/valor en riesgo, el veredicto, el motivo y la solución. Pie de página:
"Datos: DataForSEO". Si falta `reportlab` y no se puede instalar, escribe como alternativa un
`.html` autocontenido con las mismas secciones e infórmaselo al usuario.

---

## Paso 10: Entregar en el chat

Muestra:
```
─────────────────────────────────────────────────
CANIBALIZACIÓN DE KEYWORDS — [domain]   [run_date]
─────────────────────────────────────────────────
REVISADAS  (alcance: [ubicación] · [idioma] · [solo raíz/subdominios] · [fecha/hora])
  [N] keywords · [C] limpias (≤1 página) · [X] con ≥2 páginas compitiendo en el tiempo

VEREDICTOS
  candidato fuerte: [s]   investigar: [i]   solapamiento inofensivo: [h]

CONFLICTOS PRINCIPALES (por valor en riesgo)
  #  keyword                intención   mejor  páginas         valor/mes  veredicto         solución
  ──────────────────────────────────────────────────────────────────────────────────────────────
  1. [keyword]              comercial   #4     3 alternando    $315       candidato fuerte  diferenciar
  2. ...

CONCLUSIÓN
  [1–2 frases: dónde se está perdiendo el dinero de verdad y qué hacer primero]

Informe: [pdf_path]
CSV:     [csv_path]

Datos: DataForSEO
─────────────────────────────────────────────────
```
Toma estas cifras de `data.json` (`summary`, `flagged[].value_at_risk`); no las recalcules.

### Pasar el relevo al resto de la cadena SEO

Cierra la entrega indicando el siguiente skill para cada tipo de solución del CSV:

- **Fusionar / consolidar / 301 / reorientar secciones** → `arquitectura-web-seo` (pásale el
  CSV; se encarga del árbol de URLs, el mapa de redirecciones y la regla "un cluster = una
  intención = una URL").
- **Reapuntar los enlaces internos a la URL ganadora / corregir anchors** →
  `interlinking-builder` (dale las URLs ganadora y perdedora de cada keyword).
- **Reescribir o diferenciar la página perdedora** → acción del informe: qué página, qué
  intención debe cubrir y en qué se diferencia de la ganadora (el agente no la redacta).
- **Keywords para las que no posiciona ninguna página** → `keyword-fanout-map` para definir
  la página que falta (hueco de contenido), no como solución de canibalización.

---

## Manejo de errores

| Situación | Acción |
|-----------|--------|
| 401 de DataForSEO en cualquier llamada | Detente de inmediato. "Conecta o vuelve a autenticar DataForSEO y reintenta." |
| Ninguna keyword posiciona el dominio en el top 100 en vivo | Termina limpiamente: "Ninguna de las [N] keywords posiciona [domain] en vivo: no puede haber canibalización. Es una buena señal." Igualmente genera el informe/CSV con el resumen limpio. |
| Falla una SERP en vivo (no 401) | El subagente devuelve esa keyword con `urls: []` + una nota `error`; regístralo y continúa. Nunca recortes en silencio. |
| `historical_serps` vacío para una keyword | Sigue solo con la observación en vivo; anota que no se pudo confirmar la alternancia. |
| Ninguna keyword tiene ≥2 páginas compitiendo en el tiempo | Termina limpiamente: cada keyword que posiciona lo hace con una sola página. Genera el informe/CSV con el resumen limpio. |
| Idioma no admitido por `search_intent` | Ejecútalo en `en` y pon `intent_lang_fallback: true` en `meta`. |
| `on_page_instant_pages` falla para una URL | Conserva la mejor estimación de la heurística; el núcleo marca los tipos no resueltos como `ambiguous`. |
| Falta `reportlab` y pip está bloqueado | Escribe el informe alternativo en `.html` e infórmaselo al usuario. |

---

## Archivos de referencia y scripts

- `references/decision-matrix.md`: cómo decide el motor: clasificación del tipo de página,
  el modelo de unión en el tiempo + veredicto por alternancia, veredicto→recomendación y la
  prioridad por valor en riesgo. **Léelo antes de interpretar resultados.**
- `references/endpoints.md`: el plan de endpoints (primero en vivo, a lo largo del tiempo),
  parámetros/campos exactos, la regla de parseo en subagentes y la lista de idiomas de
  `search_intent`.
- `scripts/cannibalization.py`: el motor determinista (análisis + CSV). Fuente de verdad de
  los veredictos; comportamiento fijado por `scripts/test_core.py`.
- `scripts/build_report.py`: generador del PDF (ver su docstring FORMATO DE DATOS).
