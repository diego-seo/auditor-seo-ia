# Fuentes para citar en los informes

Datos de estudios publicados. Úsalos tal cual, con su fuente y fecha; **no los redondees ni los generalices**. Antes de usarlos con un cliente, conviene comprobar que el enlace sigue activo.

## Visibilidad en IA y SEO

- **El tráfico de IA crece, pero aún es pequeño.** Semrush, 27-abr-2026. Más de 50.000 sitios de 17 industrias, datos de 2025. El tráfico desde herramientas de IA creció un 66,02% en el año y representa el **0,14%** del total, frente al **16,04%** de la búsqueda orgánica. → https://www.semrush.com/blog/traffic-channel-mix-study/
  - *Uso:* no tiene sentido abandonar el SEO clásico por la IA; el tráfico de IA llega en el momento de decidir la compra.

- **Las respuestas de IA son inconsistentes.** Rand Fishkin (SparkToro) y Patrick O'Donnell (Gumshoe.ai), 27-ene-2026. 600 voluntarios, 12 prompts, 2.961 corridas en ChatGPT, Claude y la IA de Google. Menos de 1 probabilidad entre 100 de repetir la misma lista de marcas, y menos de 1 entre 1.000 de repetirla en el mismo orden. Recomiendan 60–100 corridas por prompt. → https://sparktoro.com/blog/new-research-ais-are-highly-inconsistent-when-recommending-brands-or-products-marketers-should-take-care-when-tracking-ai-visibility/
  - *Uso:* medir frecuencia de aparición, no "posición en la IA".

- **La memoria de la IA condiciona lo que busca.** Universidad de Toronto: ChatGPT incorporó una marca a sus propias búsquedas el **67%** de las veces cuando ya la recomendaba de memoria, frente al **11%** de las que no recomendaba. *(La guía original no da el enlace del estudio: búscalo antes de citarlo con enlace.)*

## Menciones, enlaces y citas

- **Menciones de marca vs. backlinks en AI Overviews.** Ahrefs, 26-may-2025. 75.000 marcas, correlación de Spearman: menciones de marca **0,664**; anchors de marca 0,527; volumen de búsqueda de marca 0,392; dominios de referencia 0,295; backlinks **0,218**. El 26% de las marcas no apareció ni una vez. Las del cuartil superior en menciones promediaron 169 apariciones en AI Overviews frente a 14 del siguiente cuartil. Correlación, no causalidad. → https://ahrefs.com/blog/ai-overview-brand-correlation/

- **Qué dominios cita la IA en búsquedas de marca.** Ahrefs, 2-oct-2026. 232,8 millones de resultados en EE. UU. (jul–sep 2026) y panel de 100 marcas. AI Overviews en el 82,91% de las búsquedas de marca. Dominios externos más citados: **Wikipedia 71,9%, YouTube 38,6%, LinkedIn 22,8%**. → https://ahrefs.com/blog/ai-overviews-on-branded-searches/
  - *Uso:* qué perfiles enlazar en `sameAs`.

- **De dónde salen las citas de los AI Overviews.** Ahrefs, 2-mar-2026. 863.000 SERP y 4 millones de URLs citadas. Solo el **37,9%** de las URLs citadas estaba en el top 10 de esa búsqueda (en julio de 2025 era cerca del 76%). YouTube es el dominio más citado. → https://ahrefs.com/blog/ai-overview-citations-top-10

- **Responder arriba la pregunta de entrada.** Surfer: las páginas que confirmaban y respondían la búsqueda de entrada fueron citadas el **45%** de las veces, frente al **23%** de las que no. *(Sin enlace en la guía original.)*

## Bots y datos de entrenamiento

- **Common Crawl en el entrenamiento de modelos.** Stefan Baack, Mozilla Foundation, 6-feb-2024. De 47 modelos de lenguaje publicados entre 2019 y octubre de 2023, al menos el **64%** se entrenó con datos de Common Crawl. → https://www.mozillafoundation.org/en/research/library/generative-ai-training-data/common-crawl/
  - *Uso:* no bloquear `CCBot` sin motivo.

- **Los rastreadores de IA no ejecutan JavaScript.** Vercel analizó el tráfico de rastreadores de su red: ninguno de los principales rastreadores de IA renderiza JavaScript (la excepción es Gemini, por la infraestructura de Google). *(Sin enlace en la guía original.)*

- **Cloudflare bloquea por defecto** los rastreadores de entrenamiento de IA en los dominios nuevos desde julio de 2025.

## Declaraciones de Google (para desmontar mitos)

- **404:** Gary Illyes: no hay penalización ni impacto negativo en las demás páginas sanas por tener 404. Redirigir todas las páginas muertas a la home "solo confunde".
- **H1:** John Mueller: un sitio puede funcionar bien sin H1 o con cinco.
- **Palabras y títulos:** Google no tiene un número de palabras preferido ni un límite de longitud de título.
- **IA de Google:** sus funciones de IA están basadas en sus sistemas centrales de ranking y calidad.
- **Bing:** OpenAI admite que ChatGPT puede enviar búsquedas a Bing; Copilot está construido sobre Bing.

## Patentes y documentos de Google mencionados

- **PageRank:** cada enlace es un voto; la importancia viene de las páginas que enlazan.
- **Reasonable Surfer:** los enlaces se ponderan por la probabilidad de clic (contextuales > pie de página).
- **Distancia a sitios de confianza:** clasificar páginas por cercanía, enlace a enlace, a un conjunto de sitios de alta confianza.
- **Search with stateful chat:** la IA genera consultas sintéticas de seguimiento (fan-out).
- **Query variants:** respuestas no corroboradas por búsquedas relacionadas pueden descartarse.
- **Ganancia de información:** puntuar documentos por cuánta información nueva aportan.
- **Navboost** (juicio antimonopolio): memoriza datos de clics de usuarios para emparejar consultas y documentos.
- **Filtración de 2024:** `siteFocusScore` y `siteRadius` (enfoque temático del sitio).
