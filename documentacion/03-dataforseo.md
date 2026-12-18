# DataForSEO: la fuente de datos SEO y de visibilidad en IA

DataForSEO es una API de datos SEO que se paga por uso. El agente la usa para casi todo lo que se mide desde fuera del sitio:

- **Keywords:** sugerencias, volumen de búsqueda, keywords por las que posiciona un dominio.
- **Google:** SERPs en vivo, posiciones, canibalización.
- **Rastreo técnico:** códigos de respuesta, páginas no indexables, cadenas de redirección, enlaces internos, contenido de cada página.
- **Enlaces:** backlinks y dominios que enlazan a la competencia y no al cliente.
- **Visibilidad en IA:** qué responden ChatGPT, Gemini, Claude y Perplexity cuando un comprador pregunta, qué fuentes citan y dónde se menciona la marca.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Crea tu cuenta en https://app.dataforseo.com/register y recarga saldo.
> 2. En PowerShell:
>    ```powershell
>    claude mcp add --transport http dataforseo https://mcp.dataforseo.com/v3/mcp --scope user
>    ```
> 3. Reinicia Claude Code, ejecuta `/mcp`, elige `dataforseo` y autoriza en el navegador con tu cuenta de DataForSEO.
> 4. En el panel de DataForSEO, pon un **límite de gasto diario**.
> 5. Prueba: *"Consulta en DataForSEO el volumen de búsqueda de 'zapatillas running' en España"*.

---

## Índice

