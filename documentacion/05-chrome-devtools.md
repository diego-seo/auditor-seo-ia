# Chrome DevTools: las pruebas técnicas en un navegador real

Google lo llama **Chrome DevTools for agents** (Chrome DevTools para agentes). Es la herramienta oficial de Google que permite al agente **abrir y manejar un Google Chrome real** en tu computador, igual que lo harías tú con las herramientas de desarrollador (F12), pero de forma automática.

El agente lo usa para las comprobaciones técnicas de la auditoría:

- **Lighthouse:** puntuaciones y fallos de **SEO, accesibilidad y buenas prácticas** de cada money page.
- **Rendimiento y Core Web Vitals:** cuánto tarda en cargar la página y qué la frena (LCP, CLS, INP), en escritorio y en móvil.
- **Lo que hay en la página ya cargada:** etiquetas `robots`, `canonical`, datos estructurados (por ejemplo el schema *Organization* con sus perfiles `sameAs`), títulos y encabezados tal como quedan después de ejecutar JavaScript.
- **Peticiones y errores:** qué recursos carga la página, cuáles fallan y qué errores muestra la consola.
- **Capturas de pantalla** para el informe.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Ten instalados **Google Chrome** (versión estable al día) y **Node.js LTS** (incluye npm).
> 2. Dentro de Claude Code:
>    ```
>    /plugin marketplace add ChromeDevTools/chrome-devtools-mcp
>    /plugin install chrome-devtools-mcp@chrome-devtools-plugins
>    ```
> 3. Reinicia Claude Code y comprueba con `/mcp` que aparece Chrome DevTools.
> 4. Prueba: *"Revisa el rendimiento de https://developer.chrome.com"*.

---

## Índice

