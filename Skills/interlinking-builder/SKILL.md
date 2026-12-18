---
name: interlinking-builder
description: Genera estrategias de enlazado interno (interlinking) SEO a partir de listas de URLs en CSV o Excel. Usa este skill cuando el usuario suba un archivo con URLs y pida "crear enlaces internos", "generar interlinking", "plan de enlazado interno", "anchor texts para mis URLs", "estrategia de enlaces internos", "mapa de interlinking", o cualquier tarea relacionada con enlazar páginas de un sitio web entre sí. También actívalo cuando el usuario mencione "textos ancla", "anchor text semántico", "enlazado en cadena", "modelo silo", "hub and spoke", "páginas huérfanas", o pida conectar artículos/páginas/productos con enlaces. El output es siempre un documento Excel o CSV con URLs de origen, URLs de destino y 3 variaciones de anchor text semántico por enlace. SIEMPRE usa este skill cuando haya URLs y se hable de interlinking, enlaces internos o estructura de contenidos.
---

# Interlinking Builder

Skill para generar planes de enlazado interno SEO desde cero a partir de una lista de URLs. Convierte un inventario de páginas en una red de enlaces estratégicos con anchor texts semánticos diversificados.

## Filosofía

> "Un sitio sin interlinking es como una ciudad sin calles. Puedes tener los mejores edificios del mundo, pero si nadie puede llegar a ellos, no existen."

El enlazado interno es la palanca SEO más subestimada y más barata. No requiere presupuesto externo — solo estrategia. Este skill la aplica de forma sistemática.

---

## Input esperado

El usuario proporciona un archivo (CSV o Excel) con URLs de su sitio web. El formato mínimo requerido:

| Columna | Descripción | Requerida |
|---------|-------------|-----------|
| `url` | URL completa o relativa de la página | ✅ Sí |
| `titulo` / `title` | Título de la página o H1 | Recomendada |
| `tipo` / `type` | Categoría: artículo, categoría, producto, landing, home | Opcional |
| `keyword_principal` | La keyword que ataca esa página | Opcional |
| `volumen` | Volumen de búsqueda mensual estimado | Opcional (pero potencia el análisis) |
| `autoridad` / `trafico` | Tráfico actual o DA/PA estimado | Opcional |

**Si faltan columnas opcionales:** el skill infiere el tipo y relevancia semántica desde el título y la URL. Si no hay título, se extrae desde el slug de la URL.

### Entrada desde la cadena de skills

Si el usuario viene de `arquitectura-web-seo`, no le pidas que arme el archivo: ese
skill ya produce `02-url-map.csv` con las columnas `url,titulo,tipo,keyword_principal,volumen`,
que son exactamente las que este skill espera. Léelo tal cual.

Una salvedad que debes decir en voz alta, no callar: ese CSV puede traer URLs
**planificadas** (el sitio todavía no está publicado). En ese caso, el plan de
enlazado que generes es un blueprint para implementar cuando se construya el sitio,
no enlaces que ya se puedan poner. No verifiques que las URLs existan ni prometas
que están vivas. Cuando el sitio ya esté publicado, lo ideal es reexportar con las
URLs reales (sitemap) y volver a correr, porque ahí sí puedes detectar huérfanas de
verdad. Con URLs reales, el análisis es accionable de inmediato; con planificadas,
es un mapa a futuro. Ambos son válidos, pero no son lo mismo y el usuario debe
saber cuál tiene en la mano.

---

## Proceso de análisis

### Paso 1 — Leer e inventariar las URLs

1. Leer el archivo con `bash_tool` (pandas para Excel/CSV)
2. Limpiar y normalizar: quitar duplicados, trailing slashes, URLs vacías
3. Clasificar cada URL por tipo si no está declarado:
   - **Home**: URL raíz (`/` o dominio solo)
   - **Pilar/Categoría**: URLs cortas, 1-2 niveles de profundidad
   - **Artículo/Post**: URLs largas, con fechas o slugs descriptivos
   - **Producto**: URLs con `/producto/`, `/shop/`, `/tienda/`, etc.
   - **Landing**: URLs con `/servicios/`, `/landing/`, `/lp/`
