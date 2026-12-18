# Auditor SEO y de visibilidad en IA — Empieza aquí

Esta carpeta es la base de conocimiento del agente. Aquí está todo lo que necesitas para instalarlo, conectar sus herramientas y hacer tu primera auditoría, explicado paso a paso.

> **¿Ya tienes experiencia con Claude Code y MCPs?** Cada guía empieza con un recuadro **"Vía rápida"** con solo los comandos. Si es tu primera vez, sigue los pasos completos que vienen debajo: no se salta nada.

---

## 1. Qué es este agente

Es un **auditor**. Revisa un sitio web y te dice qué está impidiendo que posicione en Google y que aparezca en las respuestas de las herramientas de IA, y en qué orden conviene arreglarlo.

Mide tres motores de IA: **ChatGPT, Claude y Gemini**, además de los AI Overviews y el Modo IA de Google. Copilot no se mide por API: se revisa a mano en el informe *AI Performance* de Bing Webmaster.

No es un rastreador de posiciones ni una herramienta de seguimiento: recoge los datos en el momento de la auditoría, hace el diagnóstico y entrega:

- un **panel HTML** con los hallazgos y las gráficas, que se abre en cualquier navegador;
- un **PDF** del mismo informe, para enviarlo a tu cliente;
- un **plan priorizado** de mejoras.

### Cómo audita

La auditoría sigue siempre el mismo orden, porque cada paso depende del anterior:

| Fase | Pregunta que responde |
|---|---|
| 0. Arranque | ¿Qué vende el cliente y quiénes son sus competidores? |
| 1. Money pages | ¿Qué búsquedas generan ingresos y existe una página para cada una? |
| 2. Acceso | ¿Google y los bots de IA pueden llegar a esas páginas y leerlas? |
| 3. Salud | ¿Hay errores que impidan encontrar, leer o entender las páginas importantes? |
| 4. Confianza | ¿El resto de internet habla de la marca y la enlaza? |
| 5. Línea base | ¿Dónde está hoy el sitio en Google y en las respuestas de IA? |
| 6. Cobertura | ¿Cada money page responde las preguntas que hacen los compradores y la IA? |
| 7. Enfoque | ¿El sitio está centrado en lo que vende o se dispersa en temas ajenos? |
| 8. Plan | ¿Qué se arregla primero? |

---

## 2. Qué necesitas antes de empezar

### En tu computador

| Requisito | Para qué | Guía |
|---|---|---|
| **Claude Code** | Es donde vive y trabaja el agente | [`02-requisitos.md`](02-requisitos.md) |
| **Python 3.11 o superior** | Ejecuta los análisis y genera los informes | [`02-requisitos.md`](02-requisitos.md) |
| **Google Chrome** | Comprobaciones técnicas y exportar a PDF | [`02-requisitos.md`](02-requisitos.md) |
| **Node.js (LTS)** | Lo necesitan algunas conexiones, como Chrome DevTools | [`02-requisitos.md`](02-requisitos.md) |

> **Usuarios de Windows:** ejecuta Python con el comando `py`, no con `python`. En muchos equipos `python` abre la Microsoft Store en vez de tu instalación, aunque Python esté instalado.

### Cuentas y servicios

| Servicio | Tipo | Para qué lo usa el agente | ¿Obligatorio? | Guía |
|---|---|---|---|---|
| **Composio** | Plataforma que conecta muchas apps | Search Console, Analytics, Bing, Clarity, Gmail, Drive y más, desde una sola conexión | Sí | [`01-composio.md`](01-composio.md) |
| **DataForSEO** | API de datos SEO (de pago por uso) | Keywords, rankings, rastreo técnico, enlaces y visibilidad en IA | Sí | [`03-dataforseo.md`](03-dataforseo.md) |
| **Decodo** | Lectura de páginas web | Ver la página como la ve un bot de IA (sin JavaScript) frente a un navegador, capturas de pantalla | Sí | [`04-decodo.md`](04-decodo.md) |
| **Chrome DevTools** | Control del navegador | Lighthouse, Core Web Vitals, pruebas técnicas | Sí | [`05-chrome-devtools.md`](05-chrome-devtools.md) |
| **SerpApi** *(opcional)* | Resultados de Google | Medir gratis si el cliente aparece en el Modo IA de Google (250 búsquedas al mes) | No | [`08-serpapi.md`](08-serpapi.md) |

### Accesos del cliente que vas a auditar

Pídelos antes de empezar. Sin ellos, la auditoría se puede hacer igual, pero quedan pasos sin cerrar y el informe lo indica.

| Acceso | Por qué importa |
|---|---|
| **Google Search Console** | Penalizaciones manuales, indexación, posición real y CTR de cada página. Ninguna API externa lo reemplaza |
| **Google Analytics 4** | Tráfico real, incluido el que llega desde herramientas de IA |
| **Bing Webmaster Tools** | ChatGPT y Copilot usan el índice de Bing. Incluye el informe de rendimiento en IA |
| **Microsoft Clarity** *(opcional)* | Comportamiento de los usuarios en las páginas clave |
| **Logs del servidor** *(opcional)* | Saber si los bots de IA llegan de verdad a las páginas. Cómo pedirlos: [`07-logs-del-servidor.md`](07-logs-del-servidor.md) |
| **Quién administra Cloudflare** *(si lo usa)* | Revisar si el firewall bloquea a los bots de IA |

