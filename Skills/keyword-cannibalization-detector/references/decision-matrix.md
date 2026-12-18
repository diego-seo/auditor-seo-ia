# Motor de detección: cómo funciona (modelo en el tiempo)

El motor está **implementado en código** (`scripts/cannibalization.py`); este archivo explica
*por qué* decide como decide. El código es la fuente de verdad y `scripts/test_core.py` fija
el comportamiento con los casos de calibración de abajo.

Los veredictos y tipos de página aparecen aquí con su valor interno en inglés (el que usa el
código) y su etiqueta en español: `strong candidate` = candidato fuerte, `investigate` =
investigar, `harmless overlap` = solapamiento inofensivo; `commercial` = comercial,
`informational` = informativa, `ambiguous` = ambigua.

## Contenido
1. Modelo mental: reparto frente a coste, en el tiempo
2. Clasificación del tipo de página
3. Qué páginas se evalúan
4. Veredicto: páginas, mejor posición, alternancia
5. Veredicto → recomendación
6. Prioridad: valor en riesgo
7. Casos de calibración

---

## 1. Modelo mental

Hay canibalización cuando **el dominio posiciona más de una página propia para una misma
consulta.** El Google actual aplica host-crowding (normalmente una URL por dominio en cada
SERP), así que dos de tus páginas rara vez aparecen *juntas* en un mismo scraping. La señal
real está en el tiempo: Google **alterna** cuál de tus páginas posiciona según la búsqueda y
la fecha, sin dejar que ninguna se consolide.

Por eso la detección une las URLs orgánicas del dominio para una keyword en **todas las
capturas** (la SERP en vivo + varias fechas históricas). Son dos preguntas distintas, que se
mantienen separadas:

- **¿Se está REPARTIENDO la autoridad?** (estructural, sin volumen): ¿hay ≥2 páginas
  distintas del dominio compitiendo, y Google *alterna* cuál posiciona? La alternancia entre
  fechas es la señal más fuerte, y una sola captura no puede verla. La mejor posición que
  alcanza cualquier página decide si importa o no.
- **¿Cuánto CUESTA?** (económica, fija la prioridad): `value_at_risk = clics_perdidos ×
  CPC`, `clics_perdidos = CTR(best_pos) × volumen × fragmentación`, donde la fragmentación
  `= (n_pages−1)/n_pages` refleja cuánto potencial se reparte entre las páginas en competencia.

La curva de CTR está en `cannibalization.py` → `CTR_TABLE` / `ctr()`; ajústala según el
mercado.

---

## 2. Clasificación del tipo de página

Cada URL que posiciona es **commercial** (producto/categoría/servicio/precios/API) o
**informational** (blog/guía/noticias/documentación). Evidencias, por orden de confianza:

1. **Mapa de URLs por dominio** (la más alta): `{"/apis/*": "commercial", "/blog/*": "informational"}`.
   Pídeselo al usuario o prepara un borrador automático. Evita las conjeturas frágiles por
   slug en rutas propias de cada sitio.
2. **Señales de los items de la SERP** (gratis): `price`/`rating`/indicador de tienda →
   comercial; `breadcrumb` que contiene shop/products/category → comercial,
   blog/news/guide → informativa.
3. **Heurística del slug**: `COMMERCIAL_SLUGS` / `INFO_SLUGS`; la ruta raíz `/` se trata como
   comercial.

Si no es concluyente → **ambiguous**; solo entonces gasta una llamada a
`on_page_instant_pages`. **El tipo de página anula una etiqueta de intención *débil*:** una
página comercial que posiciona para un término cuya probabilidad de intención está por debajo
de `SOFT_INTENT` (0.80) vuelve comercial el término, diga lo que diga la etiqueta (corrige que
DataForSEO etiquete como informativos términos de dinero como "seo api").

---

## 3. Qué páginas se evalúan

Une todas las capturas en `pages = {url: {best_pos, dates, positions, type}}` y registra
`top_by_date` (qué URL ocupó el mejor puesto del dominio en cada fecha). Luego:
- **primary** = la página con la mejor posición (mínima) en el tiempo; **secondary** = la
  siguiente. La recomendación y el razonamiento sobre tipos de página usan estas dos; el
  informe y el CSV listan *todas* las páginas.
- **rotation_count** = número de URLs distintas que alguna vez ocuparon el mejor puesto del
  dominio entre fechas. `rotating = rotation_count ≥ 2`.

Higiene de extracción (función incluida `extract_domain_urls`, aplicada a cada captura antes
de la unión): deduplicar por URL conservando la mejor posición; **solo orgánicos** (un
`featured_snippet` se funde con su gemelo orgánico; PAA/vídeo/relacionadas se ignoran);
alcance de subdominios según lo que elija el usuario.

---

## 4. Veredicto: páginas, mejor posición, alternancia

Para la unión (`cannibalization.py` → `_verdict`). `band = 30` para comercial, `20` para
informativa; `DEEP_POS = 40`.

