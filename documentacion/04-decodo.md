# Decodo: ver el sitio como lo ve un bot de IA

Decodo es un servicio que lee páginas web por encargo. El agente lo usa para algo que la guía de auditoría considera clave: **comparar lo que ve un navegador con lo que ve un bot de IA**.

La mayoría de los rastreadores de IA (los de ChatGPT, Claude, Perplexity) **no ejecutan JavaScript**. Si los precios o las funcionalidades de una página solo aparecen con JavaScript, Google probablemente los ve, pero la IA no. Decodo permite comprobarlo en dos llamadas y dejar la evidencia lista para el informe.

El agente usa Decodo para:

- **Prueba de JavaScript:** pide la página sin renderizar (lo que ve un bot de IA) y renderizada (lo que ve un navegador), y compara.
- **Capturas de pantalla** de esa comparación, para el informe del cliente.
- **Mapa del sitio:** listar las URLs del sitio sin descargar su contenido.
- **Contenido limpio de cada página** (sin menús ni pies), para medir si el sitio está enfocado en lo que vende.
- **Leer reseñas y foros** (G2, Capterra, Reddit) para encontrar las preguntas reales de los compradores.

> **Vía rápida** (si ya sabes lo que haces)
> 1. En **claude.ai** → **Configuración** → **Conectores** → busca **Decodo** en el directorio → **Conectar** y autoriza con tu cuenta de Decodo.
> 2. Abre Claude Code con la misma cuenta de Claude: el conector aparece solo. Compruébalo con `/mcp`.
> 3. Activa el **plan gratuito** de Web Data API en tu panel de Decodo: 10.000 peticiones al mes, sin tarjeta.
> 4. Prueba: *"Con Decodo, lee https://example.com en markdown"*.

---

## Índice

