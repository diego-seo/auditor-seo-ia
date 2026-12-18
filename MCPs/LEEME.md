# MCPs: plantillas de conexión

Esta carpeta guarda **plantillas** de los comandos para conectar las herramientas del agente a Claude Code. **No contiene claves ni contraseñas**: donde dice `TU_CLAVE`, la escribes tú directamente en PowerShell, nunca aquí ni en el chat.

Las instrucciones paso a paso están en la carpeta `documentacion/`. Este archivo es la referencia rápida.

| Herramienta | Comando recomendado | Guía |
|---|---|---|
| **Composio** | `claude mcp add --transport http composio https://connect.composio.dev/mcp --header "x-consumer-api-key: TU_CLAVE" --scope user` | `documentacion/01-composio.md` |
| **DataForSEO** | `claude mcp add --transport http dataforseo https://mcp.dataforseo.com/v3/mcp --scope user` (después, `/mcp` → Authenticate) | `documentacion/03-dataforseo.md` |
| **Decodo** | Conector de Decodo desde el directorio de conectores de claude.ai, o `claude mcp add --transport http decodo https://mcp.decodo.com/mcp --header "Authorization: Bearer TU_CLAVE" --scope user` | `documentacion/04-decodo.md` |
| **Chrome DevTools** | Dentro de Claude Code: `/plugin marketplace add ChromeDevTools/chrome-devtools-mcp` y `/plugin install chrome-devtools-mcp@chrome-devtools-plugins` | `documentacion/05-chrome-devtools.md` |
| **SerpApi** *(opcional)* | App **SerpApi** en Composio, o `claude mcp add --transport http serpapi https://mcp.serpapi.com/mcp --header "Authorization: Bearer TU_CLAVE" --scope user` | `documentacion/08-serpapi.md` |

Para ver qué tienes conectado:

```powershell
claude mcp list
```

> ⚠️ No guardes en esta carpeta archivos con claves reales. Si compartes o vendes la carpeta del agente, viajarían con ella.
