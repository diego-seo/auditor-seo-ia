---
name: site-brief-builder
description: Úsalo PRIMERO, antes que cualquier otro skill de SEO, para crear el site-brief.md que leen los demás skills de la cadena (keyword-fanout-map, interlinking-builder, arquitectura-web-seo, keyword-cannibalization-detector). Lo construye rastreando la web del cliente y entrevistando al usuario solo sobre lo que no pudo deducir por su cuenta. Úsalo también cuando pidan actualizar o corregir un brief existente, o cuando otro skill reporte que falta el site-brief.md. Palabras gatillo: "brief del sitio", "site brief", "ficha del cliente", "arrancar proyecto SEO", "onboarding de cliente".
---

# Site Brief Builder

## Para qué sirve

Los skills de la cadena de contenido son genéricos por diseño. Este archivo es lo
que los vuelve tuyos: sin él, adivinan la ubicación, los servicios, el lector y la
voz del cliente, y el resultado sale con la misma cara que cualquier página escrita
por IA que anda dando vueltas por internet.

Este skill le escribe ese archivo al usuario en vez de entregarle un formulario en
blanco. El cliente no debería tener que llenar campos: los llenas tú con lo que
leíste en su web, y solo preguntas lo que de verdad no pudiste averiguar.

## Antes de empezar

No requiere nada obligatorio. El conector de DataForSEO ayuda para extraer mejor el
contenido de las páginas, pero no es imprescindible.

Si ya existe un `site-brief.md` en el proyecto, léelo primero y ofrece actualizarlo
en vez de empezar de cero.

## Proceso

### Paso 1 — Pide la URL y ándate a mirar

Pide solo la URL del sitio. No preguntes nada más todavía.

Luego reúne por tu cuenta todo lo que puedas:
- Trae la home, la página "quiénes somos" / "sobre nosotros", las páginas de
  servicios o productos, y dos o tres de las entradas de blog más recientes.
- Prueba `/sitemap.xml` para inventariar las páginas. Si devuelve HTML en vez de
  XML, anótalo: el sitemap está roto o no existe, y eso ya es un hallazgo que vale
  la pena reportar.
- Si hay conector de DataForSEO, usa la **On-Page API**
  (`on_page/content_parsing` o `on_page/instant_pages`) para una extracción más
  limpia.
- Busca: nombre del negocio, servicios, zonas que cubre, teléfono y dirección,
  certificaciones, premios, autores con nombre propio y schema markup existente.
- Lee el tono: largo de las frases, si hablan en primera persona singular o plural,
  si usan contracciones, muletillas que repiten, palabras que claramente evitan.

