# SerpApi: el Modo IA de Google gratis

**SerpApi** es un servicio que devuelve los resultados de Google en un formato que el agente puede leer. El agente lo usa para una sola cosa: **medir si tu cliente aparece en el Modo IA de Google** (Google AI Mode) cuando un comprador pregunta por su categoría sin nombrar la marca.

Es **opcional** y **gratis**: el plan gratuito da 250 búsquedas al mes y una auditoría usa unas 24. Si no lo conectas, el agente mide el Modo IA con DataForSEO, que cuesta céntimos.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Crea una cuenta gratis en https://serpapi.com y copia tu clave de API desde https://serpapi.com/manage-api-key.
> 2. Pídele al agente *"Conecta SerpApi en Composio"*, abre el enlace que te da y pega ahí la clave (nunca en el chat).
> 3. Prueba en Claude Code: *"¿Tengo SerpApi conectado en Composio?"*.
> 4. En la auditoría, el agente lo usará solo para el Modo IA de Google.

---

## Índice

1. [Qué mide el agente con SerpApi](#1-qué-mide-el-agente-con-serpapi)
2. [Crear la cuenta](#2-crear-la-cuenta)
3. [Conectar SerpApi](#3-conectar-serpapi)
4. [Comprobar que funciona](#4-comprobar-que-funciona)
5. [Cómo se usa en la auditoría](#5-cómo-se-usa-en-la-auditoría)
6. [Plan gratuito y cuánto gasta una auditoría](#6-plan-gratuito-y-cuánto-gasta-una-auditoría)
7. [Seguridad](#7-seguridad)
8. [Problemas frecuentes](#8-problemas-frecuentes)

---

## 1. Qué mide el agente con SerpApi

Le hace al Modo IA de Google **8 preguntas de comprador**:

- **7 sin nombrar al cliente:** categoría, caso de uso, norma local, tarea diaria, alternativas, precio y geografía.
- **1 de control**, que sí lo nombra («¿Qué es [marca] y qué opinan de ella?»). No cuenta para el puntaje.

Por cada respuesta anota:

| Dato | Qué significa |
|---|---|
| **Mencionada** | La IA escribe el nombre del cliente en la respuesta |
| **Citada** | La IA usa una página del cliente como fuente |
| **Posición** | En qué orden aparece frente a los competidores seguidos |
| **Competidores** | Qué marcas recomienda en su lugar |
| **Fuentes** | De qué webs saca la respuesta |

El hallazgo más útil suele ser **«citada pero no mencionada»**: la IA leyó la web del cliente para aprender del tema y después recomendó a otro. Eso no se arregla con más artículos, sino con páginas que respondan a la pregunta del comprador.

Lo demás de Google (resultados normales, AI Overview, «Otras preguntas») sigue saliendo de DataForSEO.

---

## 2. Crear la cuenta

1. Entra en https://serpapi.com y pulsa **Register**.
2. Regístrate con tu correo o con tu cuenta de Google y confirma el correo.
3. Elige el plan **Free**.
4. Tu clave está en https://serpapi.com/manage-api-key. La necesitas en el paso siguiente. **No la pegues en el chat.**

---

## 3. Conectar SerpApi

Elige **una** de estas tres opciones. Las tres dan los mismos datos.

### Opción A — Composio (recomendada)

Si ya usas Composio para Search Console y Analytics, es lo más fácil:

1. Pídele al agente: *"Conecta SerpApi en Composio"*.
2. Te dará un enlace de Composio. Ábrelo y pega tu clave de SerpApi en el campo que te pide.
3. Dile al agente que ya está. Él comprueba que la conexión quedó activa.

No hay que tocar la configuración de Claude Code: el agente ve SerpApi a través de Composio.

El agente usa la herramienta **Google AI Mode** de SerpApi en Composio. La herramienta de búsqueda general de SerpApi en Composio solo devuelve 5 resultados y no permite elegir país, así que **no** se usa para la búsqueda normal de Google.

### Opción B — Servidor oficial de SerpApi

En PowerShell (escribe tú la clave en lugar de `TU_CLAVE`):

```powershell
claude mcp add --transport http serpapi https://mcp.serpapi.com/mcp --header "Authorization: Bearer TU_CLAVE" --scope user
```

Reinicia Claude Code y comprueba con `/mcp` que aparece **serpapi**.

### Opción C — Script del agente con variable de entorno

Para lanzar muchas búsquedas sin pasar por el chat. En PowerShell:

```powershell
[Environment]::SetEnvironmentVariable("SERPAPI_API_KEY", "TU_CLAVE", "User")
```

Cierra y vuelve a abrir Claude Code. El agente usará `scripts/ai_mode_serpapi.py consultar`, que lee la clave de esa variable sin mostrarla nunca.

> Si tienes SerpApi conectado por dos vías (por ejemplo Composio y el servidor oficial), el agente te pregunta cuál usar.

---

## 4. Comprobar que funciona

Pídele al agente:

> *"Comprueba si SerpApi está conectado, sin hacer ninguna búsqueda."*

Para una prueba real, que gasta **1 búsqueda** de las 250:

> *"Pregúntale al Modo IA de Google, con SerpApi, cuáles son las mejores [tu categoría] en [tu país]."*

---

## 5. Cómo se usa en la auditoría

En la **fase 5 (línea base)** el agente:

1. Te propone las 8 preguntas, a partir de las money pages, y espera tu visto bueno.
2. **Congela el texto** en `datos/serp-ia/prompts-ai-mode.json`. Si una coma cambia, la medición ya no es comparable con otra auditoría.
3. Te dice cuántas búsquedas va a gastar (8 preguntas × 3 repeticiones = 24) y espera tu confirmación.
4. Hace cada pregunta 3 veces, sin caché, desde la ciudad del cliente, y guarda cada respuesta en `datos/serp-ia/ai-mode/`.
5. Las analiza con `scripts/ai_mode_serpapi.py analizar` y lleva el resultado al informe.

Se repite cada pregunta 3 veces porque las respuestas de la IA cambian aunque la pregunta sea la misma. El informe da lo que pasa en la mayoría de las repeticiones, no una respuesta suelta.

---

## 6. Plan gratuito y cuánto gasta una auditoría

| Plan | Precio | Búsquedas al mes | Búsquedas por hora |
|---|---|---|---|
| **Free** | 0 USD | **250** | 50 |

- Solo cuentan las búsquedas que salen bien. **Las que dan error, fallan o vienen de la caché no cuentan.**
- La caché dura **1 hora**: repetir la misma pregunta exacta en esa hora es gratis, pero devuelve la misma respuesta. Por eso en la auditoría se desactiva la caché.

| Escenario | Búsquedas |
|---|---|
| Una auditoría (8 preguntas × 3 repeticiones) | 24 |
| Una auditoría reducida (8 preguntas × 1 repetición) | 8 |
| **Con el plan gratuito al mes** | **unas 10 auditorías completas** |

Mientras pruebas, deja la caché activada y repite la misma pregunta: no gastas nada.

> 💡 Datos consultados en diciembre de 2026 en https://serpapi.com/pricing y https://serpapi.com/google-ai-mode-api.

---

## 7. Seguridad

- **La clave de SerpApi es como una contraseña.** Escríbela solo en Composio, en el comando de PowerShell o en la variable de entorno. Nunca en el chat ni en un archivo del agente.
- Si la compartiste por error, genera una nueva en https://serpapi.com/manage-api-key.
- El agente solo **lee** resultados de Google. No publica nada.

---

## 8. Problemas frecuentes

| Problema | Causa | Solución |
|---|---|---|
| *Error 401* | Clave incorrecta o caducada | Revisa la clave en Composio o en la variable. Repetir no sirve |
| *Error 429* | Se acabaron las 250 búsquedas del mes o las 50 de la hora | El agente detiene toda la tanda y guarda lo hecho. Espera una hora o al mes siguiente; o mide el Modo IA con DataForSEO |
| *Una pregunta sale «no concluyente»* | Google convierte algunos nombres de las listas en enlaces y la API los pierde. Se ve como una frase que empieza raro («…desde [ciudad]: y [marca] son…») | El agente no lo cuenta como «no mencionada». Abre la URL de Google que viene en la respuesta y míralo tú |
| *La ubicación usada no es la pedida* | Google cambió la ciudad de la búsqueda | El agente lo anota: esa respuesta no se puede comparar con otra auditoría |
| *La respuesta no cita fuentes* | La IA respondió sin citar | Es normal a veces. Se guarda igual, con la lista de fuentes vacía |
| *No puedo combinar «sin caché» y «asíncrono»* | La API no lo permite | El agente no los combina |
| *Dos respuestas distintas a la misma pregunta* | Variación normal de la IA | No es un cambio de posicionamiento: por eso se hacen 3 repeticiones |