4. Extraer entidades semánticas principales de cada URL/título (tema, industria, subtemas)

### Paso 2 — Determinar el modelo de arquitectura

Basado en el inventario de URLs, recomendar y aplicar el modelo más adecuado:

| Modelo | Cuándo aplicar |
|--------|----------------|
| **Hub-and-Spoke** | Hay páginas pilar claras + artículos de apoyo relacionados. Ideal para blogs y sitios de contenido. |
| **Cadena** | URLs pequeñas (<30), monotemáticas. Enlazar desde menor volumen → mayor volumen. |
| **SILO** | Múltiples categorías temáticas claramente separadas. E-commerce, portales. |
| **Vertizontal** | Combinación: SILO para organizar, cadena dentro de cada silo. Recomendado para >50 URLs multitemáticas. |

**Declarar el modelo elegido** al usuario antes de procesar, con justificación breve.

### Paso 3 — Generar los pares de enlace (Origen → Destino)

Reglas de priorización para crear los pares URL-origen → URL-destino:

**Regla 1 — Relevancia semántica (obligatoria)**
Solo se enlazan páginas que comparten entidades, temas o intención de búsqueda relacionada. Nunca cruzar temas sin relación.

**Regla 2 — Flujo de autoridad (cadena)**
- Enlazar desde páginas de MENOR volumen/autoridad → páginas de MAYOR volumen/autoridad
- Nunca desperdiciar autoridad enviándola hacia atrás (de competitivo a long-tail)

**Regla 3 — Bidireccionalidad pilar-apoyo**
- Las páginas pilar reciben enlaces desde sus artículos de apoyo
- Las páginas pilar también enlazan hacia sus artículos de apoyo
- Esto aumenta la visibilidad en AI Overviews y motores de respuesta

**Regla 4 — Cantidad equilibrada**
- Cada URL debe recibir mínimo 1 enlace entrante (evitar páginas huérfanas)
- Máximo recomendado: 40-44 enlaces totales por página
- En el plan: máximo 5-7 enlaces salientes por URL para no saturar

**Regla 5 — Profundidad de clics**
- Ninguna URL importante debe quedar a más de 3 clics del Home
- Si hay URLs muy profundas, priorizar que reciban al menos 1 enlace desde un nivel superior

### Paso 4 — Generar los Anchor Texts (3 variaciones por par)

Para cada par Origen→Destino, generar exactamente **3 anchor texts** con perfiles distintos:

| Variación | Tipo | Descripción | % uso recomendado |
|-----------|------|-------------|-------------------|
| **Ancla 1** | Coincidencia exacta o parcial alta | La keyword principal de la URL destino, o con 1-2 palabras de contexto | 5-10% |
| **Ancla 2** | Semántica / LSI | Sinónimo, variación o término relacionado. Misma intención, diferente redacción | 25-35% |
| **Ancla 3** | Long-tail descriptivo | Frase completa que describe el contenido destino + resuelve una intención de búsqueda | 55-70% |

**Reglas para los anchor texts:**
- Nunca usar "haz clic aquí", "leer más", "ver aquí", "este artículo" ni frases genéricas vacías
- El Ancla 3 debe poder insertarse naturalmente en un párrafo sin forzar la redacción
- Las 3 anclas deben ser semánticamente distintas entre sí (no parafrasear la misma frase)
- El "vecindario del enlace" importa: el ancla debe tener sentido dentro de una oración
- Todos los enlaces son **dofollow** por defecto (nunca nofollow en internos)

**Ejemplo de las 3 variaciones para URL destino `/blog/estrategia-contenidos-seo`:**
- Ancla 1: `estrategia de contenidos SEO`
- Ancla 2: `planificación de contenido para buscadores`  
- Ancla 3: `cómo crear una estrategia de contenidos que posicione en Google`