1. [Requisitos](#1-requisitos)
2. [Conectar Chrome DevTools a Claude Code](#2-conectar-chrome-devtools-a-claude-code)
3. [Comprobar que funciona](#3-comprobar-que-funciona)
4. [Qué comprueba el agente con Chrome DevTools](#4-qué-comprueba-el-agente-con-chrome-devtools)
5. [Opciones útiles](#5-opciones-útiles)
6. [Plan gratuito y costes](#6-plan-gratuito-y-costes)
7. [Seguridad y privacidad](#7-seguridad-y-privacidad)
8. [Problemas frecuentes](#8-problemas-frecuentes)

---

## 1. Requisitos

| Requisito | Versión | Cómo comprobarlo |
|---|---|---|
| **Google Chrome** | La versión estable actual | En Chrome: menú ⋮ → **Ayuda** → **Información de Google Chrome**. Se actualiza solo al abrir esa página |
| **Node.js y npm** | La versión LTS más reciente (la recomendada en https://nodejs.org). npm se instala junto con Node.js | En PowerShell: `node -v` y `npm -v` |

Si alguno da error, instala Node.js desde **https://nodejs.org** (botón LTS), con las opciones por defecto. Después **cierra y vuelve a abrir PowerShell**.

> 💡 Solo están soportados oficialmente Google Chrome y Chrome for Testing. Otros navegadores basados en Chromium (Edge, Brave) pueden funcionar, pero sin garantía.

---

## 2. Conectar Chrome DevTools a Claude Code

Esta es la vía que documenta Google en su guía oficial: https://developer.chrome.com/docs/devtools/agents/get-started?hl=es-419

### Opción A — Plugin oficial de Google (recomendada)

El plugin instala dos cosas a la vez:
- **El servidor MCP**, que permite al agente manejar Chrome.
- **Las *skills* oficiales**: instrucciones expertas de Google para depurar rendimiento y accesibilidad, y una *skill* de **solución de problemas** que ayuda a arreglar la instalación si algo falla.

1. Abre **Claude Code**.
2. Escribe estos dos comandos, uno detrás del otro (pulsa Enter después de cada uno):

   ```
   /plugin marketplace add ChromeDevTools/chrome-devtools-mcp
   /plugin install chrome-devtools-mcp@chrome-devtools-plugins
   ```

   - El primero añade el catálogo de plugins de Chrome DevTools.
   - El segundo instala el plugin desde ese catálogo.

3. **Cierra y vuelve a abrir Claude Code.**

> 💡 El servidor no abre Chrome al arrancar: lo abre solo cuando el agente necesita una prueba. Es normal ver aparecer una ventana de Chrome durante la auditoría. Esa ventana usa **su propio perfil de Chrome**, separado del tuyo: no ve tus pestañas, contraseñas ni sesiones, salvo que inicies sesión dentro de ella (no lo hagas).

### Opción B — Solo la conexión, con perfil temporal

Para quien prefiere instalar solo el servidor, sin las *skills*, o si el plugin no se puede instalar (por ejemplo, porque un firewall bloquea GitHub). Además usa un perfil que **se borra cada vez** que se cierra Chrome.

En **PowerShell**:

```powershell
claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --isolated
```

- `chrome-devtools`: el nombre de la conexión.
- `--scope user`: queda disponible en todas tus carpetas.
- `--`: separa las opciones de Claude Code del programa que se va a ejecutar.
- `npx -y chrome-devtools-mcp@latest`: descarga y ejecuta siempre la última versión oficial.
- `--isolated`: perfil de Chrome temporal y vacío, que se borra al cerrarlo.

Reinicia Claude Code y comprueba con `/mcp`.

> ⚠️ **Usa una sola opción.** Si ya tenías la opción B y quieres pasar al plugin, bórrala antes con `claude mcp remove chrome-devtools`, y al revés: desinstala el plugin con `/plugin` antes de añadir la opción B.

---

## 3. Comprobar que funciona

1. En Claude Code, escribe `/mcp`: **Chrome DevTools** debe aparecer conectado. Si usaste el plugin, también puedes escribir `/skills` y ver las *skills* de Chrome DevTools.
2. Pide la prueba que propone Google en su guía:
   > Revisa el rendimiento de https://developer.chrome.com
3. Verás abrirse una ventana de Chrome, el agente grabará una traza de rendimiento y te dará los resultados. Si funciona, está listo.
4. Opcional, para probar también Lighthouse:
   > Con Chrome DevTools, pasa Lighthouse a https://developer.chrome.com en móvil.

---

## 4. Qué comprueba el agente con Chrome DevTools

| Prueba | Herramienta | Qué obtiene | Fase de la auditoría |
|---|---|---|---|
| **Lighthouse** | `lighthouse_audit` | Puntuación y fallos de SEO, accesibilidad y buenas prácticas, en escritorio y móvil. **No incluye rendimiento** | Salud |
| **Rendimiento** | `performance_start_trace` / `performance_stop_trace` / `performance_analyze_insight` | Core Web Vitals (LCP, CLS, INP) medidos en tu equipo y, cuando existen, datos de usuarios reales de Chrome (CrUX). Qué recurso frena la carga | Salud |
| **Móvil y red lenta** | `emulate` | Simular un teléfono, una conexión 4G lenta o un procesador más lento | Salud |
| **Página renderizada** | `navigate_page` + `evaluate_script` | `robots`, `canonical`, `hreflang`, schema JSON-LD (incluido *Organization* y `sameAs`), título y encabezados tal como quedan tras ejecutar JavaScript | Acceso, Confianza |
| **Peticiones** | `list_network_requests` | Códigos de respuesta, recursos que fallan, contenido que llega por JavaScript después de cargar | Acceso, Salud |
| **Consola** | `list_console_messages` | Errores de JavaScript que pueden impedir que el contenido aparezca | Salud |
| **Capturas** | `take_screenshot` | Evidencia visual para el informe | Todas |

### Lo que Chrome DevTools no hace (y quién lo hace)

- **Ver la página sin JavaScript, como un bot de IA:** de eso se encarga [Decodo](04-decodo.md). Chrome DevTools siempre ejecuta el JavaScript de la página.
- **Rastrear el sitio completo:** de eso se encarga la OnPage API de [DataForSEO](03-dataforseo.md). Chrome DevTools revisa páginas concretas, normalmente las money pages.

> 💡 **Recordatorio de la metodología:** el agente no llena el informe con cada aviso de Lighthouse. Solo lo que impide que una página importante sea encontrada, leída o entendida pasa al plan. El resto queda en un anexo.

---

## 5. Opciones útiles

Estas opciones se usan con la **opción B** de instalación: se añaden al final del comando, después de `chrome-devtools-mcp@latest`. Para cambiarlas, borra la conexión (`claude mcp remove chrome-devtools`) y añádela de nuevo con las opciones nuevas.

> 💡 Si instalaste el **plugin** (opción A) y necesitas alguna de estas opciones, por ejemplo desactivar las estadísticas de uso, cambia a la opción B.

| Opción | Qué hace | ¿Recomendada? |
|---|---|---|
| `--isolated` | Perfil temporal y vacío que se borra al cerrar | **Sí**, ya va en el comando de la opción B |
| `--headless` | Chrome funciona sin abrir ventana | Opcional: si te molesta ver la ventana durante la auditoría |
| `--no-usage-statistics` | Desactiva el envío de estadísticas de uso de la herramienta a Google | Opcional, ver [sección 7](#7-seguridad-y-privacidad) |
| `--no-performance-crux` | No consulta datos de usuarios reales (CrUX) en las pruebas de rendimiento | **No** para auditar: esos datos son valiosos para el informe |
| `--viewport=1366x768` | Tamaño de la ventana | Opcional |
| `--autoConnect` | Conecta el agente a **tu** Chrome ya abierto, con tus pestañas y sesiones | **No.** El agente heredaría tus cuentas iniciadas y tus cookies. Para auditar no hace falta |

Ejemplo con varias opciones:

```powershell
claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --isolated --headless --no-usage-statistics
```

Para ver todas las opciones disponibles:

```powershell
npx chrome-devtools-mcp@latest --help
```

---

## 6. Plan gratuito y costes

| Qué | Cuánto |
|---|---|
| **Chrome DevTools MCP** | **Gratis y de código abierto** (licencia BSD-3-Clause), publicado por el equipo de Chrome de Google |
| **Google Chrome y Node.js** | Gratis |
| **Límites de uso** | **Ninguno**: todo se ejecuta en tu computador, no hay cuotas ni peticiones contadas |

No hay plan de pago: puedes pasar todas las pruebas que quieras en todas las auditorías.

> 💡 Datos consultados en diciembre de 2026 en la guía oficial (https://developer.chrome.com/docs/devtools/agents/get-started?hl=es-419) y en el repositorio oficial (https://github.com/ChromeDevTools/chrome-devtools-mcp).

---

## 7. Seguridad y privacidad

- **El agente puede ver y manejar todo lo que hay en el Chrome que controla.** Si ese Chrome tuviera una sesión iniciada (tu correo, tu banco, el panel de un cliente), el agente podría verla y actuar con ella. Por eso las dos opciones de instalación usan un perfil de Chrome **separado del tuyo** (con `--isolated`, además, se borra al cerrarlo).
- **No conectes el agente a tu Chrome personal** (opción `--autoConnect` o similares): heredaría tus cuentas y cookies.
- **No inicies sesión en ninguna cuenta** dentro de la ventana de Chrome que abre el agente.
- **Estadísticas de uso:** por defecto, la herramienta envía a Google estadísticas de uso (si las herramientas funcionan, cuánto tardan, datos del entorno). No envía el contenido de las páginas. Para desactivarlo, añade `--no-usage-statistics` ([sección 5](#5-opciones-útiles)).
- **CrUX:** en las pruebas de rendimiento, la herramienta envía la URL analizada a la API pública de Chrome UX Report para traer datos de usuarios reales. Son URLs públicas del sitio auditado; si prefieres no hacerlo, usa `--no-performance-crux`.
- La herramienta **no modifica la web del cliente**: solo la visita y la mide, como cualquier visitante.

---

## 8. Problemas frecuentes

**Pídele ayuda a la skill de solución de problemas** (si instalaste el plugin)
- Escribe en Claude Code:
  > Usa la skill de solución de problemas de Chrome DevTools para arreglar mi instalación.
- Si sabes el error, añádelo: qué herramienta falló, el mensaje de error y que usas Windows.

**`/mcp` no muestra Chrome DevTools**
- Reinicia Claude Code por completo.
- Revisa las conexiones:
  ```powershell
  claude mcp list
  ```

**Error `MCP error -32000: Connection closed` (sobre todo en Windows 10)**
- Windows no encuentra `npx` al arrancar. Borra la conexión y añádela pasando por `cmd`:
  ```powershell
  claude mcp remove chrome-devtools
  claude mcp add chrome-devtools --scope user -- cmd /c npx -y chrome-devtools-mcp@latest --isolated
  ```

**`node` o `npx` "no se reconoce como comando"**
- Node.js no está instalado o PowerShell se abrió antes de instalarlo. Instálalo desde https://nodejs.org (LTS), cierra y abre PowerShell, y repite.

**Error `Target closed` o Chrome no se abre**
- Cierra todas las ventanas de Chrome, actualiza Chrome (menú ⋮ → Ayuda → Información de Google Chrome) y vuelve a intentarlo.

**Error `ERR_MODULE_NOT_FOUND`**
- La caché de `npx` está dañada o la versión de Node es antigua. Actualiza Node.js a la versión LTS y limpia la caché:
  ```powershell
  npm cache clean --force
  ```

**El plugin (opción A) falla al instalarse con `Failed to clone repository`**
- Suele ser un firewall o proxy que bloquea GitHub. Usa la opción B, que no lo necesita.

**Lighthouse no da puntuación de rendimiento**
- Es lo esperado: en esta herramienta Lighthouse excluye el rendimiento. El agente lo mide aparte con la prueba de rendimiento (`performance_start_trace`).

**Nada de lo anterior funciona**
- Guía oficial para empezar (en español): https://developer.chrome.com/docs/devtools/agents/get-started?hl=es-419
- Guía oficial de problemas: https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/troubleshooting.md
- Repositorio oficial: https://github.com/ChromeDevTools/chrome-devtools-mcp
