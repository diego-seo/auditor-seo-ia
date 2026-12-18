# Composio: conectar Search Console, Analytics, Bing y el resto de apps

Composio es una plataforma que conecta a Claude con cientos de aplicaciones (Google Search Console, Google Analytics, Gmail, Drive, etc.) a través de **un solo MCP**. En lugar de instalar una conexión por cada app, instalas Composio una vez y desde ahí conectas todas las que necesites.

El agente lo usa para leer los datos del cliente que ninguna API externa puede darte: lo que Google y Bing saben de su sitio.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Crea tu cuenta en https://composio.dev y copia tu clave de consumidor desde el panel (https://dashboard.composio.dev).
> 2. En PowerShell:
>    ```powershell
>    claude mcp add --transport http composio https://connect.composio.dev/mcp --header "x-consumer-api-key: TU_CLAVE" --scope user
>    ```
> 3. Reinicia Claude Code, ejecuta `/mcp` y confirma que `composio` aparece conectado.
> 4. Pídele al agente: *"Conecta en Composio: Google Search Console, Google Analytics y Bing Webmaster Tools"*. Autoriza cada enlace que te dé.
> 5. Prueba: *"¿Qué apps tengo conectadas en Composio?"*

---

## Índice

1. [Qué apps conecta el agente y para qué](#1-qué-apps-conecta-el-agente-y-para-qué)
2. [Crear la cuenta en Composio](#2-crear-la-cuenta-en-composio)
3. [Conectar Composio a Claude Code](#3-conectar-composio-a-claude-code)
4. [Comprobar que funciona](#4-comprobar-que-funciona)
5. [Conectar cada app dentro de Composio](#5-conectar-cada-app-dentro-de-composio)
6. [Pedir acceso a las cuentas del cliente](#6-pedir-acceso-a-las-cuentas-del-cliente)
7. [Plan gratuito y costes](#7-plan-gratuito-y-costes)
8. [Seguridad](#8-seguridad)
9. [Problemas frecuentes](#9-problemas-frecuentes)

---

## 1. Qué apps conecta el agente y para qué

### Necesarias para auditar

| App | Para qué la usa el agente | Cómo se conecta |
|---|---|---|
| **Google Search Console** | Penalizaciones manuales, problemas de seguridad, indexación de las money pages, posición media y CTR, canibalización | Inicio de sesión con Google (OAuth) |
| **Google Analytics 4** | Tráfico real por página y tráfico que llega desde herramientas de IA | Inicio de sesión con Google (OAuth) |
| **Bing Webmaster Tools** | ChatGPT y Copilot usan el índice de Bing. Indexación en Bing, enlaces de competidores (*Similar sites*) e informe de rendimiento en IA | Clave de API de Bing o inicio de sesión, según lo que pida Composio |

### Opcionales

| App | Para qué |
|---|---|
| **Microsoft Clarity** | Comportamiento de los usuarios en las páginas clave. **Ojo:** su API solo da los últimos 3 días y permite 10 consultas diarias por proyecto, así que el agente hace una sola llamada por auditoría |
| **Google Drive** | Guardar los informes en la nube |
| **Google Sheets / Google Docs** | Exportar tablas o el informe en formato editable |
| **Gmail** | Preparar un **borrador** de correo con el informe. El agente nunca lo envía: lo envías tú |
| **SerpApi** | Medir gratis el Modo IA de Google. Se conecta con tu clave de SerpApi: ver [`08-serpapi.md`](08-serpapi.md) |

### ¿Ya tienes Search Console o Analytics conectados por otro MCP?

Composio es la forma más fácil, porque conecta todas las apps de una vez. Pero si ya tenías Search Console, Analytics 4 o Bing conectados a Claude Code con su propio MCP, **no hace falta quitarlos ni repetirlos en Composio**: el agente usa el que encuentre.

| Lo que tienes | Qué hace el agente |
|---|---|
| Solo Composio | Usa Composio |
| Solo un MCP directo (por ejemplo, de Search Console) | Usa ese MCP. No te pide instalar Composio para ese servicio |
| Los dos para el mismo servicio | **Te pregunta cuál usar** y usa solo ese durante toda la auditoría |
| Ninguno | Te indica cómo conectarlo con Composio |

Por qué pregunta cuando hay dos: cada conexión puede estar autorizada con una **cuenta de Google distinta**, y cada cuenta ve propiedades distintas. Si mezclara las dos, podría decir que un cliente "no tiene datos" cuando en realidad era la otra cuenta la que tenía acceso.

Consejos:

- Puedes conectar en Composio solo lo que te falte (por ejemplo, Bing) y dejar el resto en tus MCP directos.
- Si tienes dos conexiones con cuentas distintas, dile al agente cuál tiene acceso al cliente: *"Para este cliente usa la conexión de Composio"*.
- El agente **nunca** quita ni cambia tus MCP ni tus conexiones.

---

## 2. Crear la cuenta en Composio

1. Entra en **https://composio.dev** y crea una cuenta. Puedes usar tu cuenta de Google.
2. Al terminar llegarás al panel: **https://dashboard.composio.dev**.
3. En el panel, busca la sección de configuración para clientes de IA (*AI Clients* / *Connect*) y **copia tu clave de consumidor** (*consumer API key*). Es una cadena larga de letras y números.

> ⚠️ **Esa clave da acceso a todas las apps que conectes.** Trátala como una contraseña: no la pegues en el chat, no la envíes por correo y no la subas a ningún repositorio.

> 💡 La interfaz de Composio cambia con frecuencia. Si no encuentras la clave con esos nombres, busca en el panel algo como "MCP", "API key" o "Connect", o escríbele a su soporte: support@composio.dev.

---

## 3. Conectar Composio a Claude Code

Hay dos formas. **Te recomendamos la opción A**: es la que está probada con este agente en Windows.

### Opción A — Conexión directa por HTTP (recomendada)

1. Abre **PowerShell** (tecla Windows → escribe "PowerShell" → Enter).
2. Copia este comando, **reemplaza `TU_CLAVE`** por la clave que copiaste en el paso anterior y pulsa Enter:

   ```powershell
   claude mcp add --transport http composio https://connect.composio.dev/mcp --header "x-consumer-api-key: TU_CLAVE" --scope user
   ```

   Qué hace cada parte:
   - `--transport http`: se conecta a Composio por internet.
   - `composio`: el nombre con el que Claude Code reconocerá la conexión.
   - `https://connect.composio.dev/mcp`: la dirección del servidor de Composio.
   - `--header "x-consumer-api-key: ..."`: tu clave, para que Composio sepa que eres tú.
   - `--scope user`: deja Composio disponible en todas tus carpetas, no solo en esta.

3. **Cierra y vuelve a abrir Claude Code** (o la app de escritorio de Claude) para que cargue la conexión.

> 💡 Si usas la app de escritorio de Claude (pestaña Code), el comando es el mismo: se ejecuta en PowerShell y la app lo recoge al reiniciarla.

### Opción B — Plugin oficial de Composio

Composio publica un plugin para Claude Code. Dentro de Claude Code, escribe:

```
/plugin marketplace add ComposioHQ/composio-plugin-cc
/plugin install composio@composio
```

El plugin funciona sobre la herramienta de línea de comandos de Composio, cuyo instalador oficial está pensado para macOS y Linux. **En Windows no lo hemos probado**: si eliges esta vía y falla, vuelve a la opción A.

---

## 4. Comprobar que funciona

1. En Claude Code escribe:
   ```
   /mcp
   ```
   Debe aparecer **composio** en la lista, con estado conectado.
2. Pregúntale al agente:
   > ¿Qué apps tengo conectadas en Composio?

   Si responde con una lista (aunque esté vacía), Composio está funcionando. Si dice que no tiene acceso a Composio, ve a [Problemas frecuentes](#9-problemas-frecuentes).

---

## 5. Conectar cada app dentro de Composio

La forma más sencilla es **pedírselo al agente desde el chat**. Él genera un enlace de autorización, tú lo abres, inicias sesión y aceptas. La conexión queda guardada: no tendrás que repetirlo en cada auditoría.

### Paso a paso general

1. Escribe en el chat, por ejemplo:
   > Conecta Google Search Console en Composio.
2. El agente te dará un **enlace**. Ábrelo en tu navegador.
3. Inicia sesión con la cuenta correcta (ver la nota de abajo) y pulsa **Permitir / Autorizar**.
4. Vuelve al chat y dile que ya terminaste. El agente confirmará la conexión.

> ⏱️ Los enlaces de autorización caducan en pocos minutos. Si ves un error de enlace expirado, pide uno nuevo.

> 👤 **¿Con qué cuenta inicio sesión?** Con la cuenta de Google (o Microsoft) que **tiene acceso a las propiedades de tus clientes**. Normalmente es tu cuenta profesional, a la que cada cliente le da acceso (ver [sección 6](#6-pedir-acceso-a-las-cuentas-del-cliente)). Así conectas una sola vez y ves todos los clientes.

### Apps que piden clave de API en vez de inicio de sesión

Algunas apps no usan "Iniciar sesión con Google", sino una clave. Composio te mostrará un formulario para pegarla (en su página, **no en el chat**). Así se consigue cada una:

| App | Dónde sacar la clave |
|---|---|
| **Bing Webmaster Tools** | En https://www.bing.com/webmasters → icono de engranaje (**Configuración**) → **Acceso a la API** → **Clave de API** → Generar |
| **Microsoft Clarity** | En https://clarity.microsoft.com → abre el proyecto → **Configuración** → **Exportación de datos** → **Generar nuevo token de API**. Cada proyecto (cada sitio) tiene su propio token |

> 💡 Los nombres de los menús pueden variar un poco según el idioma de tu cuenta o si el servicio cambia su diseño.

### Conectar todas de una vez

Puedes pedirlo así y el agente te irá dando un enlace por app:

> Conecta en Composio: Google Search Console, Google Analytics y Bing Webmaster Tools. Después, si quiero, Clarity, Drive y Gmail.

---

## 6. Pedir acceso a las cuentas del cliente

Para que el agente lea los datos de un cliente, **el cliente tiene que darle acceso a tu cuenta**. Envíale estas instrucciones (sustituye `tu-correo@ejemplo.com` por el correo con el que conectaste Composio):

**Google Search Console**
1. Entrar en https://search.google.com/search-console y elegir la propiedad del sitio.
2. **Configuración** → **Usuarios y permisos** → **Añadir usuario**.
3. Escribir `tu-correo@ejemplo.com` y elegir el permiso **Completo**. (Con *Restringido* se ven casi todos los informes; si después no puedes revisar la sección de Configuración, pide *Completo*).

**Google Analytics 4**
1. Entrar en https://analytics.google.com → **Administrar** (engranaje abajo a la izquierda).
2. En la propiedad: **Gestión de acceso a la propiedad** → botón **+** → **Añadir usuarios**.
3. Escribir `tu-correo@ejemplo.com` con el rol **Lector**.

**Bing Webmaster Tools**
1. Entrar en https://www.bing.com/webmasters y elegir el sitio.
2. **Configuración** → **Administración de usuarios** → **Agregar usuario**.
3. Escribir `tu-correo@ejemplo.com` con el rol **Lectura**.

> 💡 Si el cliente aún no tiene Bing Webmaster Tools, puede crearlo en dos minutos **importando el sitio desde Search Console**: desde la pantalla de inicio de Bing Webmaster Tools, opción *Importar desde Google Search Console*.

**Microsoft Clarity** *(opcional)*
1. Entrar en https://clarity.microsoft.com → abrir el proyecto.
2. **Configuración** → **Equipo** → **Agregar miembro** → `tu-correo@ejemplo.com`.
3. O bien pedirle directamente el token de exportación de datos (ver tabla de la sección 5).

---

## 7. Plan gratuito y costes

### Composio

| Plan | Qué incluye |
|---|---|
| **Gratis (0 USD, sin tarjeta)** | **10.000 llamadas a herramientas al mes** (cada consulta a una app cuenta como una), **2 USD de crédito de regalo una sola vez**, hasta 3 miembros y hasta 10 cuentas por app |
| Standard | 18 USD por usuario al mes, con 10.000 llamadas y 18 USD de crédito al mes. Al consultarlo aparecía como "próximamente" |

**¿Alcanza el plan gratis?** Sí, con holgura. Una auditoría usa unas pocas decenas de llamadas a Composio, así que 10.000 al mes dan para muchas auditorías.

### Las apps conectadas

| App | Plan gratuito | Si necesitas más |
|---|---|---|
| **Google Search Console** | Gratis | — |
| **Google Analytics 4** | Gratis | — |
| **Bing Webmaster Tools** | Gratis | — |
| **Microsoft Clarity** | Gratis. Su API permite **10 consultas al día por proyecto**, con datos de los **últimos 3 días** y **hasta 1.000 filas** por consulta | — |
| **Gmail, Drive, Docs, Sheets** | Gratis con una cuenta de Google | — |

> 💡 Cifras consultadas en diciembre de 2026 en las páginas oficiales de precios: https://composio.dev/pricing y la documentación de la API de Clarity. Los precios cambian: revísalos antes de presupuestar.

El agente te avisará antes de lanzar consultas de pago numerosas.

---

## 8. Seguridad

- **Tu clave de consumidor de Composio y las claves de API de cada app nunca van en el chat.** Si alguna vez la pegaste por error, regenérala en el panel correspondiente.
- Cada conexión con Google o Microsoft es una autorización que puedes **revocar** cuando quieras:
  - desde el chat: *"Desconecta Gmail de Composio"*;
  - o desde tu cuenta de Google: https://myaccount.google.com/permissions.
- El agente solo **lee** datos. No modifica Search Console, Analytics ni la web del cliente, y con Gmail solo prepara borradores.
- Si dejas de trabajar con un cliente, pídele que te quite el acceso o elimínalo tú.

---

## 9. Problemas frecuentes

**`/mcp` no muestra `composio`**
- ¿Reiniciaste Claude Code después de ejecutar el comando? Ciérralo del todo y ábrelo de nuevo.
- Comprueba que el comando se ejecutó sin errores. Puedes ver las conexiones con:
  ```powershell
  claude mcp list
  ```
- Si aparece repetido o mal configurado, bórralo y vuelve a añadirlo:
  ```powershell
  claude mcp remove composio --scope user
  ```

**`composio` aparece, pero con error o desconectado**
- La clave puede estar mal copiada (un espacio de más, una letra que falta). Bórralo y vuelve a añadirlo copiando la clave de nuevo.
- Revisa tu conexión a internet o si tu red bloquea `connect.composio.dev` (pasa en algunas redes corporativas).

**El enlace de autorización dice que caducó**
- Pide al agente uno nuevo. Ábrelo nada más recibirlo.

**Conecté Search Console, pero no veo el sitio del cliente**
- Iniciaste sesión con una cuenta de Google distinta a la que tiene acceso al cliente. Pide al agente que desconecte Search Console y vuelve a conectarlo con la cuenta correcta.
- O el cliente todavía no te ha dado acceso (ver [sección 6](#6-pedir-acceso-a-las-cuentas-del-cliente)).

**Clarity devuelve un error de límite**
- Es normal: su API permite solo 10 consultas al día por proyecto. Espera al día siguiente. El agente guarda la respuesta de cada auditoría para no repetir la llamada.

**Nada de lo anterior funciona**
- Soporte de Composio: support@composio.dev
- Documentación oficial: https://docs.composio.dev
