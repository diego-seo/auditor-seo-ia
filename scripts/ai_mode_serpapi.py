"""Visibilidad de una marca en el Modo IA de Google (Google AI Mode) con SerpApi.

Dos usos:

1. Analizar respuestas ya guardadas (lo normal cuando las consultas se hacen
   con Composio o con el MCP de SerpApi):

     py scripts/ai_mode_serpapi.py analizar --respuestas DIR --prompts prompts-ai-mode.json
        --marcas marcas.json --salida DIR

2. Consultar la API directamente y guardar las respuestas (opcional). La clave se
   lee de la variable de entorno SERPAPI_API_KEY, que escribe el propio usuario.
   Nunca se pasa por argumentos ni por el chat:

     py scripts/ai_mode_serpapi.py consultar --prompts prompts-ai-mode.json --salida DIR
        --pais co --idioma es --ubicacion "Bogota, Bogota, Colombia" --corridas 3

Formatos de entrada:

  prompts-ai-mode.json  -> [{"id": 1, "texto": "...", "tipo": "categoria", "control": false}, ...]
                           El texto se congela: se copia tal cual en cada consulta.
  marcas.json           -> {"cliente": {"nombre": "Acme", "dominio": "acme.com",
                                         "variantes": ["Acme", "Acme S.A.S."]},
                            "competidores": [{"nombre": "Otra", "dominio": "otra.com",
                                              "variantes": ["Otra", "Otra Ltda"]}]}

Cada respuesta guardada puede ser la respuesta cruda de la API o la de Composio
(que la envuelve en data.results[].response.data): el script busca dentro el
objeto que contiene "text_blocks".

Reglas de lectura:
- La marca se busca en text_blocks (párrafos, listas y tablas), nunca en
  reconstructed_markdown ni en los títulos de las fuentes.
- Google enlaza algunos nombres dentro de las listas y la API los pierde, tanto
  en el markdown como en text_blocks ("...desde [ciudad]: y [marca] son..."). Si
  la marca no aparece y la respuesta tiene esos huecos, el resultado se marca
  como NO CONCLUYENTE en vez de "no mencionada".
- Mencionada (nombre en el texto) y citada (dominio en references) se cuentan
  por separado.
"""

import argparse
import collections
import datetime as dt
import glob
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

MARCADORES = re.compile(r"\\?\[(?:Inicio|Fin) del resaltado\\?\]|\\?\[(?:Start|End) of highlight\\?\]", re.I)
# Huecos típicos de un nombre perdido: ": y [marca]", ". suele", "- : Enfocada"
HUECOS = [
    re.compile(r":\s+(?:y|e|o)\s+\S"),
    re.compile(r"\.\s+[a-záéíóúñ]{3,}"),
    re.compile(r"^\s*[:,]"),
    re.compile(r",\s+(?:y|e|o)\s+(?:son|es|destaca|aparece|figura)", re.I),
]


# ---------------------------------------------------------------- utilidades

def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def posicion_en(texto_norm, variante):
    """Posición (en el texto sin espacios) donde aparece la variante, o -1."""
    v = normalizar(variante)
    if not v:
        return -1
    if len(v.replace(" ", "")) < 5:  # nombres cortos: palabra completa
        m = re.search(r"(?:^| )" + re.escape(v) + r"(?: |$)", texto_norm)
        return len(texto_norm[:m.start()].replace(" ", "")) if m else -1
    return texto_norm.replace(" ", "").find(v.replace(" ", ""))


def contiene(texto_norm, variante):
    return posicion_en(texto_norm, variante) >= 0


def dominio(url):
    host = urllib.parse.urlparse(url or "").netloc.lower()
    return host[4:] if host.startswith("www.") else host


def es_del_dominio(url, dom):
    host, dom = dominio(url), (dom or "").lower().removeprefix("www.")
    return bool(dom) and (host == dom or host.endswith("." + dom))


def buscar_respuesta(obj):
    """Devuelve el dict que contiene text_blocks (respuesta cruda o envuelta)."""
    if isinstance(obj, dict):
        if "text_blocks" in obj or "reconstructed_markdown" in obj:
            return obj
        for v in obj.values():
            r = buscar_respuesta(v)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = buscar_respuesta(v)
            if r is not None:
                return r
    return None


