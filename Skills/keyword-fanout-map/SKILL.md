---
name: keyword-fanout-map
description: Úsalo para investigación de keywords: convierte una keyword semilla, un tipo de negocio o un tema en un mapa de keywords agrupado por intención, con volúmenes de búsqueda reales, volumen de búsqueda en IA y las preguntas fan-out que una página debe responder. Lee site-brief.md si existe; alimenta a arquitectura-web-seo y a la fase de cobertura de la auditoría. Palabras gatillo: "investigación de keywords", "mapa de keywords", "qué keyword atacar", "preguntas fan-out", "buscar keywords para una página", "sobre qué escribir", "clusterizar keywords por SERP".
---

# Mapa de keywords y fan-out

El paso de investigación de keywords de la cadena de contenido. Lee `site-brief.md`
(voz, mercado, competidores) y produce `01-keyword-map.csv`, que `arquitectura-web-seo`
usa para definir la estructura de URLs y que la auditoría usa para comprobar si cada money
page responde las preguntas del comprador. Nada más adelante en la cadena tiene que volver a indicar la keyword ni el mercado.

## Antes de empezar

**Obligatorio: el conector de DataForSEO.** Sin él no hay volúmenes de búsqueda reales
y este skill estaría adivinando, lo cual es peor que inútil porque las suposiciones
parecen datos.

Comprueba que haya una herramienta de DataForSEO. Si no la hay, detente y di:

> Este skill necesita datos de búsqueda reales. Conecta primero DataForSEO:
> Personalizar → Conectores → Añadir conector personalizado → `https://mcp.dataforseo.com/mcp`
> → Conectar → aprobar. Lleva más o menos un minuto; después vuelve a ejecutarlo.

**Lee también `site-brief.md`** del proyecto. Toma `SEARCH_LOCATION_CODE` y
`SEARCH_LANGUAGE_CODE` (el código numérico de país de DataForSEO y el código de idioma
de 2 letras), además del área de servicio, la lista de servicios y los competidores.
Pasa esos dos códigos tal cual a las llamadas de DataForSEO; no traduzcas tú un nombre
de país.

País e idioma dependen de cada cliente y nunca se suponen. Este skill atiende clientes
de cualquier país, así que no tiene un mercado por defecto. Si falta `site-brief.md`,
dilo y ofrece ejecutar primero `site-brief-builder`. Puedes continuar sin él, pero
entonces debes preguntar explícitamente el país y el idioma, convertirlos a los códigos
de DataForSEO y advertir que los volúmenes solo son correctos para los valores indicados.
Nunca recurras a un país fijo en el código.

## Entrada

Una keyword semilla, o un tipo de negocio más una ubicación, o solo un tema. Si el
usuario no te da nada, propón tres semillas a partir de la lista de servicios del brief.

## Proceso

### Paso 1 — Expandir

Usa el conector de DataForSEO. Los endpoints que necesitas, por ruta de la API:

- `dataforseo_labs/google/keyword_ideas` — la expansión principal
- `dataforseo_labs/google/related_keywords` — vecinos semánticos
- `keywords_data/google_ads/search_volume` — volumen, CPC, competencia
- `ai_optimization/ai_keyword_data/keyword_data` — volumen de búsqueda en IA, es decir,
  con qué frecuencia la gente escribe esto en un LLM en lugar de en un buscador
- `serp/google/organic` — quién posiciona ahora (opcional, pero mejora el informe)

Los nombres de las herramientas del conector corresponden a estas rutas. Elige la
herramienta adecuada por su descripción en lugar de suponer un nombre exacto.

Pasa siempre la ubicación y el idioma del brief. Nunca uses Estados Unidos por defecto
solo porque es cómodo.

### Paso 2 — Filtrar, agrupar y después asignar roles

**2a. Filtrar.** Descarta: keywords con volumen cero y volumen de IA cero, errores
ortográficos evidentes y términos de marca de los competidores. Filtra ANTES de
agrupar: agrupar cuesta una llamada de SERP por cada keyword que sobrevive, así que
cada keyword basura que eliminas aquí es dinero que ahorras en el paso siguiente.

**2b. Agrupar por solapamiento de SERP.** No agrupes a ojo según qué palabras se
parecen. Pregúntale a la SERP. Dos keywords van en la misma página cuando Google
devuelve las mismas URLs para ambas: es Google diciéndote que las lee como una misma
intención.

