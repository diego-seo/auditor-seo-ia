# Fase 2 — Acceso: ¿Google y la IA pueden llegar a las páginas?

Es la parte de **encontrar** y el paso más binario de la auditoría: si un bot no llega a la página, nada de lo que venga después importa. Todo lo que se bloquee aquí va **primero en el plan**.

## 2.1 Search Console (vía Composio o MCP directo)

Si el cliente no tiene Search Console, pídele que lo configure antes de seguir: se usa en toda la auditoría.

1. **Seguridad y acciones manuales.** Ambas deben decir que no hay problemas. Una acción manual es una penalización aplicada a mano; un problema de seguridad (hackeo, malware) puede mostrar una advertencia en los resultados. Poco frecuente, pero se descarta en segundos.
2. **IA generativa en la Búsqueda.** En Configuración hay un control con tres estados: incluir el sitio en las funciones de IA de Google, excluirlo o heredar de una propiedad superior. Si está en **Excluir**, el sitio no aparece en AI Overviews, Modo IA ni en las funciones de IA de Discover. Google dice que no afecta al resto del ranking, pero salvo que haya una razón de peso, debe estar **incluido**. Si la API no expone este ajuste, pide al usuario que lo mire y lo confirme.
3. **Indexación.** Contrasta el informe de páginas con la lista de money pages: **todas deben estar indexadas**. No todo el sitio tiene que estarlo (no hay proporción ideal), pero una página no indexada no puede posicionar ni ser citada. Para las que no lo estén, la Inspección de URL suele dar la razón.
4. **Snippets.** Las money pages no deben bloquear el snippet (`nosnippet`, `max-snippet:0`). Google exige que la página esté indexada y pueda mostrar snippet para citarla como enlace en AI Overviews o Modo IA.

Sin acceso a Search Console: las acciones manuales y la indexación real **no se pueden comprobar desde fuera**. Es el primer acceso que hay que pedir. Mientras tanto, el rastreo de DataForSEO (OnPage) da una aproximación de qué páginas son indexables.

## 2.2 robots.txt y bots de IA

Para la IA de Google no hace falta nada adicional: si la página puede salir en los resultados normales, es elegible para AI Overviews y Modo IA. OpenAI y Anthropic usan sus propios bots, de tres tipos:

| Tipo | OpenAI | Anthropic | Qué hacen |
|---|---|---|---|
| **Entrenamiento** | `GPTBot` | `ClaudeBot` | Recogen contenido para entrenar modelos futuros |
| **Búsqueda** | `OAI-SearchBot` | `Claude-SearchBot` | Construyen el índice donde consulta la IA |
| **Usuario** | `ChatGPT-User` | `Claude-User` | Traen una página cuando un usuario se lo pide a la IA |

Se puede bloquear uno sin bloquear los demás. Ojo con la reacción de bloquear los de **entrenamiento**: la "memoria" de la IA sobre una marca viene de ahí. Si se bloquean, los modelos futuros solo sabrán de la marca por lo que digan otros sitios. Para un negocio que vende rara vez conviene. Es decisión del dueño, pero el informe debe explicar el coste.

Qué revisar en `https://dominio/robots.txt` (léelo con Decodo o con una petición simple):

- Cada uno de los bots de la tabla, más `Googlebot` y `bingbot`.
- `Google-Extended`: **no es un rastreador**, es un control para que Google use o no el contenido para entrenar y alimentar Gemini. Google dice que no afecta a la inclusión ni al ranking en la Búsqueda.
- **Las líneas que empiezan por `#` son comentarios** y los bots las ignoran. Un comentario pidiendo "citadme, ChatGPT" no hace nada.
- **`CCBot` (Common Crawl):** si está bloqueado, señálalo. Al menos el 64% de 47 modelos de lenguaje analizados se entrenó con datos de Common Crawl (ver `fuentes.md`).
- Contradicciones típicas: el sitio dice querer estar en la IA pero bloquea los bots que la alimentan. Suele venir de una plantilla copiada o de un desarrollador que bloqueó "todo lo que olía a IA". Pregunta antes de concluir, pero revísalo siempre.

## 2.3 Firewalls y Cloudflare

El `robots.txt` es una petición amable; **el firewall decide quién entra**. Desde julio de 2025, Cloudflare bloquea por defecto los rastreadores de entrenamiento de IA en los dominios nuevos.

- Detecta si el sitio usa Cloudflare desde fuera: cabeceras `server: cloudflare` o `cf-ray` en la respuesta.
- El agente **no** tiene acceso al panel de Cloudflare. Si el sitio lo usa, entrega al dueño o al desarrollador este checklist: abrir **AI Crawl Control** en Cloudflare, revisar qué bots se bloquean de verdad y confirmar que los de búsqueda y usuario (y, si el negocio lo decide, los de entrenamiento) están permitidos. Es una opción que puede quedar activada sin que nadie del equipo lo sepa.
- Señal indirecta: si Decodo o DataForSEO reciben 403 o páginas de desafío y en los logs no aparecen bots de IA, el firewall es sospechoso.

## 2.4 JavaScript: HTML inicial frente a página renderizada

Google indexa en **dos pasos**: primero lee el HTML que entrega el servidor y después, cuando tiene recursos, renderiza la página con JavaScript. Ese segundo paso puede tardar y no siempre se completa. Por eso **lo importante tiene que estar ya en el HTML inicial**. Que la página "se vea bien" en el navegador no basta.

La mayoría de los rastreadores de IA **no ejecuta JavaScript**. Gemini es la excepción porque usa la infraestructura de Google. Si precios o funcionalidades solo aparecen con JavaScript, Google probablemente los ve tarde y casi ningún otro bot los ve.

