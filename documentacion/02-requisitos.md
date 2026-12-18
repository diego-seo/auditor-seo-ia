# Requisitos: lo que tienes que instalar antes de empezar

Esta guía prepara tu computador para usar el agente auditor. Son cuatro programas, todos gratuitos menos la suscripción a Claude:

| Programa | Para qué lo usa el agente | ¿Obligatorio? |
|---|---|---|
| **Claude Code** | Es el "motor" del agente: lee las instrucciones, llama a las herramientas y escribe los informes | Sí |
| **Python** | Ejecuta los scripts que calculan, cruzan datos y generan los informes (CSV, Excel, PDF) | Sí |
| **Node.js** | Lo necesitan algunas conexiones (Chrome DevTools y las opciones locales de DataForSEO y Decodo) | Sí |
| **Google Chrome** | El navegador que el agente usa para las pruebas técnicas | Sí |
| **Git for Windows** | Da al agente una consola más completa | Recomendado |

> **Vía rápida** (si ya sabes lo que haces)
> 1. Claude Code con un plan de pago (Pro, Max, Team o Enterprise). En PowerShell: `irm https://claude.ai/install.ps1 | iex`, o la app de escritorio de Claude (pestaña **Code**).
> 2. Python 3.11 o superior desde https://www.python.org/downloads/ con el lanzador `py`. Luego: `py -m pip install pandas openpyxl reportlab requests`
> 3. Node.js LTS desde https://nodejs.org
> 4. Google Chrome al día. Git for Windows opcional: https://git-scm.com/downloads/win
> 5. Comprueba: `claude --version`, `py --version`, `node -v`.

---

## Índice

