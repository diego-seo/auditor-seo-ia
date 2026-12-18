# Anchor Text Avanzado: Guía de Generación Semántica

## Los 3 tipos de ancla obligatorios por par

### Ancla 1 — Coincidencia exacta/parcial alta
- Contiene la keyword principal de la URL destino
- Puede tener 1-2 palabras adicionales de contexto
- Uso máximo: 5-10% del total de enlaces a esa URL
- Ejemplo para `/seo/linkbuilding/`: `link building SEO`, `estrategia de link building`

### Ancla 2 — Semántica / LSI (Latent Semantic Indexing)
- Sinónimo o término del mismo campo semántico
- Misma intención, diferente vocabulario
- Uso ideal: 25-35%
- Ejemplo para `/seo/linkbuilding/`: `construcción de enlaces externos`, `adquisición de backlinks`

### Ancla 3 — Long-tail descriptivo
- Frase completa que describe el contenido + resuelve una intención
- Debe poder insertarse en un párrafo sin forzar la redacción
- Uso ideal: 55-70%
- Ejemplo para `/seo/linkbuilding/`: `cómo conseguir enlaces externos de calidad para posicionar`, `guía para construir un perfil de backlinks natural`

---

## Proceso de inferencia de anchor texts desde el slug

Si no hay título ni keyword explícita, extraer del slug:

```
URL: /blog/como-optimizar-ficha-google-my-business/

Paso 1 - Extraer slug: "como-optimizar-ficha-google-my-business"
Paso 2 - Separar palabras: ["como", "optimizar", "ficha", "google", "my", "business"]
Paso 3 - Eliminar stopwords: ["optimizar", "ficha", "google", "my", "business"]
Paso 4 - Identificar entidades: "Google My Business", "ficha de negocio"
Paso 5 - Generar anclas:
  Ancla 1 (exacta): "optimizar Google My Business"
  Ancla 2 (semántica): "ficha de negocio en Google"
  Ancla 3 (long-tail): "cómo mejorar tu perfil de Google My Business para aparecer en maps"
```

---

## Palabras prohibidas en anchor texts

Estas palabras/frases NUNCA deben aparecer como anchor text:

```
Lista negra de anclas genéricas:
- "haz clic aquí"
- "clic aquí"  
- "haga clic"
- "leer más"
- "ver más"
- "más información"
- "aquí"
- "este artículo"
- "este post"
- "enlace"
- "link"
- "visita"
- "visitar"
- "sitio web"
- "página web"
- "ir a"
```

---

## Diversidad semántica entre las 3 anclas

Para verificar que las 3 anclas son realmente distintas, comprobar que:
1. No comparten más del 40% de las palabras entre sí
2. Cada una tiene al menos 1 palabra única que no aparece en las otras dos
3. La longitud varía: Ancla 1 (2-4 palabras), Ancla 2 (3-5 palabras), Ancla 3 (6-12 palabras)

**MAL EJEMPLO (anclas demasiado similares):**
- Ancla 1: `SEO on-page`
- Ancla 2: `optimización SEO on-page`
- Ancla 3: `guía de SEO on-page completa`
→ Las tres giran alrededor de exactamente las mismas palabras.

**BUEN EJEMPLO (anclas verdaderamente diversas):**
- Ancla 1: `SEO on-page`
- Ancla 2: `optimización técnica de contenido`
- Ancla 3: `cómo mejorar los elementos de tu página para posicionar mejor en Google`

---

## El vecindario del enlace (Link Neighborhood)

Google no solo evalúa el anchor text sino las 50-100 palabras que lo rodean.

**Implicación práctica para el plan:** En la columna `donde_insertar`, dar contexto sobre qué tipo de párrafo es ideal para insertar ese enlace.

Tipos de párrafo según posición:
- **Intro (primeras 25% del artículo)**: Mayor valor SEO. Reservar para los enlaces más importantes (Ancla 1 exacta o Ancla 2 semántica)
- **Cuerpo (25%-75%)**: Zona ideal para Long-tail y semántica. El lector está en modo "lectura profunda"
- **Conclusión (75%-100%)**: Enlace de retención. Invitar al usuario a continuar leyendo. Ancla 3 long-tail funciona bien aquí

---

## Distribución recomendada de anchor text por URL destino

Para una URL que recibe 10 enlaces internos en el plan:

| Tipo | Cantidad | % |
|------|----------|---|
| Exacta (Ancla 1) | 1 | ~10% |
| Semántica (Ancla 2) | 3 | ~30% |
| Long-tail (Ancla 3) | 6 | ~60% |

Si una URL recibe menos de 5 enlaces, priorizar: 1 exacta + 1 semántica + resto long-tail.

---

## Casos especiales de anchor text

### URLs de producto (e-commerce)
- Ancla 1: nombre exacto del producto
- Ancla 2: categoría + característica principal
- Ancla 3: beneficio principal + contexto de uso

### URLs de servicio/landing
- Ancla 1: nombre del servicio + ciudad/contexto
- Ancla 2: problema que resuelve el servicio
- Ancla 3: frase de intención comercial ("contratar X", "precio de X", "empresa de X en Y")

### URLs de categoría
- Ancla 1: nombre de la categoría
- Ancla 2: lo que contiene la categoría
- Ancla 3: frase de navegación natural ("ver todos los X", "explorar nuestra colección de X")

### URLs de artículo/post
- Ancla 1: keyword principal del artículo
- Ancla 2: sinónimo del tema o enfoque alternativo
- Ancla 3: promesa del artículo (qué aprenderá el usuario)