```
if n_pages < 2:            verdict = harmless overlap   # solo una página → no hay conflicto
elif best_pos > 40:        verdict = harmless overlap   # nunca posiciona lo bastante alto para importar
elif best_pos <= band:     verdict = strong candidate if rotating else investigate
else (band < best_pos ≤40):verdict = investigate if (rotating or COMMERCIAL) else harmless
# consulta informativa cuyas dos páginas en competencia son de tipos distintos (comercial + informativa)
# = necesidades distintas → rebaja un strong a investigate
```

Por qué:
- **La alternancia es la palanca de gravedad.** Dos páginas que Google intercambia
  activamente en una posición alta están repartiendo autoridad ahora; dos páginas que
  coincidieron una vez pero con un ganador estable son un caso más leve (investigar).
- **La mejor posición decide la relevancia.** Si lo mejor que alcanza cualquier página está
  más allá del ~40, no hay clics por los que pelear → inofensivo, sin importar cuántas
  páginas haya ni cuánta alternancia.
- **Los términos comerciales son más exigentes** (banda más profunda, y en la zona 30–40
  alternancia-o-comercial sigue dando investigar): las consultas de dinero importan incluso
  un poco más abajo.
- **Intenciones distintas ≠ una pelea**: una página de producto y un blog en una consulta no
  comercial atienden necesidades distintas.

---

## 5. Veredicto → recomendación

Depende del veredicto + los dos tipos de página + cuál de las páginas es más fuerte
(`_recommendation`). Siempre nombra las páginas concretas; nunca es genérica.

| Caso | Solución |
|------|----------|
| solapamiento inofensivo | **Sin acción**: una página mantiene su posición sin alternancia, o todas están demasiado abajo. |
| dos páginas **comerciales** | **Consolidar: fusionar la más débil en la más fuerte + 301**; una sola página con autoridad supera a varias que se alternan. |
| dos páginas **informativas** | **Diferenciar los artículos**, o consolidarlos en una sola guía + 301 de la más débil. |
| **comercial + informativa** (intenciones distintas) | **Conservar ambas: NO fusionarlas.** Canonicalizar / desoptimizar la página informativa para este término y apuntar los enlaces internos + el canonical a la página comercial, que es la que debe quedarse con el término de dinero. |
| tipos ambiguos | **Aclarar primero el rol de cada página**, luego diferenciar o consolidar. |

La corrección clave frente a las herramientas ingenuas: **no fusionar+301 por defecto.** Dos
páginas que atienden intenciones distintas (una página de funcionalidad frente a su página de
precios; una categoría frente a un producto concreto) deben *diferenciarse / canonicalizarse*,
conservando ambas. Fusionar es solo para dos páginas realmente equivalentes que compiten por
la misma intención.

---

## 6. Prioridad: valor en riesgo

```
value_at_risk = clicks_at_risk × CPC
clicks_at_risk = CTR(best_pos) × volumen × (n_pages−1)/n_pages
economic = valor normalizado por el máximo de ESTA lista  (0.75 valor + 0.25 clics; solo clics si no hay CPC en ninguna)
priority_score = round(100 × severity × (0.15 + 0.85 × economic), 1)
severity: strong 1.0 · investigate 0.55 · harmless 0.10
```

Ponderar por CPC (el *valor* del tráfico, no el volumen bruto) y normalizar por el máximo de
la lista real hace subir los términos de alto valor y bajo volumen; un suelo evita que los
términos de nicho queden al fondo. El "~N clics/mes ≈ $X/mes en riesgo" que se reporta es lo
que hace que el informe convenza a la dirección.

---

## 7. Casos de calibración (los tests unitarios)

| # | Escenario | Veredicto | Por qué |
|---|-----------|-----------|---------|
| 1 | comercial, 2 páginas de producto, Google alterna la mejor en 3 fechas, mejor #8 | **strong** | alternancia en posición alta = reparto activo |
| 2 | una sola página en todas las capturas | **clean** | no hay conflicto |
| 3 | 2 páginas, ambas enterradas (mejor #55) | **harmless** | no hay nada que ganar tan abajo |
| 4 | 2 páginas altas pero con ganador estable (sin alternancia) | **investigate** | compiten, pero Google no las intercambia |
| 5 | informativa, 2 blogs, alternando, mejor #9 | **strong** | alternancia entre páginas del mismo tipo |
| 6 | comercial, mejor #35, alternando | **investigate** | zona 30–40, comercial |
| 7 | informativa, tipos mixtos (producto + blog), alternando, mejor #10 | **investigate** | las necesidades distintas lo suavizan |
| 8 | "seo api", etiqueta informativa débil + página /apis/, alternando #6 | **strong**, intención efectiva **commercial** | el tipo de página anula la etiqueta débil; el CPC aporta valor real |
| 9 | 3 páginas alternando, mejor #7 | **strong** | fragmentación entre varias páginas |
| 10 | comercial, 2 páginas altas, ganador estable | **investigate** | coinciden, sin alternancia |

Además: el test de prioridad comprueba que un término de $28 de CPC / 40 búsquedas supera a
uno de $0.15 con el mismo tráfico y que no queda hundido; y el caso de intención mixta
comprueba que la recomendación dice **"NO fusionarlas."**