### Paso 5 — Detectar y reportar páginas huérfanas

Identificar todas las URLs que, después de generar el plan, no reciben ningún enlace entrante. Listarlas como alerta prioritaria al final del reporte.

---

## Output: Documento de salida

Generar un archivo Excel (`.xlsx`) con múltiples pestañas. Usar el skill `xlsx` si está disponible; si no, generar CSV.

### Pestaña 1: `Plan_Interlinking` (principal)

| Columna | Descripción |
|---------|-------------|
| `#` | Número de fila |
| `url_origen` | URL desde donde se inserta el enlace |
| `titulo_origen` | Título/H1 de la página origen |
| `url_destino` | URL a la que apunta el enlace |
| `titulo_destino` | Título/H1 de la página destino |
| `ancla_1_exacta` | Anchor text de coincidencia exacta/alta |
| `ancla_2_semantica` | Anchor text semántico/LSI |
| `ancla_3_longtail` | Anchor text descriptivo de cola larga |
| `tipo_enlace` | Hub→Spoke / Apoyo→Pilar / Cadena / Bidireccional |
| `prioridad` | Alta / Media / Baja (según impacto esperado) |
| `donde_insertar` | Sugerencia de ubicación: intro, cuerpo, conclusión |

### Pestaña 2: `Resumen_URLs`

Para cada URL del inventario:

| Columna | Descripción |
|---------|-------------|
| `url` | URL |
| `tipo` | Clasificación asignada |
| `enlaces_entrantes` | Cuántos enlaces recibe en el plan |
| `enlaces_salientes` | Cuántos enlaces envía |
| `estado` | ✅ Bien enlazada / ⚠️ Pocos enlaces / 🚨 Huérfana |

### Pestaña 3: `Alertas`

- URLs huérfanas (0 enlaces entrantes)
- URLs con >44 enlaces totales (riesgo de saturación)
- Pares con anchor text repetido hacia la misma URL
- URLs a más de 3 clics del home (si se puede inferir)

### Pestaña 4: `Modelo_Aplicado`

Descripción breve del modelo arquitectónico elegido (Hub-and-Spoke, SILO, Cadena, Vertizontal), justificación y diagrama de texto ASCII del flujo de autoridad.

---

## Instrucciones técnicas de implementación

```python
# Librerías necesarias
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
```

### Leer el archivo de entrada

```python
# Detectar formato automáticamente
import os

def leer_urls(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    if ext in ['.xlsx', '.xls']:
        df = pd.read_excel(filepath)
    elif ext == '.csv':
        # Intentar múltiples encodings y separadores
        for enc in ['utf-8', 'latin-1', 'cp1252']:
            for sep in [',', ';', '\t']:
                try:
                    df = pd.read_csv(filepath, encoding=enc, sep=sep)
                    if len(df.columns) > 1:
                        return df
                except:
                    continue
    return df
```

### Normalizar columnas

```python
# Mapear nombres de columnas comunes al estándar interno
COLUMN_MAP = {
    'url': ['url', 'URL', 'link', 'página', 'pagina', 'address', 'href'],
    'titulo': ['titulo', 'título', 'title', 'h1', 'nombre', 'name', 'page title'],
    'tipo': ['tipo', 'type', 'categoria', 'categoría', 'category', 'template'],
    'keyword': ['keyword', 'keyword_principal', 'kw', 'palabra clave', 'query'],
    'volumen': ['volumen', 'volume', 'busquedas', 'búsquedas', 'msv', 'monthly searches'],
    'autoridad': ['autoridad', 'authority', 'da', 'pa', 'trafico', 'tráfico', 'traffic']
}
```

### Generación de anchor texts

Los anchor texts se generan usando lógica semántica basada en:
1. El título/H1 de la URL destino
2. La keyword principal asignada (si existe)
3. El slug de la URL (palabras separadas por guiones)
4. El contexto temático del origen