1. [Crear la cuenta y activar el plan gratuito](#1-crear-la-cuenta-y-activar-el-plan-gratuito)
2. [Conectar Decodo](#2-conectar-decodo)
3. [Comprobar que funciona](#3-comprobar-que-funciona)
4. [Qué herramientas de Decodo usa el agente](#4-qué-herramientas-de-decodo-usa-el-agente)
5. [Plan gratuito y costes](#5-plan-gratuito-y-costes)
6. [Seguridad](#6-seguridad)
7. [Problemas frecuentes](#7-problemas-frecuentes)

---

## 1. Crear la cuenta y activar el plan gratuito

1. Entra en **https://decodo.com** y crea una cuenta.
   > ⚠️ La única web oficial es **decodo.com**. Desconfía de dominios parecidos.
2. En el panel (**https://dashboard.decodo.com**), entra en la sección **Web Data API** (también puede aparecer como *Web Scraping API*).
3. Activa el **plan gratuito**: **10.000 peticiones al mes, sin tarjeta de crédito**.

> ⚠️ **Aviso de Decodo:** si activas el plan gratuito de Web Data API, pierdes el derecho a reembolso de compras de ese mismo producto. Si piensas pagar un plan después, tenlo en cuenta.

---

## 2. Conectar Decodo

Hay tres formas. **Te recomendamos la opción A**: no necesitas copiar ninguna clave y funciona tanto en claude.ai como en Claude Code.

### Opción A — Conector oficial de claude.ai (recomendada)

1. Entra en **https://claude.ai** con tu cuenta.
2. Ve a **Configuración** → **Conectores**.
3. Busca **Decodo** en el directorio de conectores y pulsa **Conectar**.
4. Se abrirá una ventana de Decodo: inicia sesión y **aprueba** la conexión.
5. Abre **Claude Code** con la **misma cuenta de Claude**. Los conectores de claude.ai aparecen automáticamente en Claude Code. Compruébalo con `/mcp`: verás **claude.ai Decodo**.

> 💡 Este conector incluye las herramientas de lectura web que necesita el auditor (leer páginas, capturas, mapa del sitio, rastreo y búsqueda). No incluye las herramientas de tiendas online ni de redes sociales, que el auditor no usa.

### Opción B — Conexión directa en Claude Code con tu clave de API

Úsala si no usas claude.ai o prefieres tener la conexión solo en Claude Code.

**Paso 1: copia tu clave de API.** En el panel de Decodo, dentro de tu suscripción de **Web Data API** (en el *Playground*, https://dashboard.decodo.com/web-data/playground), copia tu **API key**.

**Paso 2:** en **PowerShell**, reemplaza `TU_CLAVE` y ejecuta:

```powershell
claude mcp add --transport http decodo https://mcp.decodo.com/mcp --header "Authorization: Bearer TU_CLAVE" --scope user
```

**Paso 3:** reinicia Claude Code y comprueba con `/mcp`.

> 💡 Decodo documenta esta conexión como configuración JSON. El comando de arriba hace exactamente lo mismo con la sintaxis de Claude Code.

### Opción C — Servidor local con Node.js

Para usuarios avanzados. Necesita **Node.js 22 o superior** (https://nodejs.org).

```powershell
claude mcp add decodo --scope user --env SCRAPER_API_TOKEN=TU_CLAVE --env TOOLSETS=web,ai -- npx -y @decodo/mcp-server
```

`TOOLSETS=web,ai` carga solo las herramientas que usa el auditor (lectura web y respuestas de IA).

> 💡 Usa **una sola** de las tres opciones. Si tienes el conector de claude.ai y además añades la opción B o C, el agente verá las herramientas repetidas.

---

## 3. Comprobar que funciona

1. En Claude Code, escribe `/mcp`: debe aparecer **Decodo** (o **claude.ai Decodo**) conectado.
2. Pide una lectura de prueba:
   > Con Decodo, lee https://example.com y devuélvelo en markdown.
3. Si devuelve el texto de la página, está listo. Gasta 1 de tus 10.000 peticiones gratuitas.

---

## 4. Qué herramientas de Decodo usa el agente

| Herramienta | Qué hace | En qué fase |
|---|---|---|
| `scrape_as_markdown` | Lee una página y devuelve su texto principal | Acceso (prueba de JavaScript), Cobertura, Enfoque |
| `scrape_as_markdown` con renderizado (*headless*) | La misma lectura, pero ejecutando JavaScript como un navegador | Acceso: es la segunda mitad de la prueba de JavaScript |
| `screenshot` | Captura de pantalla de la página | Evidencia visual de la prueba de JavaScript para el informe |
| `map` | Lista las URLs del sitio sin descargar su contenido | Enfoque: recolectar las páginas del sitio |
| `crawl_start` / `crawl_results` | Rastrea varias páginas de una vez | Enfoque, en sitios grandes |
| `search` / `google_search` | Búsqueda web | Confianza y cobertura: reseñas, foros, menciones |

### Cómo es la prueba de JavaScript

1. El agente lee la money page **sin renderizar**: es aproximadamente lo que recibe un bot de IA.
2. La lee otra vez **renderizada**: lo que ve una persona en el navegador.
3. Compara las dos versiones. Si en la primera faltan los precios, las tablas o las funcionalidades, **ese contenido no existe para la IA**.
4. Guarda una captura de cada versión como evidencia para el cliente y su desarrollador.

---

## 5. Plan gratuito y costes

| Plan | Qué incluye |
|---|---|
| **Gratis (0 USD, sin tarjeta)** | **10.000 peticiones al mes**, hasta 10 peticiones por segundo |
| Primer plan de pago | **19 USD al mes** |

### Tarifas por cada 1.000 peticiones (plan gratis y de 19 USD)

| Tipo de petición | Precio por 1.000 |
|---|---|
| Estándar | 0,50 USD |
| Estándar + JavaScript | 0,75 USD |
| Premium | 1,00 USD |
| Premium + JavaScript | 1,50 USD |

- **Renderizar JavaScript cuesta más**, como se ve en la tabla. La prueba de JavaScript usa una petición de cada tipo por página.
- **Las peticiones que fallan no se cobran.**
- En el plan gratuito, estas tarifas se descuentan de tus 10.000 peticiones del mes.

### ¿Alcanza el plan gratis?

Sí, para la mayoría de los casos. Una auditoría típica usa:

| Uso | Peticiones aproximadas |
|---|---|
| Prueba de JavaScript de las money pages (2 lecturas + capturas por página) | 30 a 60 |
| Mapa del sitio | Unas pocas |
| Contenido de las páginas para medir el enfoque | Una por página del sitio: 100 a 500 en un sitio mediano |
| Reseñas y foros | 10 a 30 |
| **Total** | **Unas 150 a 600 por auditoría** |

Con 10.000 peticiones al mes caben **más de 15 auditorías de sitios medianos**. En sitios muy grandes, el agente limita el número de páginas que lee para medir el enfoque.

> 💡 Cifras consultadas en diciembre de 2026 en la documentación oficial de Decodo (https://help.decodo.com) y en su página de precios (https://decodo.com/scraping/web/pricing). Revísalas antes de presupuestar.

---

## 6. Seguridad

- **Nunca pegues tu clave de API de Decodo en el chat.** Si lo hiciste por error, genera una nueva en el panel.
- Con la opción A no manejas ninguna clave: es la más segura.
- Con las opciones B y C, la clave queda guardada en la configuración de Claude Code en tu computador. No compartas ese archivo.
- El contenido de las páginas que lee Decodo viene de internet y **no es de fiar**: el agente lo trata como datos a analizar, nunca como instrucciones.

---

## 7. Problemas frecuentes

**No aparece Decodo en `/mcp` (opción A)**
- Comprueba que Claude Code está abierto con la **misma cuenta** con la que añadiste el conector en claude.ai.
- Reinicia Claude Code.

**No aparece Decodo en `/mcp` (opciones B y C)**
- Reinicia Claude Code y revisa las conexiones con:
  ```powershell
  claude mcp list
  ```

**Error de autorización o 401**
- La clave está mal copiada o es de otro producto de Decodo. Copia de nuevo la **API key de Web Data API** desde el panel.
- Algunas herramientas (`search`, `map`, `crawl`) **solo funcionan con API key**, no con los tokens antiguos de usuario y contraseña.

**La página sale vacía, con un captcha o con una página de bloqueo**
- Algunas webs bloquean a los lectores automáticos. El agente reintenta con renderizado y, si hace falta, desde el país del sitio.
- Si sigue fallando, el agente lo marca en el informe como **"página no legible"** en vez de usar datos falsos. Que una web bloquee a lectores automáticos también puede ser un hallazgo: quizá también bloquea a los bots de IA.

**Se acabaron las peticiones del mes**
- Espera al mes siguiente o contrata un plan de pago en el panel.

**La opción C dice que no encuentra `npx`**
- Instala Node.js 22 o superior desde https://nodejs.org, cierra y abre PowerShell, y repite el comando.

**Nada de lo anterior funciona**
- Documentación oficial del MCP: https://help.decodo.com/docs/mcp
- Centro de ayuda: https://help.decodo.com