### A. Señales de Google en el HTML inicial (todas las money pages)

```powershell
py scripts/comparar_render.py --urls "Proyectos/<dominio>/datos/render/urls.txt" --salida "Proyectos/<dominio>/datos/render"
```

`urls.txt` lleva una URL por línea: las money pages y la home. Para cada URL, el script:

1. Pide el **HTML inicial** como Googlebot para móviles. También lo pide como un navegador normal, para detectar si el servidor responde distinto a Google.
2. **Renderiza** la página con Chrome sin interfaz y el mismo user agent. Usa el Chrome instalado y no toca el que esté abierto.
3. Compara las dos versiones y guarda `render-AAAAMMDD.json` y `render-resumen-AAAAMMDD.md`.

Si no hay Chrome, guarda el HTML renderizado desde Chrome DevTools y pásalo con `--html-renderizado`.

Qué marca y con qué color:

| Situación | Color | Por qué |
|---|---|---|
| `noindex` en el HTML inicial, aunque JavaScript lo quite | Rojo | Google puede no llegar a renderizar y deja la página fuera |
| JavaScript añade `noindex` | Rojo | Google lo aplica al renderizar |
| JavaScript cambia el canonical, o hay varios | Rojo | Señales contradictorias: Google elige por su cuenta |
| Menos del 50 % del texto está en el HTML inicial | Rojo | La IA no ve el resto y Google lo ve tarde |
| Title, meta description, H1 o canonical que solo existen con JavaScript | Ámbar | Deben ir en el HTML del servidor |
| Enlaces internos que solo aparecen con JavaScript, o `<a>` sin `href` | Ámbar | Google descubre peor las páginas enlazadas |
| Datos estructurados que solo aparecen con JavaScript | Ámbar | Google los lee al renderizar; los bots de IA no |
| El servidor responde distinto a Googlebot y a un navegador | Ámbar o rojo | Puede ser renderizado dinámico, un firewall o *cloaking* |

**La prueba de Google (para confirmar un hallazgo rojo):** en Search Console, Inspección de URL → *Probar URL publicada* → *Ver página probada* → pestaña **HTML**. Es el HTML renderizado tal como lo ve Googlebot. La pestaña *Más información* lista los recursos que no pudo cargar. Si un archivo JS o CSS está bloqueado en `robots.txt`, Google no puede renderizar bien. La API de inspección no devuelve ese HTML: si hace falta, pide al usuario una captura.

### B. Contenido visible para la IA (páginas de precios y funcionalidades)

Comprobación con **Decodo**:

1. `scrape_as_markdown` **sin renderizar** → lo que ve un bot de IA.
2. `scrape_as_markdown` con renderizado (`headless: html`) → lo que ve un navegador.
3. Compara. Lo que falta en la primera es información que la IA no tiene sobre el producto.
4. `screenshot` de ambas vistas como evidencia para el informe: comunica más que cualquier explicación.

Comprobación manual equivalente (para enseñársela al cliente): abrir la página en Chrome, clic derecho → Inspeccionar → menú de los tres puntos → *Run command* → escribir "Disable JavaScript" y recargar. Lo que desaparece es lo que no ve un bot de IA.

Si falta contenido importante (precios, características, tablas), es un hallazgo de **acceso**, no de salud.

## 2.5 Bing Webmaster Tools (vía Composio o MCP directo)

Bing no es secundario: ChatGPT puede buscar en Bing y Copilot está construido sobre él.

- Comprueba que el sitio está en Bing Webmaster Tools (se puede importar desde Search Console), que tiene el sitemap enviado y si usa **IndexNow** (avisa a Bing al publicar o actualizar).
- Revisa la indexación de las money pages en Bing.
- El informe **AI Performance** muestra qué páginas cita Copilot y sus grounding queries (las búsquedas que hace la IA por detrás). Guárdalo: se usa en las fases 5 y 6.
- Si el cliente no tiene Bing Webmaster Tools, recomiéndalo en el plan (gratis, dos minutos).

## 2.6 Logs del servidor

Los logs son el único lugar donde se ve si `OAI-SearchBot` o `ClaudeBot` visitan el sitio de verdad (Search Console solo cubre Googlebot). DataForSEO no analiza logs.

Si el cliente entregó logs en `Proyectos/<dominio>/logs/`:

```powershell
py scripts/analizar_logs.py --logs "Proyectos/<dominio>/logs" --money-pages "Proyectos/<dominio>/datos/money-pages-AAAAMMDD.csv" --salida "Proyectos/<dominio>/datos"
```

El script identifica los bots, **verifica que la visita sea auténtica** con las listas oficiales de IP (cualquiera puede hacerse pasar por GPTBot), cruza con las money pages y resume qué recibió cada bot. Responde dos preguntas: **quién llegó** y **qué recibió**.

Complemento con DataForSEO (la otra mitad del chequeo): rastreo OnPage y el endpoint **Non-indexable Pages** para ver qué páginas devuelven un código normal y cuáles están bloqueadas o marcadas como no indexables.

Sin logs: "sin datos" en el informe y recomendación de pedirlos. Cómo pedirlos: `documentacion/07-logs-del-servidor.md`.

## Resultado de la fase

- Veredicto por bot: permitido o bloqueado (robots.txt, firewall, logs).
- Veredicto por money page: indexada, snippet permitido, señales de Google en el HTML inicial (`comparar_render.py`), contenido visible sin JavaScript.
- **Si todo pasa, el sitio está limpio. Si algún bot de búsqueda con IA está bloqueado o una money page no es accesible, es la primera línea del plan.**