1. [Crear la cuenta y recargar saldo](#1-crear-la-cuenta-y-recargar-saldo)
2. [Poner un límite de gasto (muy recomendado)](#2-poner-un-límite-de-gasto-muy-recomendado)
3. [Conectar DataForSEO a Claude Code](#3-conectar-dataforseo-a-claude-code)
4. [Comprobar que funciona](#4-comprobar-que-funciona)
5. [Qué usa el agente de DataForSEO en cada fase](#5-qué-usa-el-agente-de-dataforseo-en-cada-fase)
6. [Plan gratuito y cuánto cuesta una auditoría](#6-plan-gratuito-y-cuánto-cuesta-una-auditoría)
7. [Seguridad](#7-seguridad)
8. [Problemas frecuentes](#8-problemas-frecuentes)

---

## 1. Crear la cuenta y recargar saldo

1. Entra en **https://app.dataforseo.com/register** y crea la cuenta.
2. Las cuentas nuevas reciben **1 USD de crédito de prueba**. Sirve para comprobar que la conexión funciona, pero no alcanza para una auditoría completa.
3. Para auditar necesitas **recargar saldo**. La recarga mínima es de **50 USD**. Se paga con tarjeta, PayPal o Amazon Pay.
   - No hay suscripción ni cuota mensual: solo pagas lo que consumes.
   - **El saldo no caduca.** 50 USD alcanzan para muchas auditorías (ver [sección 6](#6-plan-gratuito-y-cuánto-cuesta-una-auditoría)).

> 💡 Los importes de esta guía son los publicados por DataForSEO en el momento de escribirla. Confírmalos en **https://dataforseo.com/pricing** antes de presupuestar.

---

## 2. Poner un límite de gasto (muy recomendado)

DataForSEO permite fijar un **límite de gasto diario**, para toda la cuenta o para cada API por separado. Es la mejor protección contra un error que dispare el consumo.

1. Entra en tu panel: **https://app.dataforseo.com**.
2. Busca la sección de límites de gasto (*spending limits*) en la configuración de la cuenta.
3. Pon un límite diario razonable. Como referencia: una auditoría estándar cuesta pocos dólares, así que **10 USD al día** cubre una auditoría con margen y evita sorpresas.

> 💡 También puedes activar la **recarga automática**. Si lo haces, el límite de gasto diario se vuelve todavía más importante.

---

## 3. Conectar DataForSEO a Claude Code

Hay tres formas. **Te recomendamos la opción A**: no tienes que escribir tu contraseña en ningún comando, porque inicias sesión en el navegador.

### Opción A — Servidor oficial con inicio de sesión en el navegador (recomendada)

1. Abre **PowerShell**.
2. Copia y ejecuta:

   ```powershell
   claude mcp add --transport http dataforseo https://mcp.dataforseo.com/v3/mcp --scope user
   ```

   - `--transport http`: se conecta al servidor oficial de DataForSEO por internet.
   - `dataforseo`: el nombre de la conexión.
   - `--scope user`: queda disponible en todas tus carpetas.

3. **Cierra y vuelve a abrir Claude Code.**
4. Escribe `/mcp`, selecciona **dataforseo** y elige **Autenticar** (*Authenticate*).
5. Se abrirá el navegador: inicia sesión con tu cuenta de DataForSEO y autoriza el acceso.
6. Vuelve a Claude Code. En `/mcp`, **dataforseo** debe aparecer como conectado.

### Opción B — Servidor oficial con tus credenciales de API

Úsala si la opción A no te abre el navegador o tu red lo bloquea.

**Paso 1: consigue tus credenciales de API.**
En **https://app.dataforseo.com/api-access** verás tu **login de API** y tu **contraseña de API**.

> ⚠️ La contraseña de API **no es necesariamente la misma** con la que entras al panel. Usa siempre la que aparece en esa página.

**Paso 2: conviértelas en un token.** El servidor necesita el login y la contraseña juntos y codificados (formato *Base64*). En PowerShell, reemplaza `TU_LOGIN` y `TU_PASSWORD` y ejecuta:

```powershell
[Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("TU_LOGIN:TU_PASSWORD"))
```

Te devolverá una cadena larga de letras y números: ese es tu token. (En la misma página de API Access, DataForSEO también ofrece enviarte el token ya codificado por correo).

**Paso 3: añade la conexión**, reemplazando `TU_TOKEN`:

```powershell
claude mcp add --transport http dataforseo https://mcp.dataforseo.com/v3/mcp --header "Authorization: Basic TU_TOKEN" --scope user
```

Reinicia Claude Code y comprueba con `/mcp`.

### Opción C — Servidor local con Node.js

Para usuarios avanzados que prefieren ejecutar el servidor en su propio equipo. Necesita **Node.js 20 o superior** instalado (https://nodejs.org).

```powershell
claude mcp add dataforseo --scope user --env DATAFORSEO_USERNAME=TU_LOGIN --env DATAFORSEO_PASSWORD=TU_PASSWORD -- npx -y dataforseo-mcp-server
```

> 💡 Con cualquiera de las tres opciones el agente recibe las mismas herramientas. Elige una sola: si añades dos con el mismo nombre, Claude Code te avisará del conflicto.

---

## 4. Comprobar que funciona

1. En Claude Code, escribe `/mcp`: **dataforseo** debe aparecer conectado.
2. Pide una consulta barata (cuesta menos de un centavo):
   > Consulta en DataForSEO el volumen de búsqueda de "zapatillas running" en España, en español.
3. Si devuelve un número de búsquedas mensuales, está listo.
4. Opcional: pregunta *"¿Cuánto saldo me queda en DataForSEO?"*.

---

## 5. Qué usa el agente de DataForSEO en cada fase

No necesitas saberlo para usar el agente, pero ayuda a entender el informe y el coste.

| Fase de la auditoría | Qué consulta | Para qué |
|---|---|---|
| **Money pages** | DataForSEO Labs: *Keyword Suggestions*, *Keyword Ideas*, *Related Keywords* | Encontrar todas las búsquedas que generan ingresos |
| **Acceso y salud** | OnPage API: rastreo, *Non-indexable Pages*, *Redirect Chains* | Páginas bloqueadas, no indexables, errores 5xx, bucles de redirección |
| **Confianza** | Backlinks API | Quién enlaza a la competencia y no al cliente |
| **Línea base en Google** | Labs: *Ranked Keywords*, *Relevant Pages*; SERP API (resultados orgánicos, AI Overview, Modo IA de Google, autocompletado y "Otras preguntas de los usuarios") | Posición actual de cada money page, canibalización |
| **Visibilidad en IA: memoria** | AI Optimization: *LLM Responses* (ChatGPT, Claude, Gemini, Perplexity) | ¿La IA conoce la marca sin buscar en internet? |
| **Visibilidad en IA: búsqueda** | AI Optimization: *LLM Scraper* (ChatGPT, Gemini) | ¿La IA encuentra y recomienda la marca cuando busca? Qué fuentes cita y qué consultas extra lanza |
| **Visibilidad en IA: menciones** | AI Optimization: *LLM Mentions* | Qué dominios y marcas dominan la categoría, y el *mention gap* frente a la competencia |
| **Priorizar preguntas** | AI Optimization: *AI Keyword Data* | Cuánto se busca cada tema dentro de las herramientas de IA |
| **Cobertura de preguntas** | OnPage API: *Content Parsing* | Comparar lo que pregunta la IA con lo que dice cada money page |
| **Enfoque y enlazado** | OnPage API: *Links* | Qué posts enlazan a las money pages y cuáles no |

**Lo que DataForSEO no cubre** (y por eso el agente usa otras herramientas): Search Console, Analytics, Bing Webmaster Tools y Clarity (vía [Composio](01-composio.md)), la comparación con y sin JavaScript (vía Decodo) y los logs del servidor.

---

## 6. Plan gratuito y cuánto cuesta una auditoría

### Lo que tienes gratis

| Qué | Cuánto |
|---|---|
| **Crédito de prueba** | **1 USD** al crear la cuenta, sin recargar. Alcanza para probar la conexión y unas cuantas consultas sueltas, pero **no para una auditoría completa** |
| **Sandbox** | **Gratis**, pero devuelve **datos de ejemplo**, no datos reales. Solo sirve para comprobar que algo funciona técnicamente, no para auditar |

DataForSEO **no tiene un plan gratuito mensual**: después del crédito de prueba hay que recargar (mínimo **50 USD**, que no caducan).

**¿Cuántas auditorías salen con 50 USD?** Con una auditoría típica de entre 3 y 6 USD (la parte de IA con pocas corridas de Claude, más keywords, rastreo y enlaces de un sitio mediano), **unas 8 a 15 auditorías**. Con el método completo en Claude (12 preguntas × 20 repeticiones) súmale unos 12 USD por auditoría.


### Tarifas de referencia

| Servicio | Tarifa publicada (desde) |
|---|---|
| SERP API (una página de resultados de Google) | 0,0006 USD en cola estándar; el modo en vivo cuesta más |
| DataForSEO Labs | 0,012 USD por consulta + 0,00012 USD por fila |
| OnPage API (rastreo) | 0,00015 USD por página; con JavaScript activado, 0,0015 USD por página |
| Backlinks API | 0,024 USD por consulta + 0,000036 USD por fila |
| LLM Responses | Desde 0,0002 USD por consulta, **más lo que cobre el modelo de IA** |
| LLM Scraper | Desde 0,0012 USD por resultado (cola estándar); el modo en vivo cuesta más |
| LLM Mentions | 0,10 USD por consulta + 0,001 USD por fila |
| AI Keyword Data | 0,01 USD por consulta + 0,0001 USD por fila |

### Ejemplo: la parte de visibilidad en IA

Con **12 preguntas de comprador**, cada una repetida **20 veces** (las respuestas de la IA cambian mucho de una vez a otra, por eso se repiten):

| Pieza | Cálculo | Coste aproximado |
|---|---|---|
| LLM Scraper | 12 × 20 = 240 consultas en vivo | ~1 USD (unos 0,30 USD en cola estándar, con hasta 45 min de espera) |
| Test de memoria | 20 consultas × 4 modelos = 80 | ~0,25 USD, incluido el coste de los modelos |
| LLM Mentions | 6 consultas de 100 filas | ~1,20 USD |
| **Total sin Claude** | | **entre 2 y 2,50 USD** |
| Claude (LLM Responses con búsqueda web) | 12 × 20 = 240 consultas | **~12 USD** (unos 0,05 USD por respuesta, observado en 2026-12) |

Claude es, con diferencia, la pieza más cara: el agente te propondrá menos repeticiones para Claude si sus respuestas se repiten. El resto de la auditoría (keywords, rastreo, enlaces, SERPs) suele sumar unos pocos dólares más, según el tamaño del sitio. Costes reales de una auditoría completa en [`06-primera-auditoria.md`](06-primera-auditoria.md).

### Qué hace subir el coste

- **Más preguntas o más repeticiones** en la parte de IA: el coste crece en proporción. Con 60 repeticiones por pregunta, el LLM Scraper triplica su precio.
- **Pedir muchas filas en LLM Mentions o Backlinks.** Una sola consulta de 1.000 filas en LLM Mentions cuesta 1,10 USD. El agente limita las consultas a 100 filas y solo sube el límite si hace falta.
- **Rastrear sitios grandes con JavaScript activado:** cuesta 10 veces más por página. El agente pone un tope de páginas al rastreo.

> El agente te muestra una estimación antes de lanzar las partes caras de la auditoría y espera tu confirmación.

---

## 7. Seguridad

- **Nunca pegues tu login, tu contraseña de API ni tu token en el chat.** Si lo hiciste por error, cambia la contraseña de API en https://app.dataforseo.com/api-access.
- Con la opción A no escribes la contraseña en ningún sitio: es la más segura.
- Con las opciones B y C, tus credenciales quedan guardadas en la configuración de Claude Code en tu computador. No compartas ese archivo.
- El **límite de gasto diario** (sección 2) es tu red de seguridad. Ponlo siempre.

---

## 8. Problemas frecuentes

**`/mcp` no muestra `dataforseo`**
- Reinicia Claude Code por completo.
- Comprueba las conexiones con:
  ```powershell
  claude mcp list
  ```

**Aparece como "necesita autenticación" (opción A)**
- En `/mcp`, selecciona `dataforseo` → **Autenticar**, y completa el inicio de sesión en el navegador.

**Error 401 o "credenciales no válidas" (opciones B y C)**
- Usaste la contraseña del panel en vez de la contraseña de API, o el token tiene un error. Revisa https://app.dataforseo.com/api-access y vuelve a generar el token.
- Para rehacer la conexión:
  ```powershell
  claude mcp remove dataforseo
  ```
  y añádela de nuevo.

**Error de saldo insuficiente**
- Recarga saldo en el panel. El agente se detiene y te avisa: no sigue gastando.

**Error de límite diario alcanzado**
- Se activó tu límite de gasto. Súbelo en el panel si la auditoría lo necesita, o continúa al día siguiente.

**La opción C dice que no encuentra `npx`**
- Node.js no está instalado o no está en el PATH. Instálalo desde https://nodejs.org (versión 20 o superior), cierra y abre PowerShell, y repite el comando.

**Nada de lo anterior funciona**
- Centro de ayuda de DataForSEO: https://dataforseo.com/help-center
- Página oficial del MCP: https://dataforseo.com/model-context-protocol
