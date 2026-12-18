# Modelos de Arquitectura de Interlinking

## Hub-and-Spoke (Clústers Temáticos)

### Cuándo usarlo
- Blogs con artículos relacionados por tema
- Sitios de contenido con páginas pilar bien definidas
- Proyectos donde la autoridad temática es el objetivo principal

### Estructura
```
[PÁGINA PILAR] ←→ [Artículo Apoyo 1]
     ↕         ←→ [Artículo Apoyo 2]
     ↕         ←→ [Artículo Apoyo 3]
     ↕         ←→ [Artículo Apoyo 4]
```

### Reglas
- La pilar enlaza HACIA todos sus artículos de apoyo
- Cada artículo de apoyo enlaza DE VUELTA a la pilar (bidireccional obligatorio)
- Los artículos de apoyo pueden enlazarse entre sí si son muy relacionados
- La pilar NO enlaza a pilares de otros temas (eso rompe el silo)

### Ejemplo de identificación de pilar
Una página es "pilar" cuando:
- Su título es genérico y amplio: "Guía completa de SEO", "Todo sobre marketing digital"
- Su URL es corta: `/seo/`, `/marketing/`, `/enlazado-interno/`
- Cubre un tema de forma exhaustiva (>2000 palabras generalmente)

---

## Modelo SILO (Estructura Piramidal)

### Cuándo usarlo
- E-commerce con categorías y subcategorías
- Portales con secciones claramente separadas
- Sitios con múltiples temas que NO deben mezclarse

### Estructura
```
            [HOME]
           /      \
    [SILO A]      [SILO B]
    /     \       /     \
[Sub A1] [Sub A2] [Sub B1] [Sub B2]
   |         |       |         |
[Art A1a] [Art A2a] [Art B1a] [Art B2a]
```

### Regla de oro del SILO
**NUNCA** cruzar enlaces entre silos distintos. Sub A1 NO puede enlazar a Sub B1.
El cruce de silos diluye la relevancia temática y puede causar canibalización.

### Identificación automática de silos
Inferir silos desde la estructura de URLs:
- `/categoria-a/` → Silo A
- `/categoria-a/subcategoria-1/` → Sub-silo A1
- `/categoria-b/` → Silo B (no puede recibir enlaces de Silo A)

---

## Interlinking en Cadena

### Cuándo usarlo
- Webs pequeñas (<30 URLs)
- Proyectos monotemáticos o de nicho
- Sitios de afiliación (TSA)
- Cuando el objetivo es posicionar 1-3 keywords muy competitivas

### Estructura
```
[Long-tail 1] → [Long-tail 2] → [Mid-tail] → [HEAD/Pilar]
  50 búsq.        200 búsq.      800 búsq.    5000 búsq.
```

### Regla de oro de la cadena
Los enlaces siempre van de MENOR volumen → MAYOR volumen.
NUNCA enlazar desde una URL de alto volumen hacia una de bajo volumen (desperdicia autoridad).

### Cómo ordenar las URLs para la cadena
1. Ordenar por volumen de búsqueda de su keyword principal (de menor a mayor)
2. Verificar que haya relevancia temática entre URLs consecutivas
3. Si hay una brecha temática, crear un nuevo inicio de cadena

---

## Modelo Vertizontal (Híbrido Recomendado)

### Cuándo usarlo
- Sitios medianos-grandes (>30 URLs)
- Múltiples temas con jerarquía clara
- Cuando se quiere lo mejor del SILO + la cadena

### Concepto
Organizar verticalmente (SILO: por temas, sin cruzarlos) + aplicar cadena horizontalmente dentro de cada silo.

### Estructura
```
            [HOME]
           /      \
    [SILO A]      [SILO B]
    (aislado)     (aislado)
    
Dentro de SILO A:
[Long-tail A] → [Mid-tail A] → [Pilar A]
                                  ↑↓ (bidireccional con artículos de apoyo)
```

### Implementación paso a paso
1. Identificar todos los silos (clusters temáticos)
2. Asignar cada URL a su silo correspondiente
3. Dentro de cada silo, ordenar URLs por volumen (para la cadena)
4. Generar enlaces respetando las fronteras del silo
5. Asegurar bidireccionalidad en pares pilar↔apoyo

---

## Matriz de decisión rápida

| Situación | Modelo recomendado |
|-----------|-------------------|
| <20 URLs, 1 tema | Cadena simple |
| <20 URLs, varios temas | Hub-and-Spoke por tema |
| 20-50 URLs, blog | Hub-and-Spoke |
| 20-50 URLs, e-commerce | SILO |
| >50 URLs, contenido mixto | Vertizontal |
| >50 URLs, e-commerce grande | SILO estricto |
| Blog + tienda integrados | Vertizontal con silos separados |
