# Fase 6 — Cobertura de preguntas: ¿cada money page responde lo que pregunta el comprador?

La fase 1 comprobó que las money pages existen. Ahora se comprueba si **responden todas las preguntas** que hacen los compradores y la IA.

## Por qué: el fan-out

Cuando alguien pregunta a un asistente de IA, casi nunca se ejecuta una sola búsqueda. Google explica que AI Overviews y Modo IA usan **query fan-out**: lanzan varias búsquedas relacionadas sobre subtemas para construir la respuesta. ChatGPT hace lo mismo.

La patente de Google "Search with stateful chat" describe cómo la IA escribe **sus propias búsquedas de seguimiento** (consultas sintéticas). Ejemplo de la patente: alguien busca "buenas cámaras para grabar la boda de un amigo" y el sistema genera "¿cuál es el rango de precio?" y "¿necesito accesorios?". El usuario no preguntó por el precio; la IA sí. Si la money page no lo responde, la de otro lo hará. **Por eso pesan tanto las páginas de precios y de comparativas.**

## Dónde conseguir las preguntas

1. **`fan_out_queries` del LLM Scraper** (fase 5): las búsquedas que la IA se hizo por detrás, por prompt. Y `sources`: las páginas que sí las respondieron.
2. **Grounding queries de Bing** (informe AI Performance de Bing Webmaster Tools).
3. **"Otras preguntas de los usuarios"** (`people_also_ask` en `serp/google/organic/live/advanced`) y las preguntas de seguimiento del **AI Overview** y del **Modo IA** (`serp/google/ai_mode/live/advanced`). Los criterios que enumera un AI Overview (integraciones, analítica, precio, límites) y las preguntas con las que cierra son el fan-out a la vista.
4. **Search Console:** consultas que empiezan por qué, cómo, cuál, cuánto, puede, sirve… (skill `mineria-de-impresiones`).
5. **Foros y directorios** del sector (Reddit, G2, Capterra, foros locales), donde los compradores preguntan lo que quieren saber.
6. **Extensiones de Chrome** como FanoutFox muestran las búsquedas de fan-out de ChatGPT ejecutadas en el propio equipo (útil para enseñárselo al cliente).
7. **Ventas y soporte del cliente:** suele ser la mejor fuente. Pregunta al usuario si puede aportar preguntas frecuentes de clientes.

## Cómo detectar lo que falta

1. Para cada money page, reúne sus preguntas (de las fuentes anteriores) relacionadas con su término.
2. Extrae el contenido de la página con **`on_page/content_parsing/live`** de DataForSEO (encabezados, texto, enlaces estructurados). Alternativa: Decodo `scrape_as_markdown`.
3. Cruza pregunta por pregunta: respondida, respondida a medias, no respondida.

**Patrón habitual:** la página responde bien las preguntas de definición ("qué es", "en qué se diferencia") y calla justo en las que deciden la compra: integraciones concretas, reportes, límites, tamaño que soporta, precio o rango de precio. **El caso de las integraciones es el más frecuente y el más fácil:** el producto sí se conecta con esas herramientas, pero la página no lo dice. Las money pages suelen responder lo que la empresa quiere contar, no lo que preguntan los compradores.

## Dónde va cada pregunta (tres destinos)

| Destino | Cuándo |
|---|---|
| **1. En la propia money page** | La mayoría: funcionalidades, integraciones, para quién es, rangos de precio |
| **2. Página comercial propia** (comparativa, industria, precios) | Si da para 500–1.000 palabras sólidas y tiene una intención distinta de las demás money pages. Meterlo con calzador rara vez funciona |
| **3. Artículo de apoyo** que enlace a la money page | Si la pregunta es más educativa que comercial |

## Coherencia entre destinos

Según la patente de variantes de consulta de Google, las respuestas que no quedan corroboradas por otras búsquedas pueden descartarse. Si la página de precios dice una cosa, el perfil en un directorio otra y un post viejo una tercera, la IA no se fía de ninguna. **Señala las contradicciones** de precio, características o datos de contacto entre el sitio y sus perfiles externos.

## Ubicación de la respuesta

Si la página apunta a una pregunta concreta, la respuesta debe estar **arriba**. Según Surfer, las páginas que confirmaban y respondían la búsqueda de entrada fueron citadas el 45% de las veces, frente al 23% de las que no.

## Por dónde empezar si hay muchas páginas

La priorización sale de **Search Console**, no de una herramienta externa: exporta las páginas, ordena por **impresiones altas con CTR bajo** y ahí está la cola de trabajo. `relevant_pages` de DataForSEO complementa (y permite hacer lo mismo a un competidor). Si no coinciden, manda Search Console. Empieza siempre por las money pages.

## Resultado de la fase

Por cada money page: lista de preguntas faltantes o mal respondidas, con su fuente (fan-out, PAA, GSC, Bing…) y su destino (en la página / página nueva / artículo de apoyo). Contradicciones detectadas entre fuentes.
