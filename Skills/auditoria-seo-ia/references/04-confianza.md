# Fase 4 — Confianza: ¿el resto de internet responde por la marca?

De encontrar, leer, confiar y elegir, la **confianza** es lo único que no se controla del todo: viene de lo que otros dicen.

## Por qué importa

- **Google** sigue usando los enlaces en sus sistemas centrales de ranking, aunque diga que pesan menos que antes.
- **La IA** hace algo equivalente con las **menciones de marca**: cuando recomienda un producto, se nutre de reseñas, comparativas, foros y vídeos. Para marcas pequeñas, que la IA apenas conoce, ser mencionado fuera pesa todavía más.
- Ahrefs (75.000 marcas) encontró que las **menciones de marca** son el factor más correlacionado con aparecer en AI Overviews (0,664), por encima de los backlinks (0,218). Correlación no es causalidad, pero la dirección es clara. Datos completos en `fuentes.md`.

## Qué enlaces importan

- No todos valen igual. Un enlace **contextual dentro del contenido** vale más que uno en el pie de página (patente "Reasonable Surfer": se pondera por la probabilidad de clic).
- Los enlaces desde **fuentes de muy alta confianza** (gobierno, educación, asociaciones del sector, publicaciones de referencia, Wikipedia) pueden pesar más que muchos enlaces corrientes. Hay una patente de Google sobre medir la distancia, enlace a enlace, a un conjunto de sitios de confianza.

**La pregunta de auditoría no es cuántos enlaces tiene el sitio, sino: ¿qué sitios de confianza enlazan a las money pages de los competidores y no a las propias?**

## Cómo encontrar los huecos

1. **Bing Webmaster Tools (gratis, vía Composio o MCP directo):** informe de Backlinks → *Similar sites*. Al añadir un competidor, muestra los sitios que lo enlazan a él y no al propio. Es una muestra, sirve como punto de partida.
2. **DataForSEO Backlinks:** el skill `competitor-backlink-gap` construye la lista completa de dominios que enlazan a los competidores y no al cliente, ordenada para outreach.
3. **Prioriza los de confianza:** asociaciones, gobierno, educación, medios respetados del sector. El volumen sin calidad no es un hallazgo.
4. **Menciones (sin enlace) en respuestas de IA:** se ven en la fase 5 con LLM Mentions (Mention Gap).

## Schema Organization y sameAs

Ayuda a Google y a la IA a identificar la marca y conectar el sitio con el resto de su presencia.

- Comprueba en la home (con Chrome DevTools o leyendo el HTML) si hay schema **Organization** en JSON-LD y qué hay en **`sameAs`**.
- **Error típico:** enlazar solo redes sociales y dejar fuera los perfiles que la IA consulta de verdad: directorios del sector (G2, Capterra si vende software; directorios o gremios locales si es un negocio industrial o de servicios), Wikipedia si existe, el canal de YouTube, la página de LinkedIn.
- En búsquedas de marca, los dominios externos más citados en AI Overviews son Wikipedia, YouTube y LinkedIn (ver `fuentes.md`). Una buena valoración en un directorio que no se enlaza desde el schema es un activo desperdiciado, y corregirlo lleva cinco minutos.

## Resultado de la fase

- Lista de dominios de confianza que enlazan a competidores y no al cliente (con a qué página del competidor enlazan).
- Estado del schema Organization y lista de perfiles que faltan en `sameAs`.
