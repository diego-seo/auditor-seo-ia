"""Compara el HTML inicial de una página con el HTML renderizado (después de JavaScript).

Google indexa en dos pasos: primero lee el HTML que entrega el servidor y, más tarde,
renderiza la página con JavaScript. Los bots de IA (salvo Gemini) casi nunca renderizan.
Este script responde: ¿lo importante para Google está ya en el HTML inicial, o solo aparece
cuando se ejecuta JavaScript? ¿Y JavaScript cambia alguna señal (canonical, robots, title)?

Uso:
  py scripts/comparar_render.py --url https://dominio.com/pagina --salida "Proyectos/<dominio>/datos/render"
  py scripts/comparar_render.py --urls urls.txt --salida ...
  py scripts/comparar_render.py --url ... --html-inicial inicial.html --html-renderizado render.html --salida ...

Sin --html-renderizado, renderiza con Chrome sin interfaz (--dump-dom) y con el user agent
de Googlebot para móviles. Solo lee: hace peticiones GET normales, igual que un visitante.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

try:
    import requests
except ImportError:  # pragma: no cover
    sys.exit("Falta la librería requests. Instálala con: py -m pip install requests")

UA_GOOGLEBOT = (
    "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 "
    "(compatible; Googlebot/2.1; +http://www.google.com/bot.html)"
)
UA_NAVEGADOR = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
RUTAS_CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
]
SIN_TEXTO = {"script", "style", "noscript", "template", "svg", "head"}


class Extractor(HTMLParser):
    """Saca de un HTML las señales que usa Google, sin dependencias externas."""

    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.title = None
        self.meta_desc = None
        self.robots = []
        self.canonical = []
        self.hreflang = []
        self.h1 = []
        self.h2 = 0
        self.enlaces = set()
        self.enlaces_sin_href = 0
        self.jsonld = []
        self.palabras = 0
        self.imgs = 0
        self.imgs_sin_alt = 0
        self._pila = []
        self._en_title = False
        self._en_h1 = False
        self._buf_h1 = []
        self._en_jsonld = False
        self._buf_jsonld = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag not in ("meta", "link", "img", "br", "hr", "input", "source"):
            self._pila.append(tag)
        if tag == "title" and self.title is None:
            self._en_title = True
            self.title = ""
        elif tag == "meta":
            nombre = a.get("name", "").lower()
            if nombre == "description" and self.meta_desc is None:
                self.meta_desc = a.get("content", "").strip()
            elif nombre in ("robots", "googlebot"):
                self.robots.append(f"{nombre}: {a.get('content', '').strip().lower()}")
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical.append(urljoin(self.base, a.get("href", "").strip()))
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append(f"{a['hreflang'].lower()} {urljoin(self.base, a.get('href', ''))}")
        elif tag == "h1":
            self._en_h1 = True
            self._buf_h1 = []
        elif tag == "h2":
            self.h2 += 1
        elif tag == "a":
            href = a.get("href", "").strip()
            if not href or href.startswith(("javascript:", "#")):
                self.enlaces_sin_href += 1
            else:
                url = urljoin(self.base, href).split("#")[0]
                if urlparse(url).netloc.replace("www.", "") == urlparse(self.base).netloc.replace("www.", ""):
                    self.enlaces.add(url.rstrip("/"))
        elif tag == "img":
            self.imgs += 1
            if not a.get("alt", "").strip():
                self.imgs_sin_alt += 1
        elif tag == "script" and "ld+json" in a.get("type", "").lower():
            self._en_jsonld = True
            self._buf_jsonld = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._en_title = False
        elif tag == "h1" and self._en_h1:
            self._en_h1 = False
            texto = " ".join("".join(self._buf_h1).split())
            if texto:
                self.h1.append(texto)
        elif tag == "script" and self._en_jsonld:
            self._en_jsonld = False
            self.jsonld.extend(tipos_jsonld("".join(self._buf_jsonld)))
        if tag in self._pila:
            while self._pila and self._pila.pop() != tag:
                pass

    def handle_data(self, data):
        if self._en_title:
            self.title += data
        if self._en_h1:
            self._buf_h1.append(data)
        if self._en_jsonld:
            self._buf_jsonld.append(data)
        if not any(t in SIN_TEXTO for t in self._pila):
            self.palabras += len(re.findall(r"\w+", data))

    def resumen(self):
        return {
            "title": " ".join((self.title or "").split()) or None,
            "meta_description": self.meta_desc or None,
            "robots": sorted(set(self.robots)),
            "canonical": sorted(set(self.canonical)),
            "hreflang": sorted(set(self.hreflang)),
            "h1": self.h1,
            "h2": self.h2,
            "enlaces_internos": len(self.enlaces),
            "enlaces_sin_href": self.enlaces_sin_href,
            "jsonld": sorted(set(self.jsonld)),
            "palabras": self.palabras,
            "imagenes": self.imgs,
            "imagenes_sin_alt": self.imgs_sin_alt,
            "_enlaces": sorted(self.enlaces),
        }


def tipos_jsonld(texto):
    try:
        datos = json.loads(texto)
    except ValueError:
        return ["(JSON-LD con errores)"]
    tipos = []

    def recorrer(n):
        if isinstance(n, dict):
            t = n.get("@type")
            if isinstance(t, str):
                tipos.append(t)
            elif isinstance(t, list):
                tipos.extend(str(x) for x in t)
            for v in n.values():
                if isinstance(v, (dict, list)):
                    recorrer(v)
        elif isinstance(n, list):
            for x in n:
                recorrer(x)

    recorrer(datos)
    return tipos


def analizar(html, base):
    e = Extractor(base)
    e.feed(html)
    e.close()
    return e.resumen()


def pedir(url, ua):
    r = requests.get(url, headers={"User-Agent": ua, "Accept-Language": "es"}, timeout=30, allow_redirects=True)
    # Sin charset en la cabecera, requests asume ISO-8859-1 y rompe las tildes:
    # se usa el charset que declare el propio HTML y, si no hay, UTF-8.
    if "charset" not in r.headers.get("Content-Type", "").lower():
        m = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", r.content[:4096], re.I)
        r.encoding = m.group(1).decode() if m else "utf-8"
    return {
        "estado": r.status_code,
        "url_final": r.url,
        "redirecciones": [h.url for h in r.history],
        "x_robots_tag": r.headers.get("X-Robots-Tag"),
        "html": r.text,
    }


def buscar_chrome():
    for ruta in RUTAS_CHROME:
        if ruta and os.path.isfile(ruta):
            return ruta
    for nombre in ("chrome", "google-chrome", "chromium"):
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return None


def renderizar(url, chrome):
    perfil = tempfile.mkdtemp(prefix="render-")
    try:
        cmd = [
            chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
            f"--user-data-dir={perfil}", f"--user-agent={UA_GOOGLEBOT}",
            "--window-size=412,915", "--virtual-time-budget=15000", "--dump-dom", url,
        ]
        r = subprocess.run(cmd, capture_output=True, timeout=90)
        html = r.stdout.decode("utf-8", errors="replace")
        if not html.strip():
            raise RuntimeError(r.stderr.decode("utf-8", errors="replace")[-400:] or "Chrome no devolvió nada")
        return html
    finally:
        shutil.rmtree(perfil, ignore_errors=True)


def comparar(ini, ren, cab):
    """Devuelve hallazgos: (nivel, texto). nivel: rojo, ambar, verde."""
    h = []
    noindex_ini = any("noindex" in r for r in ini["robots"]) or "noindex" in (cab.get("x_robots_tag") or "").lower()
    noindex_ren = any("noindex" in r for r in ren["robots"])
    if noindex_ini and not noindex_ren:
        h.append(("rojo", "El HTML inicial dice noindex y JavaScript lo quita. Google puede no llegar a renderizar y dejar la página fuera."))
    elif noindex_ren and not noindex_ini:
        h.append(("rojo", "JavaScript añade noindex. Google acaba aplicándolo al renderizar."))
    elif noindex_ini:
        h.append(("rojo", "La página dice noindex: no se indexa."))

    if ini["canonical"] != ren["canonical"]:
        if not ini["canonical"]:
            h.append(("ambar", f"El canonical solo aparece con JavaScript ({', '.join(ren['canonical'])}). Debe ir en el HTML inicial."))
        else:
            h.append(("rojo", f"JavaScript cambia el canonical: inicial {ini['canonical']} / renderizado {ren['canonical']}. Señales contradictorias."))
    if len(ren["canonical"]) > 1:
        h.append(("rojo", f"Hay {len(ren['canonical'])} canonical distintos en la página renderizada."))

    for campo, nombre in (("title", "title"), ("meta_description", "meta description")):
        if not ini[campo] and ren[campo]:
            h.append(("ambar", f"El {nombre} solo existe con JavaScript."))
        elif ini[campo] and ren[campo] and ini[campo] != ren[campo]:
            h.append(("ambar", f"JavaScript cambia el {nombre}: «{ini[campo][:70]}» → «{ren[campo][:70]}»."))
        elif not ren[campo]:
            h.append(("ambar", f"No hay {nombre}."))

    if not ini["h1"] and ren["h1"]:
        h.append(("ambar", "El H1 solo aparece con JavaScript."))
    elif not ren["h1"]:
        h.append(("ambar", "La página no tiene H1."))

    if ren["palabras"]:
        ratio = ini["palabras"] / ren["palabras"]
        if ratio < 0.5:
            h.append(("rojo", f"Solo el {ratio:.0%} del texto está en el HTML inicial ({ini['palabras']} de {ren['palabras']} palabras). Los bots de IA no ven el resto y Google lo ve tarde."))
        elif ratio < 0.85:
            h.append(("ambar", f"El HTML inicial tiene el {ratio:.0%} del texto ({ini['palabras']} de {ren['palabras']} palabras)."))

    solo_js = set(ren["_enlaces"]) - set(ini["_enlaces"])
    if solo_js and len(solo_js) >= max(3, 0.2 * len(ren["_enlaces"])):
        h.append(("ambar", f"{len(solo_js)} enlaces internos solo aparecen con JavaScript (de {len(ren['_enlaces'])})."))
    if ren["enlaces_sin_href"] >= 5:
        h.append(("ambar", f"{ren['enlaces_sin_href']} elementos <a> sin href rastreable (javascript: o #). Google no los sigue."))

    solo_jsonld = set(ren["jsonld"]) - set(ini["jsonld"])
    if solo_jsonld:
        h.append(("ambar", f"Datos estructurados que solo aparecen con JavaScript: {', '.join(sorted(solo_jsonld))}."))
    if ini["hreflang"] != ren["hreflang"]:
        h.append(("ambar", "JavaScript cambia los hreflang."))

    if not h:
        h.append(("verde", "Lo importante ya está en el HTML inicial y JavaScript no cambia ninguna señal."))
    return h


def comparar_agentes(gb, nav):
    """Compara la respuesta del servidor a Googlebot y a un navegador normal."""
    h = []
    if gb["estado"] != nav["estado"]:
        nivel = "rojo" if gb["estado"] >= 400 else "ambar"
        h.append((nivel, f"El servidor responde {gb['estado']} a Googlebot y {nav['estado']} a un navegador."))
    a, b = gb["_analisis"], nav["_analisis"]
    if b["palabras"] and abs(a["palabras"] - b["palabras"]) / b["palabras"] > 0.2:
        h.append(("ambar", f"El HTML para Googlebot ({a['palabras']} palabras) y para un navegador ({b['palabras']}) difiere más de un 20%: revisar si hay renderizado dinámico o bloqueo."))
    for campo in ("title", "canonical", "robots"):
        if a[campo] != b[campo]:
            h.append(("ambar", f"El {campo} cambia según quién pida la página (Googlebot o navegador)."))
    return h


def procesar(url, args, chrome):
    res = {"url": url}
    gb = pedir(url, UA_GOOGLEBOT)
    if args.html_inicial:
        gb["html"] = open(args.html_inicial, encoding="utf-8", errors="replace").read()
    gb["_analisis"] = analizar(gb["html"], gb["url_final"])
    nav = pedir(url, UA_NAVEGADOR)
    nav["_analisis"] = analizar(nav["html"], nav["url_final"])

    if args.html_renderizado:
        html_ren = open(args.html_renderizado, encoding="utf-8", errors="replace").read()
    elif chrome:
        html_ren = renderizar(gb["url_final"], chrome)
    else:
        html_ren = None

    res["estado"] = gb["estado"]
    res["url_final"] = gb["url_final"]
    res["redirecciones"] = gb["redirecciones"]
    res["x_robots_tag"] = gb["x_robots_tag"]
    res["inicial"] = {k: v for k, v in gb["_analisis"].items() if not k.startswith("_")}
    hallazgos = comparar_agentes(gb, nav)
    if html_ren is None:
        res["renderizado"] = None
        hallazgos.append(("ambar", "Sin datos del renderizado: no se encontró Chrome. Usa --html-renderizado."))
    else:
        ren = analizar(html_ren, gb["url_final"])
        res["renderizado"] = {k: v for k, v in ren.items() if not k.startswith("_")}
        res["enlaces_solo_js"] = sorted(set(ren["_enlaces"]) - set(gb["_analisis"]["_enlaces"]))[:50]
        hallazgos = comparar(gb["_analisis"], ren, gb) + hallazgos
    res["hallazgos"] = [{"nivel": n, "texto": t} for n, t in hallazgos]
    peor = "verde"
    for n, _ in hallazgos:
        if n == "rojo":
            peor = "rojo"
        elif n == "ambar" and peor == "verde":
            peor = "ambar"
    res["veredicto"] = peor
    return res


def tabla_md(r):
    i, d = r["inicial"], r["renderizado"] or {}
    filas = [
        ("Title", i["title"], d.get("title")),
        ("Meta description", i["meta_description"], d.get("meta_description")),
        ("Robots", ", ".join(i["robots"]) or "—", ", ".join(d.get("robots", [])) or "—"),
        ("Canonical", ", ".join(i["canonical"]) or "—", ", ".join(d.get("canonical", [])) or "—"),
        ("H1", " | ".join(i["h1"]) or "—", " | ".join(d.get("h1", [])) or "—"),
        ("H2", i["h2"], d.get("h2")),
        ("Palabras visibles", i["palabras"], d.get("palabras")),
        ("Enlaces internos", i["enlaces_internos"], d.get("enlaces_internos")),
        ("Enlaces sin href", i["enlaces_sin_href"], d.get("enlaces_sin_href")),
        ("Datos estructurados", ", ".join(i["jsonld"]) or "—", ", ".join(d.get("jsonld", [])) or "—"),
        ("Hreflang", len(i["hreflang"]), len(d.get("hreflang", []))),
    ]
    out = ["| Elemento | HTML inicial | Renderizado (con JS) |", "|---|---|---|"]
    for nombre, a, b in filas:
        a = str(a if a not in (None, "") else "—").replace("|", "/")[:90]
        b = str(b if b not in (None, "") else "—").replace("|", "/")[:90]
        out.append(f"| {nombre} | {a} | {b} |")
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description="HTML inicial frente a renderizado, como lo ve Google.")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--url")
    g.add_argument("--urls", help="Archivo de texto con una URL por línea")
    p.add_argument("--html-inicial", help="HTML inicial ya guardado (opcional, solo con --url)")
    p.add_argument("--html-renderizado", help="HTML renderizado ya guardado (opcional, solo con --url)")
    p.add_argument("--salida", required=True)
    args = p.parse_args()

    if args.urls:
        if args.html_inicial or args.html_renderizado:
            sys.exit("--html-inicial y --html-renderizado solo valen con --url.")
        urls = [u.strip() for u in open(args.urls, encoding="utf-8") if u.strip() and not u.startswith("#")]
    else:
        urls = [args.url]

    chrome = None if args.html_renderizado else buscar_chrome()
    if not args.html_renderizado and not chrome:
        print("Aviso: no se encontró Chrome. Solo se analizará el HTML inicial.", file=sys.stderr)

    os.makedirs(args.salida, exist_ok=True)
    fecha = dt.date.today().strftime("%Y%m%d")
    resultados = []
    for url in urls:
        print(f"→ {url}", file=sys.stderr)
        try:
            resultados.append(procesar(url, args, chrome))
        except Exception as ex:  # una URL rota no para el resto
            resultados.append({"url": url, "error": str(ex), "veredicto": "sin datos",
                               "hallazgos": [{"nivel": "ambar", "texto": f"Sin datos: {ex}"}]})

    ruta_json = os.path.join(args.salida, f"render-{fecha}.json")
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(resultados, f, ensure_ascii=False, indent=2)

    icono = {"rojo": "🔴", "ambar": "🟠", "verde": "🟢", "sin datos": "⚪"}
    md = [f"# HTML inicial frente a renderizado — {fecha}", ""]
    for r in resultados:
        md.append(f"## {icono.get(r['veredicto'], '')} {r['url']}")
        if "error" in r:
            md += ["", f"Sin datos: {r['error']}", ""]
            continue
        md.append("")
        md.append(f"Estado {r['estado']}" + (f" · redirige a {r['url_final']}" if r["redirecciones"] else "")
                  + (f" · X-Robots-Tag: {r['x_robots_tag']}" if r["x_robots_tag"] else ""))
        md += ["", tabla_md(r), ""]
        for h in r["hallazgos"]:
            md.append(f"- {icono[h['nivel']]} {h['texto']}")
        md.append("")
    ruta_md = os.path.join(args.salida, f"render-resumen-{fecha}.md")
    with open(ruta_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    for r in resultados:
        print(f"{r['veredicto']:>9}  {r['url']}")
    print(f"\nGuardado: {ruta_json}\n          {ruta_md}")


if __name__ == "__main__":
    main()