---

## 3. Orden de instalación

Sigue las guías en este orden. Cada una termina con una prueba para confirmar que quedó bien antes de pasar a la siguiente.

1. [`02-requisitos.md`](02-requisitos.md) — Claude Code, Python, Node.js y Chrome
2. [`01-composio.md`](01-composio.md) — Composio y las apps conectadas a través de él
3. [`03-dataforseo.md`](03-dataforseo.md) — cuenta, límite de gasto y conexión
4. [`04-decodo.md`](04-decodo.md) — conector y prueba de JavaScript
5. [`05-chrome-devtools.md`](05-chrome-devtools.md) — Lighthouse, rendimiento y pruebas técnicas
6. [`06-primera-auditoria.md`](06-primera-auditoria.md) — tu primera auditoría completa: preguntas, fases, costes reales y revisión del informe
7. [`07-logs-del-servidor.md`](07-logs-del-servidor.md) — pedir y analizar los logs del cliente (opcional)
8. [`08-serpapi.md`](08-serpapi.md) — medir gratis el Modo IA de Google (opcional)

---

## 4. Palabras que vas a ver

| Término | Qué significa |
|---|---|
| **MCP** | *Model Context Protocol*. Es el "enchufe" que permite a Claude usar una herramienta externa (DataForSEO, Composio, etc.). Cada MCP se instala una vez |
| **API** | La puerta por la que un programa pide datos a un servicio. Normalmente requiere una clave |
| **Clave de API** | Contraseña que identifica tu cuenta ante un servicio. **Nunca la pegues en el chat** ni la compartas |
| **OAuth** | Inicio de sesión con permiso: se abre una ventana de Google (u otro servicio), entras con tu cuenta y autorizas. No compartes tu contraseña con nadie |
| **Money page** | Página creada para convertir: pedir una demo, comprar, ver precios, contactar |
| **Toolkit** | En Composio, cada app conectada (Gmail, Search Console…) |
| **Fan-out** | Las búsquedas extra que hace una IA por detrás para construir una respuesta |

---

## 5. Cuánto cuesta usarlo

El agente no cobra nada por sí mismo, pero algunas herramientas sí:

- **DataForSEO** cobra por cada consulta. Como referencia, la parte de visibilidad en IA con 12 preguntas de comprador repetidas 20 veces cada una cuesta **entre 2 y 2,50 USD por auditoría**. Si aumentas el número de preguntas o de repeticiones, el coste sube en proporción. Los detalles, en [`03-dataforseo.md`](03-dataforseo.md).
- **Composio, Decodo** y el resto tienen sus propios planes.

### Qué puedes usar gratis

| Servicio | Gratis | ¿Alcanza para auditar? |
|---|---|---|
| **Composio** | 10.000 llamadas al mes + 2 USD de crédito una vez, sin tarjeta | Sí, de sobra |
| **Search Console, Analytics, Bing Webmaster Tools, Clarity** | Gratis (la API de Clarity: 10 consultas al día por proyecto) | Sí |
| **Decodo** | 10.000 peticiones al mes, sin tarjeta | Sí, más de 15 auditorías de sitios medianos |
| **DataForSEO** | 1 USD de prueba y un *sandbox* con datos de ejemplo. No tiene plan mensual gratis | No: hay que recargar (mínimo 50 USD, no caduca) |
| **Chrome DevTools** | Gratis y sin límites (se ejecuta en tu equipo) | Sí |
| **SerpApi** *(opcional)* | 250 búsquedas al mes y 50 por hora | Sí: el Modo IA de una auditoría usa 24, unas 10 auditorías al mes |

El único gasto obligatorio para auditar es **DataForSEO**. Cada guía tiene una sección *Plan gratuito y costes* con el detalle y la fecha de consulta.

El agente siempre te avisará antes de lanzar una consulta de pago grande.

---

## 6. Seguridad

- **Nunca pegues claves, contraseñas ni tokens en el chat.** Las guías te dicen dónde va cada una.
- El agente **no modifica** la web del cliente, **no envía** correos a nadie y **no publica** nada: prepara el trabajo para que lo revises tú.
- Los datos de cada cliente se guardan solo en tu computador, en `Proyectos/<cliente>/`.

---

## 7. Estructura de la carpeta del agente

```
├── CLAUDE.md          Instrucciones del agente (no hace falta tocarlo)
├── documentacion/     Esta base de conocimiento
├── Skills/            Las habilidades del agente, una por carpeta
├── scripts/           Código de apoyo que usan las habilidades
├── MCPs/              Configuración de las conexiones
├── Proyectos/         Una carpeta por cada sitio auditado
├── Paneles/           Paneles HTML y PDF generados
└── Memoria/           Lo que el agente aprende de auditoría en auditoría
```

---

## 8. Si algo falla

Cada guía tiene al final una sección **"Problemas frecuentes"**. Los errores generales, y cómo pedirle ayuda al propio agente para cualquier otro problema, están en [`99-problemas-frecuentes.md`](99-problemas-frecuentes.md).
