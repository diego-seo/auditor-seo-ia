# Detector de canibalización de keywords

Detecta canibalización de keywords **real** (un mismo sitio que posiciona más de una de sus
propias páginas para una consulta) a partir de SERPs de Google **en vivo** unidas a lo largo
del tiempo (por el host-crowding, las páginas rara vez aparecen juntas en un mismo scraping;
la señal es que Google *alterna* qué página posiciona). Interpreta el reparto a través de la
intención de la keyword y el tipo de página, lo valora según el valor en riesgo y recomienda
una solución concreta para cada caso. Pensado para agencias SEO y equipos SEO internos.

## Por qué existe

Muchos equipos marcan "canibalización" solo porque hay coincidencia de posiciones y pierden
horas consolidando páginas que nunca compitieron, mientras los conflictos reales (el dominio
alternando varias de sus páginas para un término comercial) pasan desapercibidos porque nunca
aparecen juntos en una misma SERP. Este skill decide el estado de posicionamiento solo a partir
de SERPs **en vivo** (nunca de una base de datos desactualizada), une las URLs del dominio en
capturas en vivo + históricas para ver la alternancia en el tiempo y mantiene la memoria
plana descargando y parseando dentro de subagentes, así que escala a listas grandes.

## Datos de entrada

Dominio · lista de keywords (o un archivo) · ubicación + idioma · carpeta de salida.

## Salidas

- `[domain]_cannibalization_[YYYYMMDD].pdf`: informe de diagnóstico en español (recuentos de
  resumen, conflictos ordenados por valor en riesgo, una sección por keyword señalada con
  veredicto + motivo + solución).
- `[domain]_cannibalization_[YYYYMMDD].csv`: lista de trabajo accionable, una fila por
  keyword candidata, ordenada para que primero salgan los conflictos más costosos (clics
  perdidos × CPC).

## Datos

Todos los datos vienen de **DataForSEO**, primero en vivo y a lo largo del tiempo. El estado de
posicionamiento sale solo de SERPs de Google en vivo, nunca de una captura de base de datos.
Endpoints: `serp_organic_live_advanced` (todas las keywords, profundidad 100; fuente de verdad),
`dataforseo_labs_historical_serps` (alternancia / unión en el tiempo),
`dataforseo_labs_search_intent`, `kw_data_google_ads_search_volume` (volumen + CPC),
`on_page_instant_pages` (comprobación de tipo de página como último recurso). Toda la descarga
y el parseo de SERPs se hace en subagentes, así que las respuestas crudas nunca llegan al
contexto del orquestador: la memoria se mantiene plana sea cual sea el tamaño de la lista.

## Conectores (V1 / V3)

Funciona con **cualquiera** de los dos conectores MCP de DataForSEO y elige el adecuado
automáticamente:

- Si **hay un conector V1 y uno V3 conectados → usa V3**; si solo hay uno conectado, usa ese.
  Los prefijos de servidor nunca se fijan en el código.
- Los dos llaman a los mismos endpoints de forma distinta, pero devuelven la **misma**
  estructura, así que el motor no cambia en ningún caso:
  - **V1**: una herramienta con nombre por endpoint, p. ej. `serp_organic_live_advanced({…})`.
  - **V3**: una única herramienta genérica `api_request({method, path, data:[{…}]})`, p. ej.
    `path:"/v3/serp/google/organic/live/advanced"`; también ofrece `docs_search` y la SERP
    `/regular`, más ligera.
- **La alternancia histórica requiere V3.** El wrapper de SERPs históricas de V1 omite `url`,
  así que la alternancia por URL en el tiempo solo funciona en V3 (V1 recurre a la captura en
  vivo). Las cuatro rutas de V3 están verificadas en `references/endpoints.md` → "Dos
  convenciones de llamada".

## Estructura

```
keyword-cannibalization-detector/
├── SKILL.md                     # flujo de trabajo, paso a paso
├── references/
│   ├── decision-matrix.md       # cómo decide el motor (reparto de CTR + valor en riesgo)
│   └── endpoints.md             # endpoints en vivo, convenciones de llamada V1/V3, campos
├── scripts/
│   ├── cannibalization.py       # motor determinista: análisis + CSV
│   ├── test_core.py             # tests unitarios de calibración (12 casos + B2B + higiene)
│   ├── build_report.py          # generador del PDF (reportlab; respaldo con Helvetica)
│   └── fonts/                   # TTF DejaVu para Unicode completo
└── evals/evals.json             # prompts de prueba + aserciones
```

## Requisitos

- DataForSEO conectado y autenticado.
- Python con `reportlab` (`pip install reportlab`) para el PDF. El motor y el CSV usan solo la
  biblioteca estándar. Ejecuta `py scripts/test_core.py` para verificar el motor.