**Si el archivo tiene poca información** (solo URLs sin títulos), el skill debe inferir el tema desde el slug:
- `/blog/como-hacer-link-building` → tema: "link building", "construcción de enlaces"
- `/servicios/diseno-web-bogota` → tema: "diseño web Bogotá", "servicios web Colombia"

---

## Priorización de enlaces

Asignar prioridad **Alta** cuando:
- La URL destino tiene volumen alto o es página pilar
- La URL origen tiene alta autoridad/tráfico
- El par crea bidireccionalidad pilar↔apoyo

Asignar prioridad **Media** cuando:
- Ambas URLs son artículos de apoyo del mismo clúster temático

Asignar prioridad **Baja** cuando:
- Son URLs relacionadas pero con baja autoridad y bajo volumen
- El enlace es principalmente para evitar páginas huérfanas

---

## Formato visual del Excel de salida

Aplicar el siguiente esquema de colores (marca del usuario):

```python
COLORES = {
    'header_bg': '090909',      # Negro
    'header_font': 'BBF340',    # Verde lima (texto en headers)
    'alta_prioridad': 'BBF340', # Verde lima para filas de prioridad alta
    'media_prioridad': 'E9E9E9',# Gris claro para media
    'baja_prioridad': 'F8F8F8', # Casi blanco para baja
    'alerta_roja': 'FF4444',    # Para URLs huérfanas
    'alerta_amarilla': 'FFD700',# Para warnings
    'texto_principal': '090909',
    'borde': 'D0D0D0'
}
```

---

## Comunicación con el usuario durante el proceso

1. **Al recibir el archivo**: Confirmar cuántas URLs se detectaron, qué columnas se encontraron, y qué columnas se infirieron
2. **Al elegir el modelo**: Explicar brevemente por qué se eligió ese modelo con 1-2 oraciones
3. **Al terminar**: Presentar métricas de resumen:
   - Total de pares de enlace generados
   - URLs con cobertura completa vs. huérfanas detectadas
   - Distribución por tipo de enlace
   - Top 5 URLs con mayor centralidad (más reciben y envían)

---

## Manejo de casos especiales

### Si el archivo tiene <5 URLs
Advertir que con tan pocas URLs el interlinking es limitado, pero procesar igual. Priorizar bidireccionalidad entre todas.

### Si el archivo tiene >200 URLs
Procesar por bloques temáticos. Primero agrupar por clúster semántico, luego generar el plan por clúster. Mencionar al usuario que para sitios grandes se recomienda herramientas especializadas (DinoRANK, Screaming Frog) para automatización a escala.

### Si no hay títulos ni keywords
Extraer el máximo contexto posible del slug. Indicar al usuario que agregar títulos mejoraría la calidad semántica de los anchor texts. Proceder con lo que hay.

### Si hay URLs de dominio externo mezcladas
Filtrarlas y reportarlas como nota. Solo procesar URLs del mismo dominio.

---

## Checklist de calidad antes de entregar

Antes de generar el archivo final, verificar:

- [ ] Cada URL del input aparece al menos como destino 1 vez (sin huérfanas, o alertadas)
- [ ] Ningún par Origen=Destino (una URL no se enlaza a sí misma)
- [ ] Las 3 anclas por par son semánticamente distintas
- [ ] Ninguna ancla contiene frases genéricas ("haz clic aquí", "leer más", etc.)
- [ ] El flujo de autoridad respeta el modelo elegido (cadena: menor→mayor)
- [ ] La pestaña Alertas está completa
- [ ] El Excel tiene formato visual aplicado (colores de marca)

---

## Referencias técnicas adicionales

Para interlinking avanzado con más de 100 URLs o lógica compleja de silos, leer:
→ `references/modelos-arquitectura.md`
→ `references/anchor-text-avanzado.md`
