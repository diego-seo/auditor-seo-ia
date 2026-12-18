# Brecha de backlinks frente a la competencia

Convierte los datos de backlinks de la competencia en una lista de prospectos priorizada y lista para outreach, en una sola ejecución.

---

## Qué hace

Encuentra todos los dominios que enlazan a uno o más de los competidores indicados pero **no** a
tu cliente (la "brecha de enlaces" o link gap) y luego los puntúa, filtra y ordena para que el
equipo de outreach pueda empezar a trabajar de inmediato sin volver a investigar cada dominio.

**Salida por ejecución:**

| Salida | Qué es |
|--------|--------|
| `[client]-link-gap-[YYYYMMDD].csv` | Lista completa de prospectos, ordenada por puntuación de prioridad, una fila por dominio, con autoridad, viabilidad, tipo de enlace, relevancia temática, contexto de la competencia y una nota de outreach de una línea |
| Resumen en el chat | Tamaño de la brecha, matriz de prioridad, oportunidades "añádeme", los 10 objetivos principales, desglose por competidor y conclusión, impreso directamente en el chat |
| `[client]-broken-link-prospects-[YYYYMMDD].csv` | *(opcional)* Dominios que enlazan a páginas caídas de la competencia, listos para proponerles un sustituto que funcione |
| `[client]-unlinked-mentions-[YYYYMMDD].csv` | *(opcional)* Dominios que mencionan a la competencia sin enlazarla |

---

## Requisitos previos

**MCP de DataForSEO**: al menos un conector debe estar conectado y autenticado en Claude Code.

El skill admite dos tipos de conector y detecta automáticamente cuál usar:

| Conector | Tipo | Cómo expone las herramientas |
|-----------|------|----------------------|
| DataForSEO V3 | Preferido | Herramienta genérica `api_request` + `path` por endpoint |
| DataForSEO V1 | Alternativo | Herramientas con nombre (`backlinks_domain_intersection`, etc.) |

Si ambos conectores están presentes, se usa V3. Si solo está V1, se usa V1.

Si ves un error 401, ve a Claude Code (Configuración → Servidores MCP) y vuelve a conectar DataForSEO.

---

## Cómo activarlo

Di algo como:

- *"Haz un análisis de brecha de backlinks para acme.com frente a rival1.com y rival2.com"*
- *"Busca prospectos de enlaces que nos faltan en comparación con la competencia"*
- *"¿Qué dominios enlazan a [competidor] y no a nosotros?"*
- *"Arma una lista de prospectos de backlinks"*

El skill pedirá los datos que falten antes de gastar créditos de la API.

---

## Datos de entrada

| Dato | Por defecto | Notas |
|-------|---------|-------|
| Dominio del cliente | — | Obligatorio. Dominio raíz, sin `www` ni `https://` |
| Dominios de la competencia | descubrimiento automático o manual | Se recomiendan 3–5 |
| Profundidad del análisis | 100 | Dominios por competidor |
| Modo de prospección | Amplio (≥1 competidor) | O Selectivo: indica el número mínimo de coincidencias |
| Tipos de enlace | Todos | Filtro de selección múltiple: editorial, artículo de invitado, patrocinio, directorio, página de recursos, UGC/foro, insignia/widget |
| Umbral de spam | 30 | Se excluyen los dominios por encima de esta puntuación |
| Carpeta de salida | carpeta actual del proyecto | Dónde se guardan los CSV |
| Módulos opcionales | desactivados | Oportunidades de enlaces rotos y/o menciones sin enlace |

---

## Fórmula de la puntuación de prioridad

Puntuación combinada de cinco factores (0–100):

```
priority_score =
  0.30 × authority_score        (rank del dominio)
  0.25 × topical_relevance      (coincidencia de keywords con el perfil temático del cliente)
  0.20 × competitor_count_score (a cuántos competidores enlaza este dominio)
  0.15 × getability_score       (facilidad según el tipo de enlace)
  0.10 × freshness_score        (antigüedad de la fecha first_seen)
```

Una puntuación aparte, `attainability_score` (0–100), mide qué tan realista es conseguir el enlace,
según el tipo de enlace, el tamaño del dominio y la proporción de dofollow. El resumen del chat muestra una
**matriz prioridad × viabilidad** para que el equipo trabaje primero el cuadrante de mayor valor y más alcanzable.

---

## Clasificación del tipo de enlace

Cada prospecto se etiqueta automáticamente con una `link_type_tag`:

`editorial` · `guest_post` · `sponsorship` · `directory` · `resource_page` · `ugc_forum` · `badge_widget` · `unknown`

Los prospectos cuya página de listado ya enlaza a ≥2 competidores se marcan
como `add_me_candidate`: convierten mejor que el outreach en frío.

---

## Endpoints de DataForSEO utilizados

| Endpoint | Propósito |
|----------|---------|
| `dataforseo_labs_google_competitors_domain` | Descubrir automáticamente los principales competidores (opcional) |
| `backlinks_domain_intersection` | Encontrar los dominios de la brecha: una llamada por competidor y se unen los resultados |
| `backlinks_referring_networks` | Agrupación por propietario/subred para deduplicar dominios de la misma red |
| `backlinks_bulk_ranks` | Puntuaciones de autoridad de dominio, en lotes de 1 000 |
| `backlinks_bulk_spam_score` | Spam scores para filtrar, en lotes de 1 000 |
| `backlinks_anchors` | Contexto de textos ancla por competidor |
| `dataforseo_labs_google_ranked_keywords` | Perfil temático del cliente para puntuar la relevancia |
| `backlinks_domain_pages_summary` | *(opcional)* Páginas caídas de la competencia para el módulo de enlaces rotos |
| `backlinks_backlinks` | *(opcional)* Enlaces entrantes a las páginas caídas |
| `content_analysis_search` | *(opcional)* Descubrimiento de menciones sin enlace |

Aproximadamente `2×N + 3` peticiones a la API por ejecución básica, donde N = número de competidores.
Con 3 competidores: ~9 peticiones como mínimo (más si algún competidor tiene más de 1 000 dominios de referencia).

---

## Archivos

```
competitor-backlink-gap/
├── SKILL.md   — instrucciones del skill (las lee Claude Code)
└── README.md  — este archivo
```
