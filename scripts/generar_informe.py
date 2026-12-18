"""Genera el informe de auditoría en HTML (autónomo, un solo archivo) y, si se pide, en PDF.

Entrada: un JSON con los resultados de la auditoría (formato en Paneles/LEEME.md y
ejemplo en Paneles/ejemplo-informe.json).
Estilos: Paneles/informe.css y las fuentes de Paneles/fuentes/ (se incrustan en el HTML).
PDF: se imprime con Google Chrome en modo sin ventana.

Uso:
  py scripts/generar_informe.py --datos "Proyectos/<dominio>/informe/informe.json" \
      --salida "Proyectos/<dominio>/informe" --pdf

Solo usa la biblioteca estándar de Python.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CSS = RAIZ / "Paneles" / "informe.css"
FUENTES = RAIZ / "Paneles" / "fuentes"   # .ttf/.otf/.woff2 que se incrustan como "Fuente del informe"
MARCA = RAIZ / "Paneles" / "marca"       # marca.json + logos; si no existe, el informe sale neutro
PESOS = {"thin": 100, "extralight": 200, "light": 300, "regular": 400, "medium": 500,
         "semibold": 600, "bold": 700, "extrabold": 800, "black": 900}

ESTADOS = {
    "ok": ("✔", "Correcto"),
    "atencion": ("⚠", "Atención"),
    "critico": ("✖", "Bloqueante"),
    "sin_datos": ("?", "Sin datos"),
}
BLOQUES = ["Acceso", "Money pages", "Enfoque y confianza", "Contenido de apoyo"]


def e(texto) -> str:
    """Escapa texto para HTML."""
    return html.escape("" if texto is None else str(texto))


def estado_html(estado: str | None, texto: str | None = None) -> str:
    clave = estado if estado in ESTADOS else "sin_datos"
    icono, etiqueta = ESTADOS[clave]
    return f'<span class="estado {clave}"><span aria-hidden="true">{icono}</span>{e(texto or etiqueta)}</span>'


def enlace(url: str) -> str:
    u = e(url)
    if url.startswith(("http://", "https://")):
        return f'<a href="{u}">{u}</a>'
    return u


def imagen_incrustada(ruta: str, base: Path) -> str:
    """Incrusta una imagen local en base64 para que el HTML sea un solo archivo."""
    p = (base / ruta) if not Path(ruta).is_absolute() else Path(ruta)
    if not p.exists():
        return f'<p class="evidencia">[Imagen no encontrada: {e(ruta)}]</p>'
    tipo = mimetypes.guess_type(p.name)[0] or "image/png"
    datos = base64.b64encode(p.read_bytes()).decode("ascii")
    return f'<img class="captura" src="data:{tipo};base64,{datos}" alt="{e(p.stem)}">'



def css_fuentes() -> str:
    """Incrusta en base64 las fuentes de Paneles/fuentes/. El peso se deduce del nombre del archivo
    (…-Regular, …-SemiBold, …-Bold). Si la carpeta está vacía, el informe usa la letra del sistema."""
    import base64
    formatos = {".ttf": "truetype", ".otf": "opentype", ".woff2": "woff2", ".woff": "woff"}
    reglas = []
    if FUENTES.is_dir():
        for f in sorted(FUENTES.iterdir()):
            if f.suffix.lower() not in formatos:
                continue
            nombre = f.stem.lower().replace("-", "").replace("_", "")
            peso = next((v for k, v in sorted(PESOS.items(), key=lambda x: -len(x[0])) if nombre.endswith(k)), 400)
            estilo = "italic" if "italic" in nombre else "normal"
            datos = base64.b64encode(f.read_bytes()).decode("ascii")
            reglas.append(f'@font-face{{font-family:"Fuente del informe";font-weight:{peso};font-style:{estilo};'
                          f'src:url(data:font/{f.suffix[1:].lower()};base64,{datos}) format("{formatos[f.suffix.lower()]}");}}')
    return "".join(reglas)


def tabla(t: dict) -> str:
    columnas = t.get("columnas", [])
    numericas = set(t.get("columnas_numericas", []))
    filas = t.get("filas", [])
    # Las tablas cortas no se parten entre páginas; en las largas, el título y la cabecera
    # se repiten solos si caen al pie, así que también se mantienen juntas hasta 6 filas; las largas pueden continuar en la página siguiente.
    partes = ['<table class="corta">' if len(filas) <= 6 else "<table>"]
    if t.get("titulo"):
        partes.append(f"<caption>{e(t['titulo'])}</caption>")
    partes.append("<thead><tr>" + "".join(
        f'<th class="num">{e(c)}</th>' if c in numericas else f"<th>{e(c)}</th>" for c in columnas
    ) + "</tr></thead><tbody>")
    for fila in filas:
        celdas = []
        for i, valor in enumerate(fila):
            col = columnas[i] if i < len(columnas) else ""
            if isinstance(valor, dict) and "estado" in valor:
                celdas.append(f"<td>{estado_html(valor['estado'], valor.get('texto'))}</td>")
            elif col in numericas:
                celdas.append(f'<td class="num">{e(valor)}</td>')
            elif isinstance(valor, str) and valor.startswith(("http://", "https://")):
                celdas.append(f"<td>{enlace(valor)}</td>")
            else:
                celdas.append(f"<td>{e(valor)}</td>")
        partes.append("<tr>" + "".join(celdas) + "</tr>")
    partes.append("</tbody></table>")
    if t.get("nota"):
        partes.append(f'<p class="evidencia">{e(t["nota"])}</p>')
    return "".join(partes)


def barra(valor: float | None) -> str:
    if valor is None:
        return '<span class="secundario pequeno">sin datos</span>'
    pct = max(0.0, min(1.0, float(valor))) * 100
    clase = "barra cero" if pct == 0 else "barra"
    return (f'<div class="{clase}" title="{pct:.0f}% de las corridas">'
            f'<div class="pista"><div class="relleno" style="width:{pct:.1f}%"></div></div>'
            f'<span class="cifra">{pct:.0f}%</span></div>')


# --------------------------------------------------------------------------
# Secciones
# --------------------------------------------------------------------------
def cargar_marca(carpeta: Path | None) -> dict | None:
    """Lee <carpeta>/marca.json si existe. Sin marca, el informe sale neutro."""
    if not carpeta:
        return None
    ruta = carpeta / "marca.json"
    if not ruta.exists():
        return None
    marca = json.loads(ruta.read_text(encoding="utf-8"))
    marca["_base"] = carpeta
    return marca


def logo_marca(marca: dict, clave: str, clase: str) -> str:
    archivo = marca.get(clave)
    if not archivo:
        return ""
    p = marca["_base"] / archivo
    if not p.exists():
        print(f"Aviso: no encuentro el logo {p}")
        return ""
    tipo = mimetypes.guess_type(p.name)[0] or "image/png"
    datos = base64.b64encode(p.read_bytes()).decode("ascii")
    return f'<img class="{clase}" src="data:{tipo};base64,{datos}" alt="{e(marca.get("nombre", ""))}">'


def css_marca(marca: dict | None) -> str:
    if not marca:
        return ""
    fondo = marca.get("portada_fondo", "#191919")
    texto = marca.get("portada_texto", "#ffffff")
    acento = marca.get("acento", texto)
    # La portada con marca ocupa la primera hoja entera del PDF, sin márgenes.
    return (f":root{{--marca-fondo:{fondo};--marca-texto:{texto};--marca-acento:{acento};}}"
            "@page :first{margin:0;}")


def seccion_portada_marca(meta: dict, marca: dict) -> str:
    filas = [
        ("Sitio", meta.get("dominio")),
        ("Cliente", meta.get("cliente")),
        ("Mercado", meta.get("mercado")),
        ("Fecha", meta.get("fecha")),
        ("Elaborado por", meta.get("auditor") or marca.get("autor") or marca.get("nombre")),
    ]
    dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in filas if v)
    contacto = " · ".join(e(c) for c in marca.get("contacto", []))
    return (f'<header class="portada-marca">'
            f'{logo_marca(marca, "simbolo_fondo", "simbolo-fondo")}'
            f'<div class="marca-arriba">{logo_marca(marca, "logo_portada", "logo-portada")}</div>'
            f'<div class="marca-titulo"><div class="etiqueta">Auditoría SEO y de visibilidad en IA</div>'
            f'<h1>{e(meta.get("titulo") or meta.get("dominio") or "Informe de auditoría")}</h1>'
            f'<dl>{dl}</dl></div>'
            f'<div class="marca-contacto">{contacto}</div></header>')


def bloque_autor(marca: dict | None) -> str:
    if not marca:
        return ""
    contacto = "".join(f"<span>{e(c)}</span>" for c in marca.get("contacto", []))
    return (f'<div class="autor-marca">{logo_marca(marca, "logo_pie", "logo-pie")}'
            f'<div class="autor-datos"><strong>{e(marca.get("autor") or marca.get("nombre", ""))}</strong>'
            f'{contacto}</div></div>')


def seccion_portada(meta: dict) -> str:
    filas = [
        ("Sitio", meta.get("dominio")),
        ("Cliente", meta.get("cliente")),
        ("Mercado", meta.get("mercado")),
        ("Fecha de la auditoría", meta.get("fecha")),
        ("Elaborado por", meta.get("auditor")),
    ]
    dl = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in filas if v)
    return (f'<header class="portada"><div class="etiqueta">Auditoría SEO y de visibilidad en IA</div>'
            f'<h1>{e(meta.get("titulo") or meta.get("dominio") or "Informe de auditoría")}</h1>'
            f"<dl>{dl}</dl></header>")


def seccion_resumen(r: dict) -> str:
    if not r:
        return ""
    partes = ['<section><h2>Resumen ejecutivo</h2>']
    for parrafo in r.get("texto", []) if isinstance(r.get("texto"), list) else [r.get("texto", "")]:
        if parrafo:
            partes.append(f"<p>{e(parrafo)}</p>")
    if r.get("kpis"):
        partes.append('<div class="kpis">')
        for k in r["kpis"]:
            clase = k.get("estado", "sin_datos")
            # Cabecera: etiqueta corta + estado. Cuerpo: una cifra grande o varias pequeñas
            # ("partes": [{"etiqueta", "valor"}]). Pie: detalle opcional en gris.
            if k.get("partes"):
                cuerpo = '<div class="valores">' + "".join(
                    f'<div><span class="valor">{e(pt.get("valor"))}</span>'
                    f'<span class="sub">{e(pt.get("etiqueta"))}</span></div>' for pt in k["partes"]) + "</div>"
            else:
                cuerpo = f'<span class="valor">{e(k.get("valor"))}</span>'
            detalle = f'<span class="detalle">{e(k["detalle"])}</span>' if k.get("detalle") else ""
            partes.append(f'<div class="kpi {e(clase)}"><div class="kpi-cabecera">'
                          f'<span class="etiqueta">{e(k.get("etiqueta"))}</span>'
                          f'{estado_html(clase, k.get("estado_texto"))}</div>{cuerpo}{detalle}</div>')
        partes.append("</div>")
    if r.get("acciones_top"):
        partes.append('<div class="junto"><h3>Las acciones más importantes</h3><ol>')
        partes.extend(f"<li>{e(a)}</li>" for a in r["acciones_top"])
        partes.append("</ol></div>")
    partes.append("</section>")
    return "".join(partes)


def seccion_plan(plan: list) -> str:
    if not plan:
        return ""
    orden = {b: i for i, b in enumerate(BLOQUES)}
    plan = sorted(plan, key=lambda b: orden.get(b.get("bloque"), 99))
    partes = ['<section>']
    # El título de la sección y el de cada bloque van en un grupo "junto" con su primera acción,
    # para que al imprimir no queden solos al pie de una página.
    intro = ('<h2>Plan de mejoras priorizado</h2>'
             '<p class="secundario">Se ejecuta de arriba abajo: primero que Google y la IA puedan llegar a las '
             'páginas, después las money pages, luego enfoque y confianza y, al final, el contenido de apoyo.</p>')
    for i, bloque in enumerate(plan, 1):
        partes.append('<div class="bloque"><div class="junto">' + (intro if i == 1 else "")
                      + f'<div class="bloque-titulo"><span class="num">{i}</span>'
                      f'<h3>{e(bloque.get("bloque"))}</h3></div>')
        if bloque.get("descripcion"):
            partes.append(f'<p class="secundario">{e(bloque["descripcion"])}</p>')
        acciones = bloque.get("acciones", [])
        if not acciones:
            partes.append('<p class="secundario pequeno">Sin acciones en este bloque.</p></div>')
        for n_accion, a in enumerate(acciones):
            clase = a.get("estado", "atencion")
            donde = a.get("donde") or []
            lista = ("<ul>" + "".join(f"<li>{enlace(u)}</li>" for u in donde) + "</ul>") if donde else ""
            meta = []
            if a.get("quien"):
                meta.append(f"<span><b>Quién:</b> {e(a['quien'])}</span>")
            if a.get("esfuerzo"):
                meta.append(f"<span><b>Esfuerzo:</b> {e(a['esfuerzo'])}</span>")
            partes.append(
                f'<div class="accion {e(clase)}"><div class="que">{e(a.get("que"))}</div>'
                + (f"<div>{e(a['por_que'])}</div>" if a.get("por_que") else "")
                + lista
                + (f'<div class="evidencia"><b>Evidencia:</b> {e(a["evidencia"])}</div>' if a.get("evidencia") else "")
                + f'<div class="meta">{estado_html(clase)}{"".join(meta)}</div></div>'
                + ("</div>" if n_accion == 0 else ""))   # cierra el grupo "junto"
        partes.append("</div>")
    partes.append("</section>")
    return "".join(partes)


def seccion_visibilidad(v: dict) -> str:
    if not v:
        return ""
    motores = v.get("motores", ["ChatGPT", "Claude", "Gemini"])
    partes = ['<section class="salto"><h2>Visibilidad en IA</h2>']
    if v.get("nota"):
        partes.append(f'<p class="secundario">{e(v["nota"])}</p>')

    if v.get("prompts"):
        partes.append(f'<h3>Tasa de mención por prompt</h3><p class="secundario pequeno">Porcentaje de las '
                      f'{e(v.get("corridas", "N"))} corridas de cada prompt en que la IA nombra la marca. '
                      'El valor está en el desglose: dónde aparece y dónde no.</p>')
        partes.append("<table><thead><tr><th>Prompt</th>" +
                      "".join(f"<th>{e(m)}</th>" for m in motores) + "</tr></thead><tbody>")
        for p in v["prompts"]:
            tasas = p.get("tasas", {})
            partes.append(f"<tr><td>{e(p.get('prompt'))}</td>" +
                          "".join(f"<td>{barra(tasas.get(m))}</td>" for m in motores) + "</tr>")
        if v.get("totales"):
            partes.append("<tr><td><b>Media</b></td>" +
                          "".join(f"<td>{barra(v['totales'].get(m))}</td>" for m in motores) + "</tr>")
        partes.append("</tbody></table>")

    if v.get("memoria"):
        partes.append('<h3>¿La IA conoce la marca de memoria?</h3>'
                      '<p class="secundario pequeno">Preguntando al modelo sin búsqueda web.</p>'
                      '<div class="leyenda"><span><i style="background:var(--ok)"></i>La reconoce bien</span>'
                      '<span><i style="background:var(--atencion)"></i>La confunde</span>'
                      '<span><i style="background:var(--critico)"></i>No la identifica</span></div>'
                      '<table><thead><tr><th>Modelo</th><th style="width:45%">Reparto</th>'
                      '<th class="num">Reconoce</th><th class="num">Confunde</th><th class="num">No identifica</th>'
                      '</tr></thead><tbody>')
        for modelo, m in v["memoria"].items():
            r, c, n = (int(m.get(k, 0)) for k in ("reconoce", "confunde", "no_identifica"))
            total = max(r + c + n, 1)
            segs = "".join(f'<span class="{cl}" style="width:{x / total * 100:.1f}%" title="{x} de {total}"></span>'
                           for cl, x in (("s-ok", r), ("s-atencion", c), ("s-critico", n)) if x)
            partes.append(f"<tr><td>{e(modelo)}</td><td><div class='apilada'>{segs}</div></td>"
                          f'<td class="num">{r}</td><td class="num">{c}</td><td class="num">{n}</td></tr>')
        partes.append("</tbody></table>")

    for t in v.get("tablas", []):
        partes.append(tabla(t))
    partes.append("</section>")
    return "".join(partes)


def seccion_fases(fases: list, base: Path) -> str:
    if not fases:
        return ""
    partes = ['<section class="salto"><h2>Detalle por fase</h2>']
    for f in fases:
        partes.append(f'<div class="tarjeta"><div class="fase-cabecera"><h3>{e(f.get("numero", ""))}. '
                      f'{e(f.get("titulo"))}</h3>{estado_html(f.get("veredicto"))}</div>')
        if f.get("resumen"):
            partes.append(f"<p>{e(f['resumen'])}</p>")
        for h in f.get("hallazgos", []):
            urls = h.get("urls") or []
            partes.append(
                f'<div class="hallazgo"><div class="titulo">{estado_html(h.get("estado"))}{e(h.get("titulo"))}</div>'
                + (f"<p>{e(h['detalle'])}</p>" if h.get("detalle") else "")
                + (("<ul class='pequeno'>" + "".join(f"<li>{enlace(u)}</li>" for u in urls) + "</ul>") if urls else "")
                + (f'<div class="evidencia"><b>Evidencia:</b> {e(h["evidencia"])}</div>' if h.get("evidencia") else "")
                + "".join(imagen_incrustada(img, base) for img in h.get("imagenes", []))
                + "</div>")
        for t in f.get("tablas", []):
            partes.append(tabla(t))
        partes.append("</div>")
    partes.append("</section>")
    return "".join(partes)


def seccion_sin_datos(items: list) -> str:
    if not items:
        return ""
    filas = [[i.get("que"), i.get("por_que"), i.get("acceso_necesario")] for i in items]
    return ('<section><h2>Lo que no se pudo comprobar</h2><p class="secundario">Estos puntos no se dan por buenos: '
            'faltó un acceso o un dato. Con el acceso indicado se pueden revisar.</p>'
            + tabla({"columnas": ["Qué", "Por qué", "Qué haría falta"], "filas": filas}) + "</section>")


def seccion_anexo(anexo: list) -> str:
    if not anexo:
        return ""
    partes = ['<section class="salto"><h2>Anexo</h2><p class="secundario">Detalles no prioritarios: no impiden que '
              'las páginas importantes sean encontradas, leídas o entendidas.</p>']
    for item in anexo:
        if "columnas" in item:
            partes.append(tabla(item))
        else:
            partes.append(f"<h3>{e(item.get('titulo'))}</h3><p>{e(item.get('texto'))}</p>")
    partes.append("</section>")
    return "".join(partes)


def construir_html(datos: dict, base: Path, marca: dict | None = None) -> str:
    meta = datos.get("meta", {})
    css = CSS.read_text(encoding="utf-8") if CSS.exists() else ""
    cuerpo = "".join([
        seccion_portada_marca(meta, marca) if marca else seccion_portada(meta),
        seccion_resumen(datos.get("resumen", {})),
        seccion_plan(datos.get("plan", [])),
        seccion_visibilidad(datos.get("visibilidad_ia", {})),
        seccion_fases(datos.get("fases", []), base),
        seccion_sin_datos(datos.get("sin_datos", [])),
        seccion_anexo(datos.get("anexo", [])),
    ])
    pie = (f'<footer class="pie">Informe generado el {e(meta.get("fecha") or date.today().isoformat())}. '
           'Los datos de terceros (DataForSEO, Search Console, Bing, respuestas de IA) reflejan el momento de la '
           'auditoría. Las respuestas de IA varían entre corridas: se miden frecuencias, no posiciones fijas.'
           f'{bloque_autor(marca)}</footer>')
    titulo = f"Auditoría SEO e IA — {meta.get('dominio', '')}"
    clase = ' class="con-marca"' if marca else ""
    return (f'<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{e(titulo)}</title><style>{css_fuentes()}{css}{css_marca(marca)}</style></head>"
            f'<body{clase}><main class="documento">{cuerpo}{pie}</main></body></html>')


# --------------------------------------------------------------------------
# PDF con Chrome
# --------------------------------------------------------------------------
def buscar_chrome() -> str | None:
    candidatos = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in candidatos:
        if c and Path(c).exists():
            return c
    for nombre in ("chrome", "google-chrome", "chromium", "msedge"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return None


def exportar_pdf(html_path: Path, pdf_path: Path) -> bool:
    chrome = buscar_chrome()
    if not chrome:
        print("No encontré Google Chrome para generar el PDF. Abre el HTML en Chrome y usa Imprimir → Guardar como PDF.")
        return False
    if pdf_path.exists():
        pdf_path.unlink()
    with tempfile.TemporaryDirectory() as perfil:
        # Perfil temporal: no interfiere con el Chrome personal del usuario si está abierto.
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--no-first-run",
               f"--user-data-dir={perfil}", f"--print-to-pdf={pdf_path.resolve()}", html_path.resolve().as_uri()]
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        except (subprocess.SubprocessError, OSError) as ex:
            print(f"Chrome no pudo generar el PDF ({ex}). Abre el HTML en Chrome y usa Imprimir → Guardar como PDF.")
            return False
    if not pdf_path.exists():
        print("Chrome terminó pero no creó el PDF. Abre el HTML en Chrome y usa Imprimir → Guardar como PDF.")
        return False
    return True


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Genera el informe de auditoría en HTML y PDF.")
    ap.add_argument("--datos", required=True, help="JSON con los resultados de la auditoría")
    ap.add_argument("--salida", required=True, help="Carpeta de salida")
    ap.add_argument("--nombre", default="informe", help="Nombre base de los archivos (sin extensión)")
    ap.add_argument("--pdf", action="store_true", help="Generar también el PDF con Chrome")
    ap.add_argument("--marca", help="Carpeta con marca.json y logos (por defecto Paneles/marca, si existe)")
    ap.add_argument("--sin-marca", action="store_true", help="Informe neutro aunque haya marca configurada")
    args = ap.parse_args()

    ruta_datos = Path(args.datos)
    datos = json.loads(ruta_datos.read_text(encoding="utf-8"))
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    marca = None if args.sin_marca else cargar_marca(Path(args.marca) if args.marca else MARCA)
    if marca:
        print(f"Marca: {marca.get('nombre', '(sin nombre)')}")
    html_path = salida / f"{args.nombre}.html"
    html_path.write_text(construir_html(datos, ruta_datos.parent, marca), encoding="utf-8")
    print(f"HTML: {html_path}")
    if args.pdf:
        pdf_path = salida / f"{args.nombre}.pdf"
        if exportar_pdf(html_path, pdf_path):
            print(f"PDF:  {pdf_path}")


if __name__ == "__main__":
    main()
