# Problemas frecuentes y cómo pedir ayuda

Esta guía tiene dos partes:

1. **Los problemas básicos**, los que casi todo el mundo encuentra la primera vez, con su solución.
2. **Cómo pedirle ayuda al propio agente** para cualquier otro problema. El agente funciona sobre Claude Code y sabe diagnosticar su instalación, sus conexiones y sus scripts: muchas veces lo más rápido es preguntarle.

> **Vía rápida**
> - Algo no funciona → escríbele al agente: *"Revisa mi instalación: comprueba las conexiones, Python y las librerías, y dime qué falla"*.
> - Una conexión no aparece → reinicia Claude Code y escribe `/mcp`.
> - Un comando "no se reconoce" → cierra PowerShell, ábrelo de nuevo y repite.

---

## Índice

1. [Los cinco primeros pasos ante cualquier fallo](#1-los-cinco-primeros-pasos-ante-cualquier-fallo)
2. [Problemas básicos](#2-problemas-básicos)
3. [Cómo pedirle ayuda al agente](#3-cómo-pedirle-ayuda-al-agente)
4. [Lo que el agente no hará por ti](#4-lo-que-el-agente-no-hará-por-ti)
5. [Si nada funciona](#5-si-nada-funciona)

---

## 1. Los cinco primeros pasos ante cualquier fallo

Resuelven la mayoría de los problemas. Hazlos en este orden:

1. **Cierra y vuelve a abrir** PowerShell y Claude Code. Muchos programas recién instalados no se "ven" hasta reiniciar.
2. **Comprueba que abriste el agente en su carpeta** ([02-requisitos.md, paso 7](02-requisitos.md#7-abrir-el-agente)). Si abres Claude Code en otra carpeta, no lee las instrucciones del agente.
3. **Mira las conexiones:** dentro de Claude Code, escribe `/mcp`. Cada conexión debe aparecer conectada.
4. **Haz el diagnóstico** en PowerShell:
   ```powershell
   claude doctor
   ```
5. **Pregúntale al agente** ([sección 3](#3-cómo-pedirle-ayuda-al-agente)).

---

## 2. Problemas básicos

### Instalación

| Síntoma | Causa | Solución |
|---|---|---|
| `claude`, `py`, `node` o `npx` "no se reconoce como comando" | El programa no está instalado o PowerShell se abrió antes de instalarlo | Instálalo ([02-requisitos.md](02-requisitos.md)), cierra PowerShell y ábrelo de nuevo |
| Al escribir `python` se abre la Microsoft Store | Atajo de Windows que suplanta a Python | Usa siempre `py` |
| `ModuleNotFoundError: No module named 'pandas'` (u otra librería) | Faltan las librerías de Python | `py -m pip install pandas openpyxl reportlab requests` |
| Claude Code dice que no tienes acceso | Cuenta con plan gratuito | Claude Code requiere un plan de pago (Pro, Max, Team o Enterprise) |

### Conexiones

| Síntoma | Causa | Solución |
|---|---|---|
| Una conexión no aparece en `/mcp` | Claude Code no se reinició tras añadirla, o se añadió con otro nombre o en otra carpeta | Reinicia. Revisa con `claude mcp list`. Añádela con `--scope user` para que sirva en todas las carpetas |
| Aparece pero "needs authentication" o "failed" | Falta iniciar sesión, o la clave caducó o es incorrecta | En `/mcp`, elige la conexión y pulsa **Authenticate**. Si usa clave, crea una nueva en el panel del servicio y vuelve a añadir la conexión |
| Aparece dos veces la misma herramienta | Se instaló por dos vías (por ejemplo, plugin y comando) | Deja solo una. Borra la otra con `claude mcp remove NOMBRE` |
| Composio: "la app no está conectada" | Falta autorizar esa app (Search Console, Analytics…) | Pídele al agente: *"Conecta Search Console en Composio"* y abre el enlace que te da |

### Datos y cuentas

| Síntoma | Causa | Solución |
|---|---|---|
| Search Console o Analytics conectados dos veces (Composio y un MCP directo) | Cada conexión puede usar una cuenta de Google distinta | Normal: el agente te pregunta cuál usar. Elige la cuenta que tiene acceso al cliente ([`01-composio.md`](01-composio.md), sección 1) |
| SerpApi: error 429 o «no concluyente» en el Modo IA | Cupo gratuito agotado, o Google perdió nombres en la respuesta | Ver [`08-serpapi.md`](08-serpapi.md), sección 8 |
| Search Console o Analytics "no encuentran" la propiedad | La cuenta conectada no tiene acceso al sitio del cliente | Pide al cliente que te dé acceso ([01-composio.md](01-composio.md)) o conecta la cuenta correcta |
| DataForSEO: error de saldo o "payment required" | Saldo agotado o límite diario alcanzado | Recarga o sube el límite en el panel de DataForSEO ([03-dataforseo.md](03-dataforseo.md)) |
| Decodo o Clarity: "límite alcanzado" | Se agotó la cuota gratuita del mes o del día | Espera a que se renueve o pasa a un plan de pago. Clarity: solo 10 consultas al día por proyecto |
| Una página sale vacía o con un CAPTCHA | El sitio bloquea bots o necesita JavaScript | El agente reintenta con otras opciones. Si sigue, lo anota como "no se pudo leer" en el informe |

### Informes

| Síntoma | Causa | Solución |
|---|---|---|
| El CSV se ve con caracteres raros en Excel (`Ã±` en vez de `ñ`) | Excel abrió el archivo con otra codificación | En Excel: **Datos → Obtener datos → Desde texto/CSV** y elige *UTF-8* |
| El PDF no se genera | Falta `reportlab` o Chrome | `py -m pip install reportlab` y comprueba que Chrome está instalado |

---

## 3. Cómo pedirle ayuda al agente

El agente puede **revisar él mismo** casi todo: qué conexiones están activas, qué versión de Python tienes, si faltan librerías, qué dice un mensaje de error, por qué un script falló, y proponerte (o aplicar, con tu permiso) la solución.

### Qué decirle para que te ayude bien

Cuanta más información, mejor. Incluye:

1. **Qué estabas haciendo** ("estaba conectando DataForSEO", "estaba en la fase de baseline de IA").
2. **El mensaje de error exacto.** Cópialo y pégalo tal cual, mejor que resumirlo.
3. **Qué esperabas que pasara** y qué pasó en realidad.
4. **Qué ya intentaste.**

### Frases listas para copiar

**Revisión general de la instalación:**
> Revisa mi instalación: comprueba las conexiones MCP, la versión de Python, las librerías que necesitas y Node.js. Dime qué falla y cómo arreglarlo, paso a paso.

**Una conexión no funciona:**
> La conexión de DataForSEO no funciona. Revisa con `claude mcp list` cómo está configurada y dime qué está mal. No me pidas que te pegue claves en el chat.

**Un error concreto:**
> Al ejecutar la auditoría me sale este error: [pega aquí el error]. Explícame qué significa y cómo solucionarlo.

**Un script falló:**
> El script del informe falló. Revisa el error, dime la causa y propón la corrección antes de aplicarla.

**No entiendo un resultado:**
> En el informe, la página X sale como "no accesible para bots de IA". Explícame cómo lo comprobaste y qué tengo que hacer.

**Problema con una herramienta concreta (si tienes el plugin de Chrome DevTools):**
> Usa la skill de solución de problemas de Chrome DevTools para arreglar mi instalación. Uso Windows.

### Qué hace el agente cuando le pides ayuda

1. Ejecuta comprobaciones (por ejemplo `claude mcp list`, `py --version`, `node -v`) y lee los mensajes de error.
2. Te explica la causa en lenguaje claro.
3. Te propone la solución. Si implica instalar algo o cambiar una configuración, **te pide permiso** antes; Claude Code te muestra cada comando para que lo apruebes.
4. Si aprende algo útil (un error nuevo y su arreglo), lo apunta en la carpeta `Memoria/` para resolverlo más rápido la próxima vez.

---

## 4. Lo que el agente no hará por ti

Por seguridad, hay cosas que siempre tienes que hacer tú:

- **Escribir contraseñas o claves de API.** Nunca las pegues en el chat. Cuando una guía te pida una clave, escríbela tú directamente en el comando de PowerShell.
- **Iniciar sesión en tus cuentas** (Google, DataForSEO, Composio…). El agente te da el enlace y tú autorizas en el navegador.
- **Pagar o recargar saldo** en cualquier servicio.
- **Aprobar los permisos** que Claude Code te pide en pantalla.
- **Tocar la web del cliente.** El agente solo audita: nunca cambia nada en el sitio, ni en Search Console, ni en Cloudflare.

---

## 5. Si nada funciona

Guías de cada herramienta, con su sección de problemas propia:

| Herramienta | Guía |
|---|---|
| Claude Code, Python, Node.js, Chrome | [02-requisitos.md](02-requisitos.md) |
| Composio y sus apps | [01-composio.md](01-composio.md) |
| DataForSEO | [03-dataforseo.md](03-dataforseo.md) |
| Decodo | [04-decodo.md](04-decodo.md) |
| Chrome DevTools | [05-chrome-devtools.md](05-chrome-devtools.md) |

Ayuda oficial de cada servicio:

- **Claude Code:** https://code.claude.com/docs/en/troubleshoot-install
- **Composio:** https://docs.composio.dev
- **DataForSEO:** https://dataforseo.com/help-center
- **Decodo:** https://help.decodo.com
- **Chrome DevTools:** https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/troubleshooting.md