def fragmentos(bloques):
    """Recorre text_blocks en orden de lectura y devuelve (tipo, texto) por fragmento."""
    salida = []

    def recorrer(nodo, tipo):
        if isinstance(nodo, dict):
            t = nodo.get("type", tipo)
            for clave, valor in nodo.items():
                if clave in ("reference_indexes", "type", "formatted"):
                    continue  # "formatted" repite la tabla de "detailed"
                if isinstance(valor, str) and clave in ("snippet", "title", "text"):
                    salida.append((t, MARCADORES.sub("", valor)))
                else:
                    recorrer(valor, t)
        elif isinstance(nodo, list):
            for v in nodo:
                recorrer(v, tipo)

    for b in bloques or []:
        recorrer(b, b.get("type", "table" if "detailed" in b else "paragraph") if isinstance(b, dict) else "paragraph")
    return salida


def frase_con(texto, variantes):
    for frase in re.split(r"(?<=[.!?])\s+", texto):
        n = normalizar(frase)
        if any(contiene(n, v) for v in variantes):
            return frase.strip()[:220]
    return texto.strip()[:220]


# ---------------------------------------------------------------- análisis

def analizar_respuesta(resp, marcas):
    cliente = marcas["cliente"]
    var_cliente = cliente.get("variantes") or [cliente["nombre"]]
    frag = fragmentos(resp.get("text_blocks"))
    refs = resp.get("references") or []
    params = resp.get("search_parameters") or {}

    # orden de aparición de cada marca seguida (cliente + competidores)
    seguidas = [(cliente["nombre"], var_cliente)] + [
        (c["nombre"], c.get("variantes") or [c["nombre"]]) for c in marcas.get("competidores", [])]
    primera = {}
    for i, (_, texto) in enumerate(frag):
        n = normalizar(texto)
        for nombre, variantes in seguidas:
            pos = [x for x in (posicion_en(n, v) for v in variantes) if x >= 0]
            if nombre not in primera and pos:
                primera[nombre] = (i, min(pos))
    orden = [n for n, _ in sorted(primera.items(), key=lambda kv: kv[1])]

    mencionada = cliente["nombre"] in primera
    huecos = [t for tipo, t in frag if tipo == "list" and any(h.search(t) for h in HUECOS)]
    fuentes = [dominio(r.get("link")) for r in refs if r.get("link")]
    citada = any(es_del_dominio(r.get("link"), cliente.get("dominio")) for r in refs)
    atributo = None
    if mencionada:
        atributo = frase_con(frag[primera[cliente["nombre"]][0]][1], var_cliente)

    return {
        "mencionada": mencionada,
        "concluyente": mencionada or not huecos,
        "citada": citada,
        "posicion": orden.index(cliente["nombre"]) + 1 if mencionada else None,
        "atributo": atributo,
        "competidores": [n for n in orden if n != cliente["nombre"]],
        "fuentes": list(dict.fromkeys(fuentes)),
        "huecos": huecos[:3],
        "location_requested": params.get("location_requested"),
        "location_used": params.get("location_used"),
        "q": params.get("q"),
    }


def moda(valores):
    c = collections.Counter(valores)
    return c.most_common(1)[0][0] if c else None