Para cada keyword que sobrevive, obtén sus 10 primeros resultados orgánicos con
`serp/google/organic` (la herramienta `serp_organic_live_advanced`). Reúne las URLs de
resultados por keyword y pásaselas al script de agrupación:

```
py scripts/cluster.py serp.json 02-clusters.json --threshold 3
```

Estructura de `serp.json`:

```json
{
  "threshold": 3,
  "ignore_domains": ["youtube.com", "facebook.com", "wikipedia.org"],
  "keywords": [
    { "keyword": "...", "volume": 1300, "ai_volume": 40,
      "urls": ["https://...", "https://..."] }
  ]
}
```

Cómo leer el resultado:
- El `head` de cada clúster es la keyword con más volumen dentro de él: es la candidata
  a principal de la página. El resto son secundarias o de apoyo para LA MISMA página.
- `threshold` es la cantidad de URLs compartidas necesaria para entrar en un clúster.
  3 es un valor por defecto razonable. Si lo bajas, los clústeres se inflan hasta formar
  una sola masa; si lo subes, todo se divide en clústeres de una sola keyword. Calíbralo
  con los datos reales; no lo trates como una ley.
- `ignore_domains` excluye dominios omnipresentes (grandes directorios, redes sociales,
  wikis) del cálculo de solapamiento, para que un sitio que posiciona para todo no
  pegue keywords sin relación. **Con keywords de intención local esto importa más**:
  la SERP orgánica está contaminada por el map pack y los directorios, así que el
  solapamiento es más ruidoso. Excluye los agregadores evidentes y toma los clústeres
  hiperlocales con cautela.
- Todo lo que el script deja como clúster de una sola keyword con una advertencia no
  tenía URLs utilizables. Eso es "desconocido", no "sin clúster": dilo, no lo fusiones
  en silencio.

**Nota de costos.** El endpoint de SERP es la llamada más cara de este skill (método
Live, aproximadamente 0,002 USD por keyword en el momento de escribir esto; verifica el
precio actual). Justamente por eso 2a va primero. Un mapa de 100 keywords cuesta unos
0,20 USD; no hagas llamadas de SERP sobre keywords que ya filtraste.

**2c. Etiquetar la intención y asignar roles.** Ahora etiqueta cada keyword con una
intención:

- `informational` (informacional) — quiere entender ("qué es", "cómo funciona")
- `commercial` (comercial) — compara antes de comprar ("mejor", "vs", "opiniones")
- `transactional` (transaccional) — lista para actuar ("cerca de mí", "reservar", "comprar", "precio")
- `navigational` (navegacional) — busca una marca concreta

Después asigna a cada keyword un **rol**:

- `primary` (principal) — exactamente una. El tema del H1.
- `secondary` (secundaria) — merece su propio H2.
- `support` (apoyo) — úsala con naturalidad en el cuerpo del texto.
- `skip` (descartar) — tema correcto, intención equivocada para esta página. Mantenla
  visible para que el usuario vea que se consideró y se rechazó, y no que se pasó por alto.

En el CSV, los valores de intención y de rol se escriben con el identificador en inglés
(`informational`, `primary`, etc.), porque otros skills los leen así. En el HTML puedes
mostrar la etiqueta en español.

**Elige la principal por coincidencia de intención, no solo por volumen.** Una keyword
informacional de 2.400 búsquedas al mes es la principal equivocada para una página de
servicio, y elegirla es el error más común en la investigación de keywords.

Agrupar por solapamiento de SERP lo resuelve casi siempre por ti: un clúster bien
formado es homogéneo en intención (misma SERP = misma intención), así que su head (la
keyword de mayor volumen) casi siempre es la principal correcta. La regla de intención
ahora actúa en dos lugares: al elegir QUÉ clúster se convierte en esta página, y en el
caso límite de un clúster que mezcla intenciones porque el umbral era demasiado laxo.
Si el head de un clúster no coincide con la intención de la página, esa es la señal
para endurecer el umbral o dividirlo a mano, no para reemplazar el head en silencio.

### Paso 3 — Preguntas fan-out

Obtén las consultas de seguimiento en las que los motores de IA expanden este tema:

- `ai_optimization/llm_mentions` para las consultas fan-out asociadas al tema
- el bloque "Otras preguntas de los usuarios" (People Also Ask) del endpoint de SERP
- los resultados en forma de pregunta de `dataforseo_labs/google/related_keywords`

