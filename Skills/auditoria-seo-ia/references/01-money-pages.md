# Fase 1 — Money pages

**Pregunta:** ¿qué búsquedas producen ingresos y existe una página para cada una?

El primer paso no es técnico. Las **money pages** son las páginas hechas para convertir: piden al comprador una acción concreta (pedir una cotización, agendar una demo, probar gratis, ver precios). Son las páginas a las que vale la pena enviar a un comprador, y todo lo demás de la auditoría gira alrededor de ellas.

## Los 7 tipos de términos de dinero

Casi todos los negocios tienen más términos de dinero de los que creen. Se mapean por tipo; el esquema sirve para cualquier sector cambiando el sustantivo. Ejemplo con una plataforma de formación (LMS):

| Tipo | Ejemplo |
|---|---|
| 1. **Producto** | "LMS", "plataforma de capacitación corporativa" |
| 2. **Funcionalidades** | "LMS de marca blanca", "LMS gamificado" |
| 3. **Industrias** | "LMS para salud", "LMS para asociaciones" |
| 4. **Casos de uso** | "LMS para capacitación de clientes", "software de capacitación en cumplimiento" |
| 5. **Comparativas** | "marca vs. competidor" (cada competidor real) y "alternativas a competidor" |
| 6. **Precio** | "precios de la marca", "precio de un LMS" |
| 7. **Integraciones** | categoría + cada herramienta con la que se conecta ("LMS con Salesforce") |

## Cómo encontrar los términos

1. Lo que ya sabe el cliente (está en el `site-brief.md`).
2. **Autocompletado y búsquedas relacionadas de Google** con DataForSEO:
   - `serp/google/autocomplete/live/advanced`: sugerencias del autocompletado.
   - `serp/google/organic/live/advanced`: trae los bloques "Otras preguntas de los usuarios" (`people_also_ask`) y búsquedas relacionadas.
3. **DataForSEO Labs** (keyword research):
   - `keyword_suggestions`: búsquedas que contienen la semilla.
   - `keyword_ideas`: búsquedas de la misma categoría de producto o servicio.
   - `related_keywords`: las del bloque de búsquedas relacionadas.
4. Cómo estructuran sus páginas los mejores competidores. Que un competidor haga algo **no** lo convierte en buena práctica.

El skill `keyword-fanout-map` hace este trabajo de forma sistemática (keywords por intención con volumen y volumen en IA). `ai-keyword-search-volume-analyzer` añade el volumen de búsqueda dentro de herramientas de IA.

## Cómo comprobar si hay página

Escribe los 7 tipos en una tabla y marca al frente qué página cubre cada término (URL) o si no hay ninguna.

**Patrón habitual:** producto, funcionalidades, industrias y casos de uso suelen estar cubiertos. **El hueco casi siempre está en las comparativas**: decenas de posts comparando herramientas de terceros entre sí y ninguna página que compare la marca propia contra un competidor real. Cuando el comprador busca "marca vs. competidor", responde otro.

**La solución recomendada:** una página honesta por cada competidor real, no cincuenta páginas de plantilla. Un comparativo creíble admite dónde el competidor es mejor en un caso concreto; uno donde la marca gana en todas las filas no se lo cree ningún comprador.

## Qué pasa al plan

- Términos de dinero **sin página** → construir esas páginas es la **prioridad 2** del plan, justo después del acceso.
- Falta de comparativas contra competidores reales → hallazgo casi seguro. (En la fase 6 se explica por qué pesan tanto en la IA: la IA genera por su cuenta búsquedas de seguimiento sobre precio y alternativas.)

## Resultado

Tabla en `datos/money-pages-AAAAMMDD.csv` con: tipo, término, volumen (Google), volumen en IA, URL que lo cubre (o vacío), observación. Esa lista de money pages se usa en todas las fases siguientes.
