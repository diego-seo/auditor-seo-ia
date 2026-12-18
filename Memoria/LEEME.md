# Memoria del agente

Es el cuaderno del agente: lo que va aprendiendo de una auditoría a otra. **Empieza vacío** y se llena en tu equipo; su contenido no se sube a GitHub (está en `.gitignore`).

El agente crea estos tres archivos la primera vez que los necesita:

| Archivo | Qué guarda |
|---|---|
| `aprendizajes.md` | Lo que funciona mejor: criterios, atajos, patrones que se repiten en los sitios |
| `errores.md` | Errores cometidos y cómo evitarlos |
| `apis.md` | Particularidades de las API: parámetros, límites, formatos, costes reales observados |

## Formato de cada entrada

**aprendizajes.md**
```
## AAAA-MM-DD — Título corto
- Qué aprendí:
- Cuándo aplicarlo:
```

**errores.md**
```
## AAAA-MM-DD — Título corto
- Qué pasó:
- Por qué:
- Cómo evitarlo:
```

**apis.md**
```
## Herramienta — endpoint o función
- AAAA-MM-DD:
```

Nunca se guardan aquí datos de clientes (van en su carpeta de `Proyectos/`) ni claves.