Quédate con las que una sola página pueda responder de verdad. Cada una se convierte
en un H2 con una respuesta de dos frases justo debajo. Descarta lo que pertenezca a
otra página y dilo.

## Salida

Escribe dos archivos.

**`01-keyword-map.csv`** — columnas exactamente:
`cluster,keyword,intent,role,search_volume,ai_search_volume,competition,cpc`
Los nombres de columna se mantienen en inglés porque son identificadores que leen otros
skills. La columna `cluster` es la keyword head a la que se asignó la fila en el paso 2b
(léela directamente de `assignments` en `02-clusters.json`); todas las keywords de un
clúster llevan el mismo head ahí. Ordena por rol (primary, secondary, support, skip) y
luego por volumen descendente. Este archivo lo leen otros skills de la cadena
(`keyword-cannibalization-detector`), así que los nombres de columna importan. `02-clusters.json` es un archivo de trabajo:
consérvalo si quieres un registro auditable del solapamiento, pero no es un entregable
obligatorio.

**`01-keyword-map.html`** — rellena `templates/keyword-map.html.template`.

Arma un `data.json` y renderízalo:

```
py scripts/render.py templates/keyword-map.html.template data.json 01-keyword-map.html
```

Estructura de `data.json`:

```json
{
  "tokens": { "SUBJECT": "...", "KW_TOTAL": 42, "...": "..." },
  "rows": {
    "KEYWORD_ROW": [{ "ROW_CLUSTER": "...", "ROW_KEYWORD": "...", "...": "..." }],
    "FANOUT_ROW": [{ "ROW_QUESTION": "...", "ROW_QUESTION_NOTE": "..." }],
    "SERP_ROW": [{ "ROW_POSITION": 1, "ROW_DOMAIN": "...", "...": "..." }]
  }
}
```

Notas sobre los tokens:
- `ROW_INTENT_CLASS` debe ser uno de `info`, `comm`, `trans`, `nav` (son clases CSS, no
  se traducen). `ROW_INTENT` y `ROW_ROLE` son texto visible: escríbelos en español
  (Informacional, Comercial, Transaccional, Navegacional; Principal, Secundaria, Apoyo,
  Descartar).
- Si te saltaste la consulta de SERP, pon `SERP_TABLE_DISPLAY` en `none` y
  `SERP_EMPTY_DISPLAY` en `block`. Si no, `block` y `none`.
- `DATA_WINDOW` es la ventana de volumen, normalmente "promedio de 12 meses".
- `DATA_NOTES` debe indicar la ubicación y el idioma usados. Así es como el usuario
  detecta una ejecución con el mercado equivocado.

No cambies el estilo de la plantilla. No añadas fuentes, colores ni gráficos.

## Reglas de honestidad

- Nunca escribas un volumen que no hayas obtenido de la API. Si una keyword no devolvió
  volumen, muestra "sin datos", no 0 ni una estimación.
- El volumen de búsqueda en IA es más nuevo y más escaso que el volumen de Google.
  Donde falte, di que falta en lugar de dar a entender que la demanda es cero.
- Si el número total de keywords es pequeño porque el nicho es pequeño, dilo. Un mapa
  corto y honesto es mejor que uno inflado.

## Traspaso

Termina explicándole al usuario cómo el mapa se convierte en artículos:

> Listo. `01-keyword-map.csv` es tu plan de contenido. Cada clúster es un artículo:
> el head del clúster (role = primary) es la keyword objetivo, las keywords
> secondary/support de ese clúster son las keywords secundarias, y las preguntas
> fan-out son los H2 que el artículo debe responder.
>
> Próximos pasos, en orden:
> - `arquitectura-web-seo` si todavía necesitas ubicar estos clústeres en una
>   estructura de URLs o silo (sáltalo si la estructura del sitio ya existe).
> - En la auditoría: compara los H2 fan-out de cada clúster con lo que ya responde
>   su money page; las preguntas sin respuesta pasan al plan como acciones.
> - `keyword-cannibalization-detector` si el sitio ya tiene contenido: lee este CSV y
>   `site-brief.md` y comprueba, en SERPs en vivo, si varias de tus propias páginas ya
>   compiten por estas keywords antes de que escribas páginas nuevas.
