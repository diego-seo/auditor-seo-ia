# Fase 7 — Enfoque: ¿el sitio está centrado en lo que vende? *(opcional)*

Hasta aquí el análisis fue página por página. Google también se forma una idea de **qué trata el sitio entero**. Si el tema central está enturbiado por posts que se van a temas sin relación con lo que se vende, a Google y a la IA les cuesta entender en qué es experta la marca.

## Cuándo se hace

Esta fase es **opcional**. Necesita dos librerías de Python que no forman parte de la instalación básica (son pesadas, más de 1 GB):

```powershell
py -c "import sentence_transformers, sklearn; print('OK')"
```

- Si responde `OK`, haz la fase.
- Si da error, **sáltala** y anótalo en el informe ("fase de enfoque no realizada: requiere instalar `sentence-transformers` y `scikit-learn`"). Ofrece al usuario instalarlas (`py -m pip install sentence-transformers scikit-learn`) solo si él quiere; pide permiso antes.
- Aunque se salte la medición, puedes hacer la revisión cualitativa del final (tandas de posts y listas autopromocionales) mirando el listado del blog.

## La base

La filtración de documentación interna de Google de 2024 mostró dos atributos: **siteFocusScore** ("qué tan enfocado está un sitio en un tema") y **siteRadius** ("cuánto se desvían los embeddings de las páginas respecto al embedding del sitio"). No se sabe cuánto pesan, pero confirma que Google lo mide.

Un **embedding** convierte el contenido de una página en números que capturan su significado: páginas de temas parecidos quedan cerca, como puntos en un mapa. El promedio de todas es el **centro del sitio**. La medición del agente es una **aproximación** para detectar deriva temática; no reproduce el número de Google. Dilo así en el informe.

## Cómo se hace

1. **Recoger las URLs** con Decodo `map` (lista URLs sin traer contenido), filtrando paginaciones, etiquetas y archivos. O desde el sitemap.
2. **Traer el contenido principal** de cada página con Decodo `scrape_as_markdown` (sin menús ni pies, que ensucian la medición). Usa título + inicio del texto principal. Guarda en `datos/enfoque/`.
3. **Calcular embeddings** con un modelo pequeño local (`sentence-transformers`), el centro (promedio) y la **puntuación de cercanía** de cada página al centro (similitud coseno: cerca de 1 = en tema).
4. **Gráfico** del mapa de páginas (para el informe), marcando las money pages.

## Cómo leerlo

1. **Las páginas más cercanas al centro** dicen de qué cree el modelo que trata el sitio. Si coincide con lo que se vende y las money pages están junto al centro, está bien enfocado. Si el centro está desplazado hacia temas que no generan ingresos, es un hallazgo mayor (casi siempre por el blog).
2. **Money pages vs. resto:** el promedio de cercanía de las money pages debería estar a la par o por encima del resto. Si las páginas comerciales puntúan por debajo del blog, el sitio le dice a Google que lo importante es otra cosa.
3. **Los bordes:** las páginas por debajo del corte suelen ser posts sin relación con el producto.

### Busca el patrón, no el título

Dos patrones se repiten en blogs descuidados (y coinciden con lo que Lily Ray observa en sitios golpeados por actualizaciones de Google):

- **Tandas:** decenas de posts publicados en pocos días, con la misma estructura, sobre temas en los que la empresa no tiene experiencia real (contenido a escala).
- **Listas autopromocionales:** "mejores alternativas a X" donde la marca propia siempre va primera. Toma una muestra de 20 y cuenta en cuántas se pone primera.

Un sitio con ambos patrones tiene un riesgo concreto. No significa borrarlo todo: significa decidir qué hacer antes de que lo decida una actualización.

## Qué hacer con los posts fuera de tema

La misma pregunta de la fase de salud: **¿es una página importante?**

| Situación | Qué hacer |
|---|---|
| Trae tráfico real, enlaces o citas de IA | **No se borra.** Se deja o se conecta de vuelta con lo que se vende |
| No aporta nada y hay una página muy relacionada en el sitio | **Fusionar** en esa página y redirigir con **301** |
| No aporta nada y no hay página relacionada | **Dejarla ir: 404** (no redirigir a la home) |

**Más importante que quitar outliers es fortalecer el centro:** los posts que sí están en tema deben enlazar a las money pages. El endpoint **`on_page/links`** de DataForSEO lista todos los enlaces internos: muestra qué posts ya apuntan a las money pages y cuáles no aportan nada. Insertar los enlaces es trabajo manual del cliente; el agente dice dónde faltan.

Skills de apoyo, **solo en modo diagnóstico**: `interlinking-builder` (dónde faltan enlaces hacia money pages) y `arquitectura-web-seo` (problemas de estructura que diluyen el tema). No rediseñes el sitio: señala el problema y la corrección.

## Resultado de la fase

Mapa de enfoque, centro del sitio, promedio money pages vs. resto, lista de outliers con decisión (dejar / conectar / fusionar+301 / 404), patrones detectados, y posts en tema que no enlazan a money pages.
