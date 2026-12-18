# Fase 3 — Salud: ¿lo que encuentran los bots funciona?

Es la parte de **leer**, y donde más tiempo se pierde en cosas que no mueven la aguja. Cualquier herramienta devuelve cientos de "errores" (H1 faltantes, títulos largos, pocas palabras, 404 por todas partes). La mayoría no tiene consecuencias reales.

## La única prueba que vale

Para cada problema: **¿impide que una página importante sea encontrada, leída o entendida?**

"Importante" = las money pages, más cualquier página que ya traiga tráfico, enlaces o citas de IA. Si lo impide, se corrige. Si no, puede esperar o ignorarse. **No llenes el informe con avisos de herramientas.**

## Lo que NO pasa el filtro (no lo pongas en el plan)

- **404 en general.** Google: no hay penalización ni "cárcel" por tener 404, ni afecta a las demás páginas sanas. Si la página muerta tiene un reemplazo real, se redirige ahí. Si no, se deja en 404 con una página de error útil (enlaces a las secciones principales, buscador, mensaje que no sea un callejón sin salida). **No redirigir todo a la home**: según Google eso solo confunde.
- **Número de palabras.** Google no tiene un conteo preferido.
- **Longitud del título.** No hay límite oficial.
- **H1.** Un sitio puede funcionar bien sin H1 o con cinco (lo cual no significa recomendarlo).

## Lo que SÍ pasa el filtro

1. **Errores de servidor: 5xx y 429.** El sitio está roto o sobrecargado, y Google reduce el ritmo de rastreo cuando los detecta.
2. **Páginas huérfanas.** Una money page (o página importante) a la que no enlaza ninguna otra del sitio es difícil de encontrar, y el propio sitio está diciendo que no importa.
3. **Bucles y cadenas de redirección.** Una página que se redirige a sí misma o dos que se redirigen entre sí. Es el más traicionero: no se ve desde el menú y suele estar en páginas secundarias (integraciones, landings antiguas). Peor si esas URLs siguen en el sitemap. Corregirlo suele llevar minutos al desarrollador.
4. **Problemas que afectan a una money page concreta:** `noindex` accidental, canonical a otra URL, contenido que no carga, Core Web Vitals muy malos en móvil que hacen la página inutilizable.

## Herramientas

- **DataForSEO OnPage API:** rastreo del sitio. Endpoints útiles: `summary`, `pages`, **`redirect_chains`** (detecta todos los bucles en una pasada), **`non_indexable`**, `links` (para huérfanas: páginas sin enlaces internos entrantes), `duplicate_tags` y `duplicate_content` solo si afectan a money pages.
- **Chrome DevTools:** en las money pages, `lighthouse_audit` (SEO, accesibilidad, buenas prácticas; **no incluye rendimiento**) y `performance_start_trace` para Core Web Vitals en móvil y escritorio (incluye datos reales de usuarios de Chrome cuando existen). Revisa también la consola y las peticiones fallidas si el contenido no aparece.

## Resultado de la fase

Una lista **corta**: cada problema con las URLs afectadas, por qué impide encontrar/leer/entender, y la corrección. El resto de avisos, si se quiere, en un anexo del informe con la etiqueta "no prioritario".
