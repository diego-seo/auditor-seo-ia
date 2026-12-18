# Logs del servidor: saber si los bots de IA visitan el sitio

Los **logs del servidor** (registros de acceso) son un archivo que guarda cada visita a la web: quién la pidió, a qué página, cuándo y qué respuesta recibió. Es el único lugar donde se ve si **los bots de ChatGPT, Claude o Google** están entrando realmente al sitio. Search Console solo informa de Googlebot.

Con los logs, el agente responde dos preguntas:

1. **¿Los bots de IA llegan a las money pages?**
2. **¿Reciben una página normal, o un error o bloqueo?**

Si algún bot de búsqueda con IA está bloqueado, ese hallazgo va **el primero del plan de mejoras**, por encima de todo lo demás.

> **Vía rápida** (si ya sabes lo que haces)
> 1. Pide al cliente el archivo de **logs de acceso** de los últimos **7 a 30 días** (formato Apache o Nginx, vale comprimido `.gz`).
> 2. Guárdalo en `Proyectos/<cliente>/logs/`.
> 3. Durante la auditoría, el agente lo analiza con su script. Si no hay logs, el informe dirá **"sin datos"**, nunca "limpio".

---

## Índice

1. [Qué bots busca el agente](#1-qué-bots-busca-el-agente)
2. [Cómo conseguir los logs](#2-cómo-conseguir-los-logs)
3. [Mensaje para pedírselos al cliente](#3-mensaje-para-pedírselos-al-cliente)
4. [Dónde guardarlos](#4-dónde-guardarlos)
5. [Qué hace el agente con ellos](#5-qué-hace-el-agente-con-ellos)
6. [Cómo leer el resultado](#6-cómo-leer-el-resultado)
7. [Plan gratuito y costes](#7-plan-gratuito-y-costes)
8. [Privacidad](#8-privacidad)
9. [Problemas frecuentes](#9-problemas-frecuentes)

---

## 1. Qué bots busca el agente

| Empresa | Bot | Para qué entra | Cómo se verifica que es auténtico |
|---|---|---|---|
| **OpenAI (ChatGPT)** | `OAI-SearchBot` | Indexar páginas para las respuestas con búsqueda de ChatGPT. **El más importante** | Lista oficial de IP: https://openai.com/searchbot.json |
| | `ChatGPT-User` | Visita una página cuando un usuario de ChatGPT la pide en ese momento | https://openai.com/chatgpt-user.json |
| | `GPTBot` | Recoger contenido para entrenar modelos | https://openai.com/gptbot.json |
| **Anthropic (Claude)** | `Claude-SearchBot` | Indexar páginas para las búsquedas de Claude | Lista oficial de IP: https://claude.com/crawling/bots.json (común a todos sus bots) |
| | `Claude-User` | Visita una página cuando un usuario de Claude la pide | Misma lista |
| | `ClaudeBot` | Recoger contenido para entrenar modelos | Misma lista |
| **Google (Gemini, AI Overviews, buscador)** | `Googlebot` | Rastreo del buscador de Google | DNS inverso (el nombre termina en `googlebot.com`, `google.com` o `googleusercontent.com`) o lista oficial: https://developers.google.com/static/crawling/ipranges/common-crawlers.json |
| **Microsoft (Bing)** | `bingbot` | Índice de Bing, que también usa ChatGPT | https://www.bing.com/toolbox/bingbot.json |

**Por qué hay que verificar:** cualquiera puede escribir "GPTBot" en su programa y hacerse pasar por él. El agente solo cuenta como auténtica una visita cuya IP está en la lista oficial de esa empresa. Las demás aparecen aparte como **"se hace pasar por…"**.

**Sobre Gemini:** Google no tiene un bot separado para Gemini. `Google-Extended` no es un bot que visite páginas: es solo una instrucción de `robots.txt` para decidir si el contenido se usa en los modelos de Google. Por eso, para Google, el agente mira `Googlebot`.

> 💡 Los bots de **búsqueda** (`OAI-SearchBot`, `Claude-SearchBot`, `Googlebot`, `bingbot`) y los de **usuario** (`ChatGPT-User`, `Claude-User`) son los que deciden si el sitio aparece en las respuestas de la IA. Los de **entrenamiento** (`GPTBot`, `ClaudeBot`) no afectan a esa visibilidad: bloquearlos es una decisión del dueño del sitio, no un error.

---

## 2. Cómo conseguir los logs

Los logs los tiene **el hosting del cliente**, no Google ni el agente. Cuánto tiempo los guarda depende del hosting: muchos solo conservan unos días, así que conviene pedirlos pronto.

| Tipo de hosting | Dónde suelen estar |
|---|---|
| **cPanel** (la mayoría de hostings compartidos) | Apartado **Métricas** → **Raw Access** (Acceso sin procesar). Se descarga un `.gz` por dominio |
| **Plesk** | En el dominio → **Registros** (Logs). Archivo `access_log` |
| **Servidor propio o VPS** | Apache: `/var/log/apache2/access.log` (o `/var/log/httpd/`). Nginx: `/var/log/nginx/access.log` |
| **Hosting gestionado de WordPress** | En su panel suele haber un apartado de logs. Si no, se piden al soporte del hosting |
| **Cloudflare** | Si el sitio pasa por Cloudflare, el servidor puede no ver todas las visitas (Cloudflare bloquea algunas antes). Cloudflare ofrece exportar sus registros (*Logpush*), pero hay que configurarlo antes: no recupera días pasados. Para esta auditoría basta con los logs del hosting |

> 💡 Los nombres de los menús cambian según el hosting y el idioma del panel. Si el cliente no los encuentra, que pida al soporte del hosting **"los logs de acceso (access logs) en bruto de los últimos 30 días"**.

**Cuánto pedir:** entre **7 y 30 días**. Menos de una semana puede no mostrar visitas de bots que pasan poco.

---

## 3. Mensaje para pedírselos al cliente

Copia y adapta:

> Hola, para la auditoría necesito los **logs de acceso del servidor** de los últimos 30 días (si no hay tantos, los que haya). Sirven para comprobar si los buscadores y las herramientas de IA, como ChatGPT o Google, están entrando a la web y si reciben bien las páginas.
>
> Suelen estar en el panel del hosting, en un apartado llamado "Raw Access", "Logs" o "Registros de acceso". Si no los encuentras, puedes pedirlos al soporte del hosting con esta frase: *"Necesito los access logs en bruto de los últimos 30 días"*.
>
> Envíamelos por un enlace privado (Drive, WeTransfer o similar), no por correo abierto, porque contienen direcciones IP de los visitantes. Solo los uso para la auditoría y los borro al terminar.

---

## 4. Dónde guardarlos

Dentro de la carpeta del proyecto del cliente:

```
Proyectos/
  nombre-del-cliente/
    logs/
      access.log
      access.log.1.gz
      ...
```

- Puedes dejar **varios archivos**: el agente los lee todos.
- **No hace falta descomprimir** los `.gz`.
- No cambies el contenido de los archivos.

---

## 5. Qué hace el agente con ellos

El agente usa un script propio que corre en tu computador. No envía los logs a ningún servicio.

1. **Lee los archivos** en formato Apache o Nginx (los habituales), comprimidos o no.
2. **Encuentra las visitas de los bots** de la [sección 1](#1-qué-bots-busca-el-agente) por su nombre.
3. **Comprueba que son auténticos** con las listas oficiales de IP de cada empresa. Las descarga en el momento del análisis, porque cambian con el tiempo.
4. **Cruza con las money pages** del cliente: qué páginas importantes visitó cada bot y cuáles no.
5. **Revisa la respuesta** que recibió cada bot: página normal (200), redirección (301/302), bloqueo (403), "demasiadas peticiones" (429), error del servidor (5xx) o página no encontrada (404).
6. **Entrega:**
   - Una tabla (CSV) con el detalle por bot y por página.
   - Un resumen para el informe, con el veredicto de cada bot.

> 💡 La guía de la auditoría recuerda que DataForSEO no analiza logs. El agente lo complementa con su rastreo (OnPage API), que comprueba qué páginas se pueden indexar. Los logs dicen **quién llegó**; el rastreo dice **qué podría encontrar**.

---

## 6. Cómo leer el resultado

| Veredicto | Qué significa | Prioridad en el plan |
|---|---|---|
| ✅ **Llega y recibe la página** | El bot visita las money pages y recibe respuesta 200 | Ninguna: está limpio |
| ⛔ **Bloqueado** | El bot recibe 403, 429 o errores 5xx de forma repetida | **La primera del plan.** Revisar firewall, Cloudflare, plugin de seguridad o `robots.txt` |
| ⚠️ **No llega a las money pages** | El bot visita el sitio, pero no las páginas importantes | Alta: revisar enlazado interno, sitemap y `robots.txt` |
| ⚠️ **No aparece** | Ninguna visita auténtica de ese bot en el periodo | Media: puede ser normal en sitios pequeños o periodos cortos. Se contrasta con `robots.txt` y con la visibilidad medida en IA |
| 🕵️ **Se hace pasar por…** | Visitas con nombre de bot desde IP que no son de la empresa | Informativo: no son el bot real. Si son muchas, el cliente puede querer bloquearlas |
| ❔ **Sin datos** | No se entregaron logs | El informe lo indica. **Nunca se da por limpio** |

---

## 7. Plan gratuito y costes

| Qué | Cuánto |
|---|---|
| **Análisis de logs del agente** | **Gratis y sin límites**: el script corre en tu computador y no consulta ninguna API de pago |
| **Listas oficiales de IP** | Gratis y públicas (OpenAI, Anthropic, Google, Microsoft) |
| **Logs del hosting** | Normalmente incluidos en el hosting del cliente, sin coste |

---

## 8. Privacidad

Los logs contienen las **direcciones IP de los visitantes** del sitio, que en muchos países se consideran datos personales. Por eso:

- Pide que te los envíen por un **enlace privado**, no adjuntos en un correo abierto.
- El agente los analiza **en tu computador**: no los sube a ningún servicio.
- El informe solo muestra datos de **bots**, nunca IP de personas.
- **Borra los logs** de la carpeta del proyecto cuando termines la auditoría.

---

## 9. Problemas frecuentes

**El cliente no encuentra los logs**
- Que los pida al soporte del hosting: *"Necesito los access logs en bruto de los últimos 30 días"*.
- Algunos hostings muy básicos no los guardan. En ese caso el informe dirá "sin datos" y lo recomendará como mejora (activar los logs de acceso).

**El agente dice que no reconoce el formato**
- Probablemente no es un log de acceso (por ejemplo, es un log de errores, `error_log`). Pide el de **acceso**.
- Si el hosting usa un formato propio, pásale al agente las primeras líneas del archivo y pídele que lo adapte. No compartas el archivo completo fuera de tu computador.

**Solo hay visitas de unos pocos días**
- El hosting guarda poco tiempo. El análisis vale igual, pero el informe indicará que el periodo es corto. Si el cliente puede, que guarde los logs de las próximas semanas y los envíe.

**Muchas visitas "se hace pasar por GPTBot" (u otro bot)**
- Es habitual: hay programas que usan esos nombres para no ser bloqueados. No es el bot real y no afecta a la visibilidad en IA.

**El sitio usa Cloudflare y casi no aparecen bots**
- Cloudflare puede estar bloqueándolos antes de que lleguen al servidor, y por eso no salen en los logs. El agente lo cruza con su comprobación de Cloudflare y te da la lista de lo que el dueño debe revisar en el panel de Cloudflare (*AI Crawl Control*).

**Más ayuda**
- Pregúntale al agente, por ejemplo: *"Analiza los logs de este proyecto y explícame por qué ClaudeBot no aparece"*. Ver [99-problemas-frecuentes.md](99-problemas-frecuentes.md).

> 💡 Datos de los bots consultados en diciembre de 2026 en las páginas oficiales: OpenAI (https://developers.openai.com/api/docs/bots), Anthropic (https://support.claude.com/en/articles/8896518), Google (https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers) y Bing.
