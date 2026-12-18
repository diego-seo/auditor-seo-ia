# Tu primera auditoría

Esta guía explica cómo pedirle al agente una auditoría completa, qué te va a preguntar, qué te va a pedir que apruebes, cuánto cuesta y cómo revisar el informe antes de entregarlo.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Abre Claude Code en la carpeta del agente y comprueba con `/mcp` que están conectados **DataForSEO**, **Decodo**, **Chrome DevTools** y **Composio** (con Search Console, Analytics 4 y Bing).
> 2. Escribe: *"Haz una auditoría de https://www.ejemplo.com"*.
> 3. Responde a las preguntas de arranque (mercado, marca, competidores, accesos y presupuesto) y aprueba cada tanda de gasto cuando te la pida.
> 4. Al final, haz tú las comprobaciones de interfaz (sección 6) y revisa el PDF con la lista de la sección 7.
> 5. El informe queda en `Proyectos/<dominio>/informe/` (HTML y PDF).

---

## Índice

1. [Antes de empezar](#1-antes-de-empezar)
2. [Pedir la auditoría](#2-pedir-la-auditoría)
3. [Lo que te va a preguntar](#3-lo-que-te-va-a-preguntar)
4. [Las fases, una a una](#4-las-fases-una-a-una)
5. [Cuánto cuesta y cuánto tarda](#5-cuánto-cuesta-y-cuánto-tarda)
6. [Lo que tienes que mirar tú](#6-lo-que-tienes-que-mirar-tú)
7. [Revisar el informe antes de entregarlo](#7-revisar-el-informe-antes-de-entregarlo)
8. [Qué queda en la carpeta del proyecto](#8-qué-queda-en-la-carpeta-del-proyecto)
9. [Plan gratuito](#9-plan-gratuito)
10. [Problemas frecuentes](#10-problemas-frecuentes)

---

## 1. Antes de empezar

Necesitas tener hechas las guías anteriores:

| Guía | Para qué la necesitas en la auditoría |
|---|---|
| [`02-requisitos.md`](02-requisitos.md) | Claude Code, Python (`py`), Node.js y Chrome |
| [`01-composio.md`](01-composio.md) | Search Console, Analytics 4 y Bing Webmaster del **cliente** (si ya los tienes con un MCP directo, sirve igual) |
| [`03-dataforseo.md`](03-dataforseo.md) | Keywords, rankings, SERP, enlaces y visibilidad en IA. **Pon un límite de gasto** |
| [`04-decodo.md`](04-decodo.md) | Ver la página como un bot de IA (sin JavaScript) |
| [`05-chrome-devtools.md`](05-chrome-devtools.md) | Lighthouse, rendimiento y capturas |
| [`07-logs-del-servidor.md`](07-logs-del-servidor.md) | Opcional: si el cliente te entrega los logs |
| [`08-serpapi.md`](08-serpapi.md) | Opcional: medir gratis el Modo IA de Google |

**Del cliente necesitas, como mínimo, acceso a su Search Console.** Sin él, la auditoría pierde la indexación, las consultas reales y el CTR. Analytics 4 y Bing Webmaster son muy recomendables. Los logs del servidor son opcionales.

> **Comprobación rápida:** escribe `/mcp` en Claude Code. Deben aparecer los cuatro servidores como conectados. Si alguno falla, pídele al agente *"revisa por qué no funciona X"*: sabe diagnosticar su propia instalación (ver [`99-problemas-frecuentes.md`](99-problemas-frecuentes.md)).

---

## 2. Pedir la auditoría

Abre Claude Code **en la carpeta del agente** (la que contiene `CLAUDE.md`) y escribe algo como:

> *Haz una auditoría de https://www.ejemplo.com*

El agente:

1. Lee su memoria (`Memoria/`) y la metodología (`Skills/auditoria-seo-ia/`).
2. Crea la carpeta del proyecto copiando `Proyectos/_plantilla/` a `Proyectos/ejemplo.com/`.
3. Rastrea el sitio para entender qué vende y te hace las preguntas de arranque.

No tienes que saber el orden de las fases ni qué herramienta usar: el agente sigue la metodología. Tu papel es **responder, aprobar el gasto y revisar**.

---

## 3. Lo que te va a preguntar

El agente no inventa datos: si algo no lo puede deducir de la web, te lo pregunta. Todo queda guardado en `Proyectos/<dominio>/proyecto.md`.

| Pregunta | Ejemplo | Consejo |
|---|---|---|
| Mercado e idioma | Colombia, español | Define el país de todas las búsquedas y de las respuestas de IA |
| Marca y variantes | «Acme», «Acme S.A.S.», «ACME» | Incluye siglas y el nombre legal: así se detectan todas las menciones |
| Competidores reales (3 a 5) | Los que el cliente pierde en las licitaciones | Valídalos con el cliente. El agente te propondrá algunos a partir de Google |
| Accesos | Search Console, Analytics 4, Bing, logs | Lo que no haya se marcará como "sin datos" en el informe |
| Preguntas para la IA (prompts) | «¿Cuáles son las mejores empresas de X en Colombia?» | Ver abajo |
| Presupuesto | «Máximo 3 USD en DataForSEO» | El agente no lo superará sin preguntarte |

### Los prompts: cuántos y de qué tipo

Son las preguntas que haría un comprador a ChatGPT, Claude o Gemini. La guía de método recomienda **12 prompts × 20 repeticiones**. Si quieres gastar menos, puedes bajar a 4 prompts y 5 repeticiones, pero **conserva uno de cada tipo**:

| Tipo | Ejemplo |
|---|---|
| Categoría | «¿Cuáles son las mejores empresas de [categoría] en [país]?» |
| Sector o caso de uso | «Necesito [servicio] para [sector o caso de uso], ¿qué empresa me recomiendas?» |
| Local (si aplica) | «¿Qué empresas de [categoría] hay en [ciudad]?» |
| Alternativas a un competidor | «¿Qué alternativas a [competidor principal] hay?» |

> El prompt «alternativas a [competidor]» suele ser el más revelador: muestra si la IA ya propone a la marca como alternativa del líder, algo que los otros prompts no enseñan.

Con pocas repeticiones las cifras son **orientativas**, y el informe lo dice.

---

## 4. Las fases, una a una

El agente recorre 9 fases en orden. Para que una IA recomiende una página tienen que pasar cuatro cosas: **encontrarla, leerla, confiar en ella y elegirla**. Las fases siguen ese mismo orden.

| Fase | Qué hace el agente | Qué te pide a ti |
|---|---|---|
| **0. Arranque** | Rastrea el sitio y arma la ficha del cliente | Las preguntas de la sección 3 |
| **1. Money pages** | Lista las búsquedas que traen dinero (producto, servicios, sectores, casos de uso, comparativas, precio, ubicación) y comprueba si hay una página para cada una | Aprobar el gasto en keywords (céntimos) |
| **2. Acceso** | robots.txt, prueba de los bots de IA, HTML inicial frente a renderizado (lo que lee Google), página sin JavaScript, indexación en Search Console, Bing | Nada (salvo los logs, si los hay) |
| **3. Salud** | Lighthouse, Core Web Vitals, enlaces rotos, redirecciones | Nada |
| **4. Confianza** | Enlaces frente a competidores, huecos de enlaces, menciones de marca, schema | Aprobar el gasto en enlaces y menciones |
| **5. Línea base** | Posiciones y CTR en Search Console, canibalización, AI Overview y Modo IA de Google, y las preguntas a ChatGPT, Claude y Gemini | **Aprobar la tanda de IA** (la más cara) |
| **6. Cobertura** | Cruza las preguntas que hacen el comprador y la IA con lo que responden las páginas | Nada |
| **7. Enfoque** *(opcional)* | Comprueba si el blog se aleja de lo que vende | Decidir si se hace (necesita librerías pesadas; en sitios pequeños se revisa a mano) |
| **8. Plan e informe** | Ordena los hallazgos y genera el HTML y el PDF | Revisarlo (sección 7) |

**Al cerrar cada fase**, el agente recorre una lista de control con todos los pasos del método (`Skills/auditoria-seo-ia/references/lista-de-control.md`). Lo que no se pudo hacer **no se omite**: va al apartado "Lo que no se pudo comprobar" del informe, con el motivo y qué acceso haría falta.

### Cómo es el plan del informe

El informe empieza por el plan y lo ordena siempre en cuatro bloques:

1. **Acceso:** si Google y la IA no llegan a las páginas, nada más importa.
2. **Money pages:** que existan y respondan lo que pregunta el comprador.
3. **Enfoque y confianza:** schema, ficha de Google, directorios y menciones.
4. **Contenido de apoyo:** solo al final.

Cada acción dice qué hacer, en qué páginas, por qué, con qué evidencia, quién debería hacerlo y cuánto esfuerzo supone. Lo que no impide que una página importante sea encontrada, leída o entendida va al anexo.

---

## 5. Cuánto cuesta y cuánto tarda

**El agente te enseña una estimación antes de cada tanda de gasto y espera tu confirmación.** Estos son costes orientativos para un sitio pequeño (unas 15 páginas) con 4 prompts:

| Parte | Qué se pidió | Coste aproximado |
|---|---|---|
| Keywords y rankings (Labs) | Sugerencias, keywords posicionadas, competidores | ~0,10 USD |
| SERP de Google | 11 búsquedas con AI Overview + 3 en Modo IA | ~0,05 USD |
| Enlaces | Resumen de 5 dominios + huecos frente a 2 competidores | ~0,10 USD |
| Menciones de marca (LLM Mentions) | 2 consultas | ~0,20 USD |
| ChatGPT y Gemini | 40 respuestas con búsqueda web | ~0,16 USD |
| **Claude** | 18 respuestas con búsqueda web | **~0,90 USD** |
| Prueba de memoria | 9 respuestas sin búsqueda web | ~0,03 USD |
| Modo IA de Google con SerpApi *(opcional)* | 8 preguntas × 3 repeticiones = 24 búsquedas | **0 USD** (plan gratuito, ver [`08-serpapi.md`](08-serpapi.md)) |
| **Total DataForSEO** | | **~1,50–1,60 USD** |

> **Lo caro es Claude:** cada respuesta con búsqueda web cuesta unos **0,05 USD**, más de diez veces que ChatGPT o Gemini (unos 0,004 USD). Con el método completo (12 prompts × 20 repeticiones) Claude solo costaría unos 12 USD. Si las respuestas de Claude se repiten casi idénticas, el agente puede hacer menos corridas de Claude: díselo al aprobar el presupuesto.

Search Console, Analytics 4, Bing, Decodo (dentro de su plan) y Chrome DevTools no tienen coste por consulta.

**Tiempo:** cuenta con varias horas de trabajo del agente, con paradas para tus aprobaciones. Lo que más tarda son las corridas de IA (una llamada por respuesta) y, en sitios grandes, el rastreo y la fase de cobertura.

---

## 6. Lo que tienes que mirar tú

Hay cinco comprobaciones que las API no permiten hacer. El informe las deja en "Lo que no se pudo comprobar". Si tienes acceso, son 5 minutos y conviene hacerlas antes de entregar:

| Dónde | Qué mirar | Qué debe decir |
|---|---|---|
| Search Console → **Seguridad y acciones manuales** | Penalizaciones manuales y problemas de seguridad | «No se han detectado problemas» |
| Search Console → **Configuración → IA generativa en la Búsqueda** | Si el sitio se incluye en AI Overviews y Modo IA | «Incluir» (salvo que haya un motivo de peso) |
| Bing Webmaster → **Sitemaps** e **IndexNow** | Sitemap enviado y IndexNow activo | Sitemap sin errores; IndexNow activado |
| Bing Webmaster → **AI Performance** | Qué páginas cita Copilot | Anota las páginas citadas: es el único dato oficial de citas en IA |
| Search Console → **Inspección de URL → Probar URL publicada → Ver página probada → HTML** (solo si el agente marcó en rojo el HTML inicial frente al renderizado) | El HTML que Google obtiene al renderizar y los recursos que no pudo cargar | El contenido, el title, el canonical y los enlaces de la página están ahí, sin recursos bloqueados |

Si encuentras algo, díselo al agente: lo añade como hallazgo y regenera el informe.

---

## 7. Revisar el informe antes de entregarlo

El agente revisa el PDF página por página antes de dártelo. Aun así, tú lo firmas: dedícale 10 minutos con esta lista.

- [ ] **El resumen se entiende sin saber SEO.** Si tu cliente no entendería una frase, pídele al agente que la reescriba.
- [ ] **Las cifras de IA dicen cuántas respuestas hay detrás** (por ejemplo, «40 respuestas, orientativo»).
- [ ] **Cada acción tiene evidencia legible:** una cifra, un fragmento o una captura, no la ruta de un archivo.
- [ ] **Nada parece inventado.** Ante la duda, pregunta *"¿de dónde sale este dato?"*: el agente te dirá el archivo de `datos/`.
- [ ] **"Lo que no se pudo comprobar" está completo** y tiene sentido para este cliente.
- [ ] **El plan es corto y ordenado** (unas 10–15 acciones), no una lista de 200 puntos.
- [ ] **Diseño:** sin textos cortados, sin títulos solos al pie de página, colores coherentes (verde correcto, ámbar atención, rojo bloqueante).

Para cambiar algo, pídelo en lenguaje normal (*"quita la sección X"*, *"pon esta acción antes"*): el agente edita `informe.json` y vuelve a generar el HTML y el PDF.

> **El agente nunca envía el informe.** Si lo pides, deja un **borrador** en Gmail con el PDF adjunto y lo envías tú.

---

## 8. Qué queda en la carpeta del proyecto

```
Proyectos/ejemplo.com/
├── proyecto.md        ← datos del cliente, competidores, prompts, presupuesto y estado de cada fase
├── brief/             ← ficha del cliente (site-brief.md)
├── datos/             ← todas las respuestas en bruto, con fecha (lo pagado no se vuelve a pedir)
│   ├── ia/prompts/    ← cada respuesta de ChatGPT, Claude y Gemini
│   ├── ia/memoria/    ← la prueba de memoria
│   └── serp-ia/       ← AI Overview y Modo IA de Google
├── logs/              ← logs del cliente (se borran al terminar: contienen IP de visitantes)
└── informe/
    ├── informe.json   ← el contenido del informe
    ├── informe.html   ← el informe, un solo archivo autónomo
    └── informe.pdf    ← el mismo informe en PDF
```

**Guarda la carpeta `datos/`.** Si dentro de unos meses repites la auditoría, el agente puede comparar con estos datos sin pagarlos otra vez.

---

## 9. Plan gratuito

Para hacer una auditoría de prueba sin gastar:

| Pieza | Gratis | Límite |
|---|---|---|
| DataForSEO | **1 USD** de crédito al crear la cuenta | No alcanza para la parte de Claude: haz la prueba solo con ChatGPT y Gemini y pocas repeticiones |
| Search Console, Analytics 4, Bing Webmaster | Sí | Sin límite práctico para una auditoría |
| Composio | 10.000 llamadas al mes, sin tarjeta | Una auditoría usa unas pocas decenas |
| Decodo | 10.000 peticiones al mes, sin tarjeta | De sobra para una auditoría |
| Chrome DevTools | Sí | Sin límite |

Con 1 USD sale una auditoría reducida: keywords, SERP y AI Overview, enlaces básicos, y 2–3 prompts en ChatGPT y Gemini. Para Claude y las menciones de marca hace falta recargar (mínimo 50 USD en DataForSEO, que no caducan).

---

## 10. Problemas frecuentes

| Problema | Causa | Solución |
|---|---|---|
| *"Search Console no devuelve datos"* | La cuenta conectada en Composio no tiene acceso a esa propiedad | Pide al cliente que añada tu correo como usuario en Search Console, o conecta su cuenta |
| *"Los sitemaps dicen 0 páginas indexadas"* | El campo «indexed» de la API de Search Console no es fiable | Ignóralo: el agente comprueba la indexación con la inspección de URL |
| *El gasto de IA sale más alto de lo previsto* | Claude cuesta unos 0,05 USD por respuesta con búsqueda web | Reduce las corridas de Claude, o pídele al agente que use cola estándar donde se pueda |
| *Chrome DevTools no arranca: "The browser is already running"* | Otra sesión de Claude Code está usando el mismo perfil de Chrome | Cierra la otra sesión, o configura Chrome DevTools con `--isolated` ([`05-chrome-devtools.md`](05-chrome-devtools.md)) |
| *Una respuesta de la IA sale cortada* | Las respuestas muy largas de las herramientas se recortan al mostrarse | El agente las recupera enteras con `scripts/volcar_fuente.sh`; no hace falta repetir (ni pagar) la llamada |
| *"LLM Mentions no tiene datos de ChatGPT para mi país"* | La plataforma `chat_gpt` de LLM Mentions solo cubre EE. UU. en inglés | El agente usa la plataforma `google` (AI Overviews) para otros países |
| *El informe dice "sin datos" en muchos puntos* | Faltan accesos (logs, Analytics, interfaz de Search Console) | Es correcto: mejor "sin datos" que inventar. Consigue los accesos y pide que se completen esos puntos |

Para cualquier otro problema, pregúntale al propio agente: *"¿por qué falla X?"*. Revisa su instalación, explica la causa y te propone la solución antes de cambiar nada.