1. [Antes de empezar: tu equipo](#1-antes-de-empezar-tu-equipo)
2. [Claude Code](#2-claude-code)
3. [Python y sus librerías](#3-python-y-sus-librerías)
4. [Node.js](#4-nodejs)
5. [Google Chrome](#5-google-chrome)
6. [Git for Windows (recomendado)](#6-git-for-windows-recomendado)
7. [Abrir el agente](#7-abrir-el-agente)
8. [Comprobación final](#8-comprobación-final)
9. [Plan gratuito y costes](#9-plan-gratuito-y-costes)
10. [Problemas frecuentes](#10-problemas-frecuentes)

---

## 1. Antes de empezar: tu equipo

| Requisito | Mínimo |
|---|---|
| **Sistema** | Windows 10 (versión 1809 o posterior) o Windows 11 |
| **Memoria RAM** | 4 GB o más |
| **Internet** | Conexión estable (todas las herramientas trabajan en línea) |
| **Permisos** | No hace falta ser administrador para instalar Claude Code |

**Cómo abrir PowerShell** (lo usarás varias veces): pulsa la tecla **Windows**, escribe `PowerShell` y pulsa Enter. Se abre una ventana azul o negra donde se escriben los comandos. Para pegar un comando, haz clic derecho dentro de la ventana.

> 💡 Después de instalar cada programa, **cierra PowerShell y ábrelo de nuevo**. Si no, no "ve" lo que acabas de instalar.

---

## 2. Claude Code

### Qué cuenta necesitas

Claude Code necesita una cuenta de Claude con **plan de pago**: Pro, Max, Team o Enterprise (o una cuenta de la consola de API de Anthropic). **El plan gratuito de claude.ai no incluye Claude Code.** Ver precios en https://claude.com/pricing.

### Opción A — App de escritorio (la más fácil)

1. Descarga la app de Claude para Windows: https://claude.ai/claude-code/desktop-download?platform=win
2. Instálala, ábrela e inicia sesión con tu cuenta.
3. Ve a la pestaña **Code**.

Con la app no necesitas instalar nada más para usar Claude Code. Aun así, instala la opción B si vas a seguir las guías de conexión, porque los comandos `claude mcp add` se escriben en PowerShell.

### Opción B — Desde PowerShell

1. Abre **PowerShell** y ejecuta:

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

2. Cierra PowerShell y ábrelo de nuevo.
3. Comprueba la instalación:

   ```powershell
   claude --version
   ```

   Debe salir un número de versión, por ejemplo `2.1.211 (Claude Code)`.

4. Escribe `claude` y pulsa Enter. Se abrirá el navegador para **iniciar sesión** con tu cuenta. Si no se abre solo, pulsa la tecla `c` para copiar el enlace y pégalo en el navegador.

Claude Code se actualiza solo.

> 💡 Las conexiones (MCP) que añades con `claude mcp add ... --scope user` sirven tanto para la terminal como para la app de escritorio.

---

## 3. Python y sus librerías

### Instalar Python

1. Entra en https://www.python.org/downloads/ y pulsa el botón amarillo **Download Python 3.x** (sirve cualquier versión 3.11 o superior).
2. Abre el instalador. En la primera pantalla:
   - Marca **Add python.exe to PATH**.
   - Deja marcado **Use admin privileges when installing py.exe** si aparece (instala el lanzador `py`).
3. Pulsa **Install Now** y espera a que termine.
4. Cierra PowerShell, ábrelo de nuevo y comprueba:

   ```powershell
   py --version
   ```

   Debe salir algo como `Python 3.13.12`.

> ⚠️ **Usa `py`, no `python`.** En Windows, escribir `python` a veces abre la Microsoft Store en lugar de Python, aunque Python esté instalado. El agente usa siempre `py`.

### Instalar las librerías que usa el agente

En PowerShell:

```powershell
py -m pip install pandas openpyxl reportlab requests
```

| Librería | Para qué |
|---|---|
| `pandas` | Leer y cruzar tablas de datos (Search Console, palabras clave, enlaces) |
| `openpyxl` | Leer y escribir archivos Excel |
| `reportlab` | Generar informes en PDF |
| `requests` | Hacer consultas a servicios web |

Comprueba que quedaron instaladas:

```powershell
py -c "import pandas, openpyxl, reportlab, requests; print('Todo OK')"
```

---

## 4. Node.js

1. Entra en https://nodejs.org y descarga la versión **LTS** (la recomendada).
2. Instálala con las opciones por defecto. Incluye **npm** y **npx**, que usan las conexiones.
3. Cierra PowerShell, ábrelo de nuevo y comprueba:

   ```powershell
   node -v
   npm -v
   ```

---

## 5. Google Chrome

1. Si no lo tienes, descárgalo de https://www.google.com/chrome/
2. Si ya lo tienes, actualízalo: menú ⋮ → **Ayuda** → **Información de Google Chrome**. Se actualiza solo al abrir esa página.

Detalles de cómo lo usa el agente: [05-chrome-devtools.md](05-chrome-devtools.md).

---

## 6. Git for Windows (recomendado)

No es obligatorio, pero da a Claude Code una consola más completa (Git Bash). Sin Git, Claude Code usa PowerShell y funciona igual para este agente.

1. Descárgalo de https://git-scm.com/downloads/win
2. Instálalo con las opciones por defecto.

---

## 7. Abrir el agente

El agente es una **carpeta**. Para usarlo, abre Claude Code **dentro de esa carpeta**, así leerá sus instrucciones, skills y memoria.

**En la app de escritorio:** pestaña **Code** → selector de carpeta → **Open folder…** → elige la carpeta del agente.

**En PowerShell:**

```powershell
cd "D:\ruta\a\la\carpeta\del\agente"
claude
```

(Cambia la ruta por la de tu carpeta. Las comillas son necesarias si la ruta tiene espacios.)

---

## 8. Comprobación final

Ejecuta esto en PowerShell. Cada línea debe responder sin errores:

```powershell
claude --version
py --version
py -c "import pandas, openpyxl, reportlab, requests; print('Todo OK')"
node -v
```

Para un diagnóstico completo de Claude Code:

```powershell
claude doctor
```

Si todo responde, sigue con las conexiones: [01-composio.md](01-composio.md), [03-dataforseo.md](03-dataforseo.md), [04-decodo.md](04-decodo.md) y [05-chrome-devtools.md](05-chrome-devtools.md).

---

## 9. Plan gratuito y costes

| Programa | Gratis | Coste |
|---|---|---|
| **Claude Code** | **No tiene plan gratuito**: el plan gratis de claude.ai no lo incluye | Requiere Pro, Max, Team o Enterprise (o consola de API). Precios vigentes: https://claude.com/pricing |
| **Python y librerías** | Gratis y de código abierto | 0 |
| **Node.js** | Gratis y de código abierto | 0 |
| **Google Chrome** | Gratis | 0 |
| **Git for Windows** | Gratis y de código abierto | 0 |

> 💡 El uso de Claude consume la cuota de tu plan. Una auditoría completa es una tarea larga; con un plan Pro puede que tengas que repartirla en varias sesiones. Los planes Max dan más margen.

Datos consultados en diciembre de 2026 en la documentación oficial de Claude Code: https://code.claude.com/docs/en/setup

---

## 10. Problemas frecuentes

**`claude` no se reconoce como comando**
- Cierra y abre PowerShell. Si sigue, la carpeta de Claude Code no está en el PATH. Guía oficial con los comandos para arreglarlo: https://code.claude.com/docs/en/troubleshoot-install

**Al escribir `python` se abre la Microsoft Store**
- Es normal en Windows. Usa `py` en su lugar. Si `py` tampoco funciona, reinstala Python marcando las opciones del [paso 3](#instalar-python).

**`pip install` da error de permisos**
- Añade `--user`:
  ```powershell
  py -m pip install --user pandas openpyxl reportlab requests
  ```

**`node` o `npx` no se reconocen**
- Node.js no está instalado o PowerShell se abrió antes. Instálalo y abre PowerShell de nuevo.

**No puedo iniciar sesión en Claude Code / dice que no tengo acceso**
- Comprueba que tu cuenta tiene un plan de pago. El plan gratuito no incluye Claude Code.
- Si te pide pegar un código y dice que no está completo, pega el código entero, incluido el símbolo `#`.

**Claude Code dice que necesita Git for Windows o PowerShell**
- Instala Git for Windows ([paso 6](#6-git-for-windows-recomendado)) y abre de nuevo Claude Code.
