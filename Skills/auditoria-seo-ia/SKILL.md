---
name: auditoria-seo-ia
description: Metodología completa para auditar un sitio web en SEO y visibilidad en IA (Google, ChatGPT, Claude, Gemini) y entregar un plan de mejoras priorizado. Úsalo siempre que el usuario pida "auditar un sitio", "auditoría SEO", "auditoría de visibilidad en IA", "auditoría GEO/AEO", "revisar si la IA recomienda mi marca", "empezar la auditoría de <dominio>" o continuar una fase de una auditoría en curso. Coordina los demás skills y herramientas (DataForSEO, Decodo, Chrome DevTools, Composio) fase por fase.
---

# Auditoría SEO y de visibilidad en IA

Este skill es el **guion** de la auditoría. Recorre las fases en orden: cada una depende de la anterior. El detalle de cada fase (qué mirar, con qué herramienta, cómo decidir) está en `references/`. **Lee el archivo de cada fase antes de ejecutarla.**

## Antes de empezar

1. Lee `Memoria/` (aprendizajes, errores, apis).
2. Si el proyecto no existe, crea `Proyectos/<dominio-sin-www>/` copiando `Proyectos/_plantilla/` y rellena `proyecto.md` con el usuario: dominio, país y idioma del mercado, nombre de la marca y variantes, competidores reales (3 a 5), accesos disponibles (Search Console, Analytics, Bing, Clarity, logs, Cloudflare).
3. Comprueba qué herramientas están conectadas (`claude mcp list` o probando una llamada barata). Si falta alguna, sigue con el resto y anótalo para el informe. Search Console, Analytics 4 y Bing pueden llegar por Composio o por un MCP directo del usuario: si hay dos vías para el mismo servicio, pregunta cuál usar (regla completa en `CLAUDE.md`).
4. Estima el coste de las fases de pago (sobre todo la 5) y confírmalo con el usuario antes de lanzarlas.

## Las fases

| # | Fase | Referencia | Resultado que deja en el proyecto |
|---|---|---|---|
| 0 | **Arranque**: qué vende, a quién, contra quién | skill `site-brief-builder` | `brief/site-brief.md` |
| 1 | **Money pages**: búsquedas que traen ingresos y si hay página para cada una | `references/01-money-pages.md` | Tabla de 7 tipos × página existente o hueco |
| 2 | **Acceso**: ¿Google y la IA llegan? (Search Console, robots.txt, Cloudflare, JavaScript, Bing, logs) | `references/02-acceso.md` | Veredicto por bot y por money page |
| 3 | **Salud**: solo lo que impide encontrar, leer o entender una página importante | `references/03-salud.md` | Lista corta de problemas reales |
| 4 | **Confianza**: menciones, enlaces de confianza que tienen los competidores, schema Organization + sameAs | `references/04-confianza.md` | Huecos de enlaces y menciones, estado del schema |
| 5 | **Línea base** en Google (posiciones, CTR, canibalización) y en la IA (memoria, búsqueda, fuentes, Mention Gap) | `references/05-linea-base.md` | Métricas por money page y por prompt |
| 6 | **Cobertura de preguntas**: qué le falta responder a cada money page y dónde va cada pregunta | `references/06-cobertura-preguntas.md` | Preguntas faltantes por página, con destino |
| 7 | **Enfoque** *(opcional)*: ¿el sitio está centrado en lo que vende? Posts fuera de tema | `references/07-enfoque.md` | Mapa de cercanía al centro, outliers y qué hacer |
| 8 | **Plan priorizado** | `references/08-plan.md` | El plan, primero en el informe |

## Reglas que aplican a todas las fases

- **Encontrar → leer → confiar → elegir.** Si una fase anterior está rota (por ejemplo, un bot de IA bloqueado), eso va primero en el plan aunque las siguientes también tengan problemas.
- **La prueba del ruido:** un problema entra al plan solo si impide que una **página importante** (money pages, y cualquier página con tráfico, enlaces o citas de IA) sea encontrada, leída o entendida.
- **Una sola respuesta de IA no dice nada.** Las respuestas cambian en cada corrida: mide frecuencias sobre muchas corridas, nunca "la posición en la IA".
- **Search Console manda.** Cuando un dato propio (Search Console, Analytics) y una estimación externa (DataForSEO Labs) no coincidan, manda el propio.
- **Guarda los datos en bruto** en `datos/` con fecha (`AAAAMMDD`) antes de analizarlos.
- **Sin datos ≠ limpio.** Lo que no se pudo comprobar se dice así en el informe, con el motivo y qué acceso haría falta.
- **Lista de control obligatoria.** Al cerrar cada fase recorre `references/lista-de-control.md`: cada punto acaba en un hallazgo, en `sin_datos` o en "no aplica" con su motivo. Nada se omite en silencio.
- **Evidencia en cada hallazgo:** dato, captura o fuente, escrita para que el cliente la entienda (la cifra o el fragmento, no la ruta de un archivo de `datos/`). Para citar estudios, usa `references/fuentes.md`.
- **Las comparativas se valoran por la IA, no por el volumen de Google.** Una página honesta frente a cada competidor real va en el bloque Money pages aunque Google dé pocas búsquedas.
- **No conviertas la auditoría en una lista de 200 puntos.** Pocos hallazgos, bien ordenados y accionables.

## Qué NO cubre el agente (dilo en el informe si aplica)

- Respuestas de **Bing Copilot** (no hay herramienta conectada que las recoja).
- **Perplexity** (fuera del alcance acordado: se miden ChatGPT, Claude y Gemini).
- Respuestas reales de la interfaz de búsqueda de **Claude**: solo se consulta el modelo (LLM Responses), no hay scraper de su búsqueda.
- La configuración interna de **Cloudflare** y los **logs** si el cliente no los entrega.
- Cambiar nada en el sitio: el plan lo ejecuta el cliente o su desarrollador.