**Si el rastreo falla, dilo, no lo disimules.** Muchos sitios modernos son SPA que
no renderizan sin JavaScript, o bloquean el fetch. Si la home vuelve casi vacía o
te llega solo el esqueleto sin texto:
1. Intenta la On-Page API de DataForSEO, que renderiza mejor.
2. Si tampoco carga, díselo al usuario claramente ("no pude leer el contenido de tu
   sitio, probablemente está hecho en un framework que necesita JavaScript") y pasa
   a una entrevista más completa en el Paso 3. Nunca rellenes campos con
   inferencias cuando en realidad no leíste nada: un brief inventado envenena toda
   la cadena que viene después.

### Paso 2 — Redacta el brief con lo que leíste

Llena cada campo que puedas con lo que efectivamente leíste. Escribe el borrador en
`site-brief.md` usando `templates/site-brief.md.template`.

**Marca con `⚠️ verificar` todo campo que hayas inferido.** El usuario tiene que
poder ver de un vistazo qué dedujiste y qué leíste tal cual.

**Nunca inventes:** números que el negocio pueda reclamar, resultados de casos de
éxito, certificaciones, premios, años en el mercado, tamaño del equipo o cantidad
de reseñas. Si no lo leíste en el sitio, deja el campo como `⚠️ FALTA DATO` y
pregúntalo. Esta regla no es negociable: es la raíz de la cadena y un dato falso
aquí se propaga a cada pieza de contenido.

### Paso 3 — Entrevista solo sobre los huecos

Pregunta lo que no pudiste determinar, en tandas de dos o tres preguntas, no un
formulario largo de una sola vez. Prioriza en este orden, porque son los campos que
más cambian el resultado final:

1. **País e idioma para los datos de búsqueda.** Un valor mal puesto aquí devuelve
   volúmenes de búsqueda equivocados en todos los skills siguientes, y sin mensaje
   de error. Captúralos en el formato exacto de DataForSEO (ver la nota de códigos
   más abajo). Si el sitio no deja claro el mercado objetivo, pregunta siempre.
2. **Qué vende el negocio de verdad, en una frase.** Las webs entierran esto.
3. **El lector y qué le da miedo.** Define todo el ángulo del contenido.
4. **Prueba real:** números, resultados, certificaciones que el negocio pueda
   reclamar legítimamente.
5. **Competidores,** tres dominios. Ofrece tus candidatos desde la SERP si el
   usuario no los tiene claros.
6. **Qué decir / qué no decir.** Pregunta directo: "¿hay palabras o frases que
   nunca quieras que usemos?". Esta tabla sola hace más contra el contenido
   genérico que cualquier otra cosa del brief.
7. **Identidad del autor y credenciales,** para las bios de autor y el E-E-A-T.
8. **El CTA y qué pasa después del clic.**

### Paso 4 — Confirma y guarda

Muestra el brief completo. Pídele al usuario que corrija lo marcado con
`⚠️ verificar`. Guarda la versión final como `site-brief.md`.

Luego dile, en estos términos:

> Sube `site-brief.md` al conocimiento de este proyecto para que todos los skills
> lo lean sin que tengas que volver a pegarlo. Un proyecto por sitio web.

## Nota sobre los códigos de país e idioma (DataForSEO)

DataForSEO no entiende "Colombia" ni "Español" escritos en prosa. Usa la
geolocalización de Google Ads: un `location_code` numérico y un `language_code` de
dos letras. Por eso el brief los captura en ese formato, una sola vez por cliente.

**El país e idioma se determinan por proyecto, nunca por defecto.** Este skill sirve
a clientes de cualquier país, así que no trae ningún mercado precargado. Dedúcelos
del sitio (dominio, moneda, teléfono, zonas que menciona) o pregúntalos en el Paso
3, y clávalos en el brief de ese cliente. Mientras no se determinen, van como
`⚠️ FALTA DATO`, igual que cualquier dato que no se debe inventar.

Tabla de referencia rápida para no ir a buscar el número (esto NO es un valor por
defecto, es solo una chuleta):

| Mercado | `location_code` | `language_code` |
|---|---|---|
| Colombia | 2170 | es |
| México | 2484 | es |
| España | 2724 | es |
| Argentina | 2032 | es |
| Chile | 2152 | es |
| Perú | 2604 | es |
| Ecuador | 2218 | es |
| Estados Unidos | 2840 | en (o es para el mercado hispano) |

Si el cliente apunta a un país que no está en la tabla, no adivines el número.
Obtén el código con el endpoint gratuito (`cost: 0`)
`keywords_data/google_ads/locations` filtrando por país, o el
`dataforseo_labs/locations_and_languages`, y déjalo clavado en el brief.

## Reglas

- Un solo archivo, no dos. Primero la mitad de Negocio, luego la de Voz.
- Markdown plano. Sin dashboard HTML en este skill: la salida es un archivo que
  otros skills leen y un humano edita.
- Nunca dejes un campo en blanco en silencio. O un valor real, o `⚠️ verificar`
  para una inferencia, o `⚠️ FALTA DATO` para algo genuinamente desconocido.
- No infles la sección de Voz con adjetivos que no observaste. "Cercano,
  respetuoso, capaz" solo si el texto de verdad se lee así.
- No inventes datos sobre el negocio ni sobre SEO. Si no lo verificaste, dilo.

## Salida

`site-brief.md` en el directorio de trabajo.

Dile al usuario qué sigue:

> Listo el brief. El siguiente paso natural es `keyword-fanout-map`: pásale una
> keyword semilla o solo el tipo de negocio, y él ya lee este brief (país, idioma,
> servicios y competidores) sin que repitas nada. De ahí sale el mapa de keywords
> que alimenta a arquitectura-web-seo y a la auditoría. Si el sitio ya tiene
> contenido publicado, `keyword-cannibalization-detector` también lee este brief
> (dominio, país, idioma) para revisar si tus propias páginas compiten entre sí, y
> `competitor-backlink-gap` usa el dominio y los 3 competidores del brief para sacar
> la lista de sitios que enlazan a tu competencia pero no a ti.
