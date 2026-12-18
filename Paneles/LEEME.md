# Paneles: el informe de la auditoría

El informe se genera a partir de un archivo de datos (`informe.json`) que el agente rellena al terminar la auditoría.

| Archivo | Qué es |
|---|---|
| `fuentes/` | Carpeta opcional para incrustar una fuente con licencia libre (ver su LEEME). Vacía, el informe usa **Arial** |
| `informe.css` | Estilos del informe: diseño neutro, sin marca. Verde = correcto, rojo = bloqueante, ámbar = atención, gris = sin datos (siempre con icono y texto, nunca solo color) |
| `ejemplo-informe.json` | Datos **inventados** para ver el diseño |
| `ejemplo-informe.html` / `.pdf` | El resultado del ejemplo |

## Cómo se genera

```powershell
py scripts/generar_informe.py --datos "Proyectos/<dominio>/informe/informe.json" --salida "Proyectos/<dominio>/informe" --pdf
```

- Crea `informe.html`: un solo archivo con todo dentro (estilos e imágenes), que se puede enviar o abrir sin internet.
- Con `--pdf` crea también `informe.pdf` usando Google Chrome. Si Chrome no está, abre el HTML en el navegador y usa **Imprimir → Guardar como PDF**.

## Tu marca en el informe (opcional)

Por defecto el informe sale **neutro**, sin marca. Si quieres entregarlo con la tuya, crea la carpeta `Paneles/marca/` con tus logos y un `marca.json`:

```json
{
  "nombre": "Tu marca",
  "autor": "Tu nombre",
  "logo_portada": "logo-claro.svg",
  "logo_pie": "logo-oscuro.svg",
  "simbolo_fondo": "simbolo.svg",
  "portada_fondo": "#111111",
  "portada_texto": "#ffffff",
  "acento": "#2f80ed",
  "contacto": ["tusitio.com", "linkedin.com/in/tu-perfil", "correo@tusitio.com"]
}
```

| Campo | Qué es |
|---|---|
| `logo_portada` | Logo para la portada. Va sobre `portada_fondo`, así que suele ser la versión clara |
| `logo_pie` | Logo para el bloque del autor al final, sobre fondo blanco |
| `simbolo_fondo` | *(opcional)* Símbolo que se ve muy tenue en la esquina de la portada |
| `portada_fondo`, `portada_texto`, `acento` | Colores de la portada. El acento se usa en el marco y la etiqueta |
| `contacto` | Líneas de contacto: salen en la portada y al final |

Solo cambian la **portada**, que en el PDF ocupa la primera hoja completa, y el **bloque del autor** al final. Los colores de estado (verde, ámbar, rojo) y los gráficos no cambian, para que el informe se lea igual con cualquier marca. No pongas datos bancarios ni de facturación: el informe lo reenvían a otras personas.

- `--marca "otra/carpeta"` usa una marca guardada en otro sitio.
- `--sin-marca` saca el informe neutro aunque tengas una marca configurada.
- `Paneles/marca/` está en `.gitignore`: tu marca no se publica si subes tu copia a un repositorio.

## Orden del informe

1. Portada
2. Resumen ejecutivo (texto, indicadores y las acciones más importantes)
3. **Plan de mejoras priorizado** (Acceso → Money pages → Enfoque y confianza → Contenido de apoyo)
4. Visibilidad en IA (tasa de mención por prompt y motor, memoria, fuentes)
5. Detalle por fase
6. Lo que no se pudo comprobar
7. Anexo (lo no prioritario)

## Formato de `informe.json`

Todos los bloques son opcionales: si uno falta, su sección no aparece. Valores de `estado` y `veredicto`: `ok`, `atencion`, `critico`, `sin_datos`.

```json
{
  "meta": {"titulo": "", "dominio": "", "cliente": "", "mercado": "", "fecha": "AAAA-MM-DD", "auditor": ""},

  "resumen": {
    "texto": ["párrafo 1", "párrafo 2"],
    "kpis": [{"etiqueta": "corta", "valor": "", "detalle": "opcional", "estado": "ok"},
             {"etiqueta": "", "partes": [{"etiqueta": "ChatGPT", "valor": "67%"}], "detalle": "", "estado": "atencion"}],
    "acciones_top": ["acción 1", "acción 2", "acción 3"]
  },

  "plan": [
    {"bloque": "Acceso | Money pages | Enfoque y confianza | Contenido de apoyo",
     "descripcion": "opcional",
     "acciones": [{"que": "", "donde": ["url"], "por_que": "", "evidencia": "",
                   "quien": "", "esfuerzo": "Bajo | Medio | Alto", "estado": "critico"}]}
  ],

  "visibilidad_ia": {
    "motores": ["ChatGPT", "Claude", "Gemini"],
    "corridas": 20,
    "nota": "",
    "prompts": [{"prompt": "", "tasas": {"ChatGPT": 0.85, "Claude": 0.6, "Gemini": null}}],
    "totales": {"ChatGPT": 0.35},
    "memoria": {"ChatGPT": {"reconoce": 14, "confunde": 4, "no_identifica": 2}},
    "tablas": [ /* tablas, mismo formato que abajo */ ]
  },

  "fases": [
    {"numero": 2, "titulo": "Acceso", "veredicto": "critico", "resumen": "",
     "hallazgos": [{"titulo": "", "estado": "critico", "detalle": "", "urls": [""],
                    "evidencia": "", "imagenes": ["../datos/captura.png"]}],
     "tablas": [{"titulo": "", "columnas": ["A", "B"], "columnas_numericas": ["B"],
                 "filas": [["texto", 12], ["texto", {"estado": "ok", "texto": "Correcto"}]],
                 "nota": "opcional"}]}
  ],

  "sin_datos": [{"que": "", "por_que": "", "acceso_necesario": ""}],
  "anexo": [{"titulo": "", "texto": ""}]
}
```

Notas:
- Indicadores: etiqueta corta (2–4 palabras); el contexto va en `detalle`. Para varias cifras en una tarjeta, usa `partes` en lugar de `valor`. Mejor 4 tarjetas (se muestran en 2 columnas).
- El informe **no lleva sección de fuentes**: si un hallazgo se apoya en un estudio, el dato va dentro del propio hallazgo.
- `tasas` van de 0 a 1 (0.85 = 85%). `null` = sin datos para ese motor.
- Las rutas de `imagenes` son relativas a la carpeta donde está `informe.json`.
- En una celda de tabla, `{"estado": "...", "texto": "..."}` se muestra como etiqueta de estado.
