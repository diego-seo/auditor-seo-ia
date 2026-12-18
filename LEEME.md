# Auditor SEO y de visibilidad en IA

Agente para Claude Code que audita un sitio web: revisa por qué no posiciona en Google ni aparece en las respuestas de ChatGPT, Claude y Gemini, y entrega un informe en HTML y PDF con un plan de mejoras priorizado.

Solo audita: nunca modifica la web del cliente ni sus cuentas, y nunca envía correos ni publica nada.

## Empieza aquí

**Abre [`documentacion/00-LEEME-PRIMERO.md`](documentacion/00-LEEME-PRIMERO.md)** y sigue las guías en el orden que indica:

1. Instalar los requisitos: Claude Code, Python, Node.js y Chrome.
2. Conectar las herramientas: Composio, DataForSEO, Decodo y Chrome DevTools. Opcional y gratis: SerpApi, para el Modo IA de Google.
3. Comprobar en Claude Code con `/mcp` que las cuatro aparecen conectadas.
4. Hacer la primera auditoría: abre Claude Code **en esta carpeta** y escribe *"Haz una auditoría de https://www.ejemplo.com"*.

## Qué hay en cada carpeta

| Carpeta | Contenido |
|---|---|
| `documentacion/` | Guías de instalación, primera auditoría y problemas frecuentes |
| `CLAUDE.md` | Instrucciones del agente (no hace falta editarlo) |
| `Skills/` | La metodología de auditoría y los análisis de apoyo |
| `scripts/` | Scripts de Python: logs, HTML inicial frente a renderizado, visibilidad en IA, Modo IA e informe |
| `Paneles/` | Diseño del informe y un ejemplo con datos inventados |
| `MCPs/` | Referencia rápida de los comandos de conexión (sin claves) |
| `Memoria/` | Lo que el agente va aprendiendo de una auditoría a otra |
| `Proyectos/` | Una carpeta por sitio auditado; `_plantilla/` es la base |

> Nunca pegues claves ni contraseñas en el chat ni en estos archivos. Las guías indican dónde escribirlas.

## Autor

Creado por **Diego González** ([github.com/diego-seo](https://github.com/diego-seo)).

## Licencia

Licencia **MIT**: puedes usar, copiar, modificar, mejorar y redistribuir este agente libremente, también con fines comerciales, con una única condición: **mantener el aviso de autoría** (el archivo [`LICENSE`](LICENSE) con el nombre del autor) en todas las copias o versiones derivadas.

Las fuentes DejaVu de `Skills/keyword-cannibalization-detector/scripts/fonts/` conservan su propia licencia libre y no forman parte de la licencia MIT.