def cmd_analizar(a):
    prompts = json.load(open(a.prompts, encoding="utf-8"))
    marcas = json.load(open(a.marcas, encoding="utf-8"))
    por_texto = {normalizar(p["texto"]): p for p in prompts}
    por_id = {p["id"]: p for p in prompts}
    competidores_dom = {c.get("dominio", "").lower().removeprefix("www."): c["nombre"]
                        for c in marcas.get("competidores", []) if c.get("dominio")}

    corridas = collections.defaultdict(list)
    for ruta in sorted(glob.glob(os.path.join(a.respuestas, "*.json"))):
        try:
            datos = json.loads(open(ruta, encoding="utf-8").read(), strict=False)
        except Exception as e:  # noqa: BLE001
            print(f"Aviso: no se pudo leer {ruta}: {e}", file=sys.stderr)
            continue
        resp = buscar_respuesta(datos)
        if resp is None:
            continue
        r = analizar_respuesta(resp, marcas)
        p = por_texto.get(normalizar(r["q"] or ""))
        if p is None:
            m = re.search(r"p(\d+)", os.path.basename(ruta))
            p = por_id.get(int(m.group(1))) if m else None
        if p is None:
            print(f"Aviso: {ruta} no corresponde a ningún prompt del archivo", file=sys.stderr)
            continue
        r["archivo"] = os.path.basename(ruta)
        corridas[p["id"]].append(r)

    salida_prompts, alertas = [], []
    cont_fuentes, cont_comp = collections.Counter(), collections.Counter()
    for p in prompts:
        rs = corridas.get(p["id"], [])
        if not rs:
            alertas.append(f"Prompt {p['id']}: sin respuestas guardadas")
            continue
        menc = moda([r["mencionada"] for r in rs])
        conc = all(r["concluyente"] for r in rs if not r["mencionada"]) if not menc else True
        cit = moda([r["citada"] for r in rs])
        fuentes = list(dict.fromkeys(f for r in rs for f in r["fuentes"]))
        comps = list(dict.fromkeys(c for r in rs for c in r["competidores"]))
        loc_mal = [r for r in rs if r["location_used"] and r["location_requested"]
                   and normalizar(r["location_used"]) != normalizar(r["location_requested"])]
        if not p.get("control"):
            cont_fuentes.update(set(fuentes))
            cont_comp.update(set(comps))
            if cit and not menc:
                alertas.append(f"Prompt {p['id']}: CITADA SIN SER RECOMENDADA. La IA usó una página del "
                               "cliente como fuente y recomendó a otros")
            if not conc:
                alertas.append(f"Prompt {p['id']}: no concluyente. La respuesta tiene nombres perdidos "
                               "en listas; revisar a mano en la URL de Google")
        if loc_mal:
            alertas.append(f"Prompt {p['id']}: Google usó otra ubicación ({loc_mal[0]['location_used']}); "
                           "no comparable con otras mediciones")
        if any(not r["fuentes"] for r in rs):
            alertas.append(f"Prompt {p['id']}: al menos una respuesta sin fuentes citadas")
        salida_prompts.append({
            "id": p["id"], "texto": p["texto"], "tipo": p.get("tipo"), "control": bool(p.get("control")),
            "corridas": len(rs),
            "mencionada": menc, "veces_mencionada": sum(r["mencionada"] for r in rs),
            "concluyente": conc, "citada": cit, "veces_citada": sum(r["citada"] for r in rs),
            "posicion": moda([r["posicion"] for r in rs if r["posicion"]]) if menc else None,
            "atributo": next((r["atributo"] for r in rs if r["atributo"]), None),
            "competidores": comps, "fuentes": fuentes,
            "location_used": rs[0]["location_used"],
            "archivos": [r["archivo"] for r in rs],
        })

    sin_marca = [p for p in salida_prompts if not p["control"]]
    pct = round(100 * sum(p["mencionada"] for p in sin_marca) / len(sin_marca)) if sin_marca else None
    pct_cita = round(100 * sum(p["citada"] for p in sin_marca) / len(sin_marca)) if sin_marca else None
    fuentes_rep = []
    for dom, veces in sorted(cont_fuentes.items(), key=lambda kv: (-kv[1], kv[0])):
        if es_del_dominio("https://" + dom, marcas["cliente"].get("dominio")):
            grupo = "cliente"
        elif any(es_del_dominio("https://" + dom, d) for d in competidores_dom):
            grupo = "competidor"
        else:
            grupo = "por clasificar (directorio, comparador, medio...)"
        fuentes_rep.append({"dominio": dom, "veces": veces, "grupo": grupo, "clave": veces >= 3})

    hoy = dt.date.today().isoformat()
    resultado = {
        "cliente": marcas["cliente"]["nombre"], "dominio": marcas["cliente"].get("dominio"),
        "fecha": hoy, "motor": "google_ai_mode", "fuente_datos": "SerpApi",
        "prompts_sin_marca": len(sin_marca),
        "visibilidad_pct": pct, "citacion_pct": pct_cita,
        "prompts": salida_prompts,
        "fuentes_mas_repetidas": fuentes_rep[:20],
        "competidores_mas_repetidos": [{"marca": m, "veces": v} for m, v in cont_comp.most_common()],
        "alertas": alertas,
    }
    os.makedirs(a.salida, exist_ok=True)
    ruta_json = os.path.join(a.salida, f"ai-mode-resultado-{hoy.replace('-', '')}.json")
    json.dump(resultado, open(ruta_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    lineas = [f"# Modo IA de Google — {resultado['cliente']} ({hoy})", "",
              f"- Visibilidad (mencionada en prompts sin marca): **{pct}%** de {len(sin_marca)}",
              f"- Citación (su dominio entre las fuentes): **{pct_cita}%**", "",
              "| # | Tipo | Mencionada | Citada | Posición | Competidores | Corridas |",
              "|---|---|---|---|---|---|---|"]
    for p in salida_prompts:
        m = ("sí" if p["mencionada"] else ("no" if p["concluyente"] else "no concluyente"))
        lineas.append(f"| {p['id']}{' (control)' if p['control'] else ''} | {p['tipo'] or ''} | {m} "
                      f"({p['veces_mencionada']}/{p['corridas']}) | {'sí' if p['citada'] else 'no'} | "
                      f"{p['posicion'] or '—'} | {', '.join(p['competidores'][:5]) or '—'} | {p['corridas']} |")
    lineas += ["", "## Fuentes que más usa la IA", "", "| Dominio | Prompts | Grupo |", "|---|---|---|"]
    lineas += [f"| {f['dominio']}{' **(clave)**' if f['clave'] else ''} | {f['veces']} | {f['grupo']} |"
               for f in fuentes_rep[:15]]
    lineas += ["", "## Alertas", ""] + ([f"- {x}" for x in alertas] or ["- Ninguna"])
    ruta_md = os.path.join(a.salida, f"ai-mode-resumen-{hoy.replace('-', '')}.md")
    open(ruta_md, "w", encoding="utf-8").write("\n".join(lineas) + "\n")
    print(f"Resultado: {ruta_json}\nResumen:   {ruta_md}")
    print(f"Visibilidad {pct}% · citación {pct_cita}% · {len(alertas)} alertas")


# ---------------------------------------------------------------- consulta directa

def cmd_consultar(a):
    clave = os.environ.get("SERPAPI_API_KEY")
    if not clave:
        sys.exit("Falta la variable de entorno SERPAPI_API_KEY (la escribe el usuario; ver "
                 "documentacion/08-serpapi.md). También puedes consultar con Composio y usar 'analizar'.")
    prompts = json.load(open(a.prompts, encoding="utf-8"))
    os.makedirs(a.salida, exist_ok=True)
    hoy = dt.date.today().strftime("%Y%m%d")
    total = len(prompts) * a.corridas
    print(f"Se harán {total} búsquedas (1 crédito cada una si no están en caché).")
    hechas = 0
    for p in prompts:
        for n in range(1, a.corridas + 1):
            ruta = os.path.join(a.salida, f"ai-mode-p{p['id']}-r{n}-{hoy}.json")
            if os.path.exists(ruta):
                continue  # nunca repetir una búsqueda ya guardada
            params = {"engine": "google_ai_mode", "q": p["texto"], "gl": a.pais, "hl": a.idioma,
                      "device": a.dispositivo, "no_cache": "true", "api_key": clave}
            if a.ubicacion:
                params["location"] = a.ubicacion
            url = "https://serpapi.com/search.json?" + urllib.parse.urlencode(params)
            try:
                with urllib.request.urlopen(url, timeout=120) as r:
                    datos = r.read().decode("utf-8")
            except urllib.error.HTTPError as e:
                if e.code == 401:
                    sys.exit("401: clave no válida. Revisa SERPAPI_API_KEY. Se detiene la corrida.")
                if e.code == 429:
                    sys.exit(f"429: cuota mensual o límite por hora alcanzado tras {hechas} búsquedas. "
                             "Se detiene la corrida completa; lo guardado se conserva.")
                print(f"Prompt {p['id']} corrida {n}: error HTTP {e.code}", file=sys.stderr)
                continue
            open(ruta, "w", encoding="utf-8").write(datos)
            hechas += 1
            time.sleep(a.pausa)
    print(f"Búsquedas nuevas: {hechas}. Respuestas en {a.salida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    an = sub.add_parser("analizar")
    an.add_argument("--respuestas", required=True)
    an.add_argument("--prompts", required=True)
    an.add_argument("--marcas", required=True)
    an.add_argument("--salida", required=True)
    co = sub.add_parser("consultar")
    co.add_argument("--prompts", required=True)
    co.add_argument("--salida", required=True)
    co.add_argument("--pais", default="co")
    co.add_argument("--idioma", default="es")
    co.add_argument("--ubicacion", default="")
    co.add_argument("--dispositivo", default="desktop", choices=["desktop", "mobile", "tablet"])
    co.add_argument("--corridas", type=int, default=3)
    co.add_argument("--pausa", type=float, default=3.0)
    a = ap.parse_args()
    (cmd_analizar if a.cmd == "analizar" else cmd_consultar)(a)


if __name__ == "__main__":
    main()
