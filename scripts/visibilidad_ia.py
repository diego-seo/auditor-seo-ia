"""Calcula la visibilidad de una marca en las respuestas de IA a partir de las respuestas
guardadas de DataForSEO (LLM Scraper y LLM Responses).

Métricas (fase 5 de la auditoría), por prompt y por motor:
  1. Tasa de mención: % de corridas en que aparece la marca.
  2. Posición media: cuando aparece, en qué lugar de la lista de marcas queda.
  3. Citación propia: cuántas fuentes citadas son del sitio, y cuáles.

Además extrae, para las fases 4 y 6:
  - Dominios más citados y marcas más nombradas.
  - Búsquedas de fan-out (las preguntas que la IA se hizo por detrás).
  - Respuestas del test de memoria, listas para clasificar.
  - Código de respuesta HTTP de las URL citadas (las del sitio por defecto; --estado todas | no),
    siguiendo las redirecciones. Los 401/403/429 se marcan "sin datos", no como rotos.

Entrada: una carpeta con los JSON tal como los devuelve DataForSEO (la respuesta completa con
"tasks", un elemento de "tasks" o directamente el "result"). Un archivo puede contener una o
varias respuestas. El motor (ChatGPT, Claude, Gemini) se deduce de la ruta del endpoint
("path" de la tarea) o, si no está, del nombre del archivo (debe contener chatgpt, claude o gemini).

Uso:
  py scripts/visibilidad_ia.py --carpeta "Proyectos/<dominio>/datos/ia/prompts" \
      --marca "Nombre" --variantes "Otra forma,Siglas" --dominio ejemplo.com \
      --salida "Proyectos/<dominio>/datos" [--memoria "Proyectos/<dominio>/datos/ia/memoria"] [--estado propias|todas|no]

Solo usa la biblioteca estándar de Python.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

MOTORES = {"chat_gpt": "ChatGPT", "chatgpt": "ChatGPT", "claude": "Claude", "gemini": "Gemini"}  # claves normalizadas
ORDEN_MOTORES = ["ChatGPT", "Claude", "Gemini"]


# --------------------------------------------------------------------------
# Utilidades de texto
# --------------------------------------------------------------------------
def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes, para comparar nombres."""
    t = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in t if not unicodedata.combining(c)).lower()


def patron_marca(variantes: list[str]) -> re.Pattern:
    partes = [re.escape(normalizar(v).strip()) for v in variantes if v and v.strip()]
    partes.sort(key=len, reverse=True)
    return re.compile(r"(?<![a-z0-9])(" + "|".join(partes) + r")(?![a-z0-9])")


def dominio_de(url: str) -> str:
    if not url:
        return ""
    host = urlsplit(url if "://" in url else "http://" + url).netloc.lower()
    host = host.split("@")[-1].split(":")[0]
    return host[4:] if host.startswith("www.") else host


def limpiar_url(url: str) -> str:
    """Quita los parámetros de seguimiento (utm_*, como el utm_source=chatgpt.com que añade ChatGPT)
    y los fragmentos #:~:text=, para que la misma página no cuente como dos."""
    if not url or "://" not in url:
        return url
    p = urlsplit(url)
    query = urlencode([(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if not k.lower().startswith("utm_")])
    return urlunsplit((p.scheme, p.netloc, p.path, query, ""))


def es_propio(dominio: str, propio: str) -> bool:
    return bool(dominio) and (dominio == propio or dominio.endswith("." + propio))


# --------------------------------------------------------------------------
# Lectura de respuestas
# --------------------------------------------------------------------------
def motor_de(path: list | None, archivo: Path) -> str | None:
    piezas = [str(p).lower() for p in (path or [])] + [normalizar(archivo.stem).replace("-", "_")]
    for pieza in piezas:
        for clave, nombre in MOTORES.items():
            if clave in pieza:
                return nombre
    return None


def tipo_de(path: list | None, resultado: dict) -> str:
    texto = " ".join(str(p) for p in (path or []))
    if "llm_scraper" in texto or "markdown" in resultado and "items" in resultado and "keyword" in resultado:
        return "scraper"
    if "llm_responses" in texto or "model_name" in resultado:
        return "responses"
    return "scraper" if "markdown" in resultado else "responses"


def extraer_corridas(dato, archivo: Path) -> list[dict]:
    """Devuelve una lista de corridas normalizadas a partir de cualquier forma de respuesta."""
    corridas = []

    def de_tarea(tarea: dict):
        path = tarea.get("path")
        datos_post = tarea.get("data") or {}
        if tarea.get("status_code") not in (None, 20000):
            corridas.append({"error": f"{tarea.get('status_code')} {tarea.get('status_message')}", "archivo": archivo.name})
            return
        for res in tarea.get("result") or []:
            corridas.append(normalizar_resultado(res, path, datos_post, archivo))

    if isinstance(dato, list):
        for d in dato:
            corridas.extend(extraer_corridas(d, archivo))
    elif isinstance(dato, dict):
        if "tasks" in dato:
            for t in dato["tasks"] or []:
                de_tarea(t)
        elif "result" in dato and isinstance(dato["result"], list):
            de_tarea(dato)
        elif any(k in dato for k in ("markdown", "items", "model_name")):
            corridas.append(normalizar_resultado(dato, None, {}, archivo))
    return corridas


def es_formato_resumido(res: dict) -> bool:
    """Formato resumido del conector MCP de DataForSEO (sin noAiMode): elementos con markdown
    en `items` (chat_gpt_text, gemini_*...) y sin `markdown` de primer nivel."""
    items = res.get("items") or []
    return "markdown" not in res and any(isinstance(i, dict) and "markdown" in i and i.get("type") != "message" for i in items)


def normalizar_resultado(res: dict, path, datos_post: dict, archivo: Path) -> dict:
    tipo = tipo_de(path, res)
    motor = MOTORES.get(normalizar(str(res.get("motor", ""))).replace(" ", "")) or motor_de(path, archivo)
    if es_formato_resumido(res):
        tipo = "scraper"
        prompt = res.get("keyword") or datos_post.get("keyword") or ""
        textos, fuentes, marcas, urls_marcas, vistas = [], [], [], [], set()
        for item in res.get("items") or []:
            textos.append(item.get("markdown") or item.get("text") or "")
            for s in item.get("sources") or []:
                fuentes.append((s.get("url") or "", s.get("domain") or dominio_de(s.get("url", ""))))
            for b in item.get("brand_entities") or []:
                titulo = b.get("title") or ""
                if titulo and titulo not in vistas:
                    vistas.add(titulo)
                    marcas.append(titulo)
                    urls_marcas.append([u.get("domain") or dominio_de(u.get("url", "")) for u in (b.get("urls") or [])])
        vistas_f = set()
        fuentes = [f for f in fuentes if not (f[0] in vistas_f or vistas_f.add(f[0]))]
        texto = "\n".join(textos)
        fan_out = list(res.get("fan_out_queries") or [])
    elif tipo == "scraper":
        prompt = res.get("keyword") or datos_post.get("keyword") or ""
        texto = res.get("markdown") or ""
        fuentes = [(s.get("url") or "", s.get("domain") or dominio_de(s.get("url", ""))) for s in res.get("sources") or []]
        marcas = [b.get("title") or "" for b in res.get("brand_entities") or []]
        urls_marcas = [[u.get("domain") or dominio_de(u.get("url", "")) for u in (b.get("urls") or [])]
                       for b in res.get("brand_entities") or []]
        fan_out = list(res.get("fan_out_queries") or [])
    else:
        prompt = datos_post.get("user_prompt") or res.get("user_prompt") or ""
        textos, fuentes = [], []
        fan_out = list(res.get("fan_out_queries") or [])   # LLM Responses las da a nivel de resultado
        for item in res.get("items") or []:
            if item.get("type") != "message":
                continue
            for sec in item.get("sections") or []:
                textos.append(sec.get("text") or "")
                for a in sec.get("annotations") or []:
                    fuentes.append((a.get("url") or "", dominio_de(a.get("url", ""))))
                fan_out.extend(sec.get("fan_out_queries") or [])
        texto = "\n".join(textos)
        marcas, urls_marcas = [], []
    return {
        "archivo": archivo.name, "motor": motor, "tipo": tipo, "prompt": prompt.strip(),
        "texto": texto, "fuentes": [(limpiar_url(u), d) for u, d in fuentes], "marcas": marcas, "urls_marcas": urls_marcas,
        "fan_out": [q for q in fan_out if isinstance(q, str)],
        "web_search": res.get("web_search"), "coste_modelo": res.get("money_spent"),
    }


AGENTE_HTTP = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
               "Chrome/131.0 Safari/537.36")   # muchas webs cortan a clientes que no parecen un navegador


class _SinRedirecciones(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None   # no seguir: queremos ver cada salto


_abridor = urllib.request.build_opener(_SinRedirecciones)


def comprobar_estado(url: str, max_saltos: int = 5) -> dict:
    """Igual que _comprobar, pero reintenta una vez si la web cortó la conexión o pidió esperar (429)."""
    import time
    r = _comprobar(url, max_saltos)
    if r["codigo"] in (None, 429):
        time.sleep(3)
        r2 = _comprobar(url, max_saltos)
        if r2["codigo"] not in (None, 429) or r["codigo"] is None:
            r = r2
    r["diagnostico"] = estado_informe(r)["texto"]
    return r


def _comprobar(url: str, max_saltos: int = 5) -> dict:
    """Pide la URL (GET, solo cabeceras y el inicio del cuerpo) y sigue las redirecciones a mano.
    Devuelve el código de la primera respuesta, el de la última, la URL final y los saltos."""
    from urllib.parse import urljoin
    actual, codigos, nota = url, [], ""
    for _ in range(max_saltos + 1):
        req = urllib.request.Request(actual, headers={"User-Agent": AGENTE_HTTP, "Accept": "text/html,*/*"})
        try:
            with _abridor.open(req, timeout=20) as r:
                codigos.append(r.status)
                break
        except urllib.error.HTTPError as e:
            codigos.append(e.code)
            destino = e.headers.get("Location") if 300 <= e.code < 400 else None
            if not destino:
                break
            actual = urljoin(actual, destino)
        except Exception as e:  # DNS, tiempo agotado, SSL...
            nota = f"{type(e).__name__}: {str(e)[:80]}"
            break
    else:
        nota = "Demasiadas redirecciones"
    return {"codigo": codigos[0] if codigos else None, "codigo_final": codigos[-1] if codigos else None,
            "url_final": actual, "saltos": max(len(codigos) - 1, 0), "nota": nota}


def estado_informe(r: dict) -> dict:
    """Convierte el resultado de la comprobación en una etiqueta para el informe.
    Solo es bloqueante lo que de verdad está roto (404, 410, 5xx, dominio que no existe).
    Los rechazos a peticiones automáticas (401, 403, 429, conexión cortada) no prueban que la página falle."""
    c, f, nota = r["codigo"], r["codigo_final"], r.get("nota", "")
    if c is None:
        if "CERTIFICATE" in nota or "SSL" in nota:
            return {"estado": "atencion", "texto": "Certificado SSL no válido"}
        if "11001" in nota or "Name or service not known" in nota or "nodename nor servname" in nota:
            return {"estado": "critico", "texto": "El dominio no existe"}
        return {"estado": "sin_datos", "texto": "No se pudo comprobar"}
    if c == 200:
        return {"estado": "ok", "texto": "200"}
    if 300 <= c < 400:
        if f == 200:
            return {"estado": "atencion", "texto": f"{c} → 200 (redirige)"}
        if f in (401, 403, 429):
            return {"estado": "sin_datos", "texto": f"{c} → {f} (bloquea la comprobación)"}
        return {"estado": "critico", "texto": f"{c} → {f}"}
    if c in (401, 403, 429):
        return {"estado": "sin_datos", "texto": f"{c} (bloquea la comprobación)"}
    return {"estado": "critico", "texto": str(c)}


def leer_carpeta(carpeta: Path) -> list[dict]:
    corridas = []
    for archivo in sorted(carpeta.rglob("*.json")):
        try:
            crudo = archivo.read_bytes()
            try:
                texto = crudo.decode("utf-8-sig")
            except UnicodeDecodeError:
                texto = crudo.decode("cp1252", errors="replace")  # guardado con la codificación de Windows
            dato = json.loads(texto)
        except (OSError, json.JSONDecodeError) as ex:
            print(f"  Aviso: no pude leer {archivo.name}: {ex}")
            continue
        corridas.extend(extraer_corridas(dato, archivo))
    return corridas


# --------------------------------------------------------------------------
# Métricas
# --------------------------------------------------------------------------
def evaluar(c: dict, patron: re.Pattern, propio: str) -> dict:
    texto_n = normalizar(c["texto"])
    en_texto = bool(patron.search(texto_n))
    posicion = None
    for i, (titulo, doms) in enumerate(zip(c["marcas"], c["urls_marcas"]), 1):
        if patron.search(normalizar(titulo)) or any(es_propio(d, propio) for d in doms):
            posicion = i
            break
    mencion = en_texto or posicion is not None
    propias = [u for u, d in c["fuentes"] if es_propio(d or dominio_de(u), propio)]
    return {"mencion": mencion, "posicion": posicion, "citas_propias": propias, "total_fuentes": len(c["fuentes"])}


def analizar(args) -> int:
    carpeta = Path(args.carpeta)
    if not carpeta.exists():
        print(f"No existe la carpeta {carpeta}.")
        return 2
    variantes = [args.marca] + [v for v in (args.variantes or "").split(",") if v.strip()]
    patron = patron_marca(variantes)
    propio = dominio_de(args.dominio)

    corridas = leer_carpeta(carpeta)
    errores = [c for c in corridas if "error" in c]
    validas = [c for c in corridas if "error" not in c]
    sin_motor = [c for c in validas if not c["motor"]]
    validas = [c for c in validas if c["motor"]]
    if not validas:
        print("No encontré respuestas válidas de DataForSEO en esa carpeta.")
        if errores:
            print(f"  {len(errores)} tareas con error (por ejemplo: {errores[0]['error']}).")
        return 3

    por_clave = defaultdict(list)       # (prompt, motor) -> evaluaciones
    dominios = Counter()
    dominios_por_motor = defaultdict(Counter)
    marcas = Counter()
    urls_propias = Counter()
    urls_todas = Counter()
    fan_out = defaultdict(Counter)      # prompt -> consulta -> veces
    coste_modelos = 0.0
    for c in validas:
        ev = evaluar(c, patron, propio)
        por_clave[(c["prompt"], c["motor"])].append(ev)
        for u, d in c["fuentes"]:
            if u.startswith(("http://", "https://")):
                urls_todas[u] += 1
            dom = dominio_de(d) if d else dominio_de(u)
            if dom:
                dominios[dom] += 1
                dominios_por_motor[c["motor"]][dom] += 1
        for t in set(c["marcas"]):
            if t:
                marcas[t] += 1
        for u in ev["citas_propias"]:
            urls_propias[u] += 1
        for q in c["fan_out"]:
            fan_out[c["prompt"]][q.strip()] += 1
        coste_modelos += float(c["coste_modelo"] or 0)

    prompts = list(dict.fromkeys(c["prompt"] for c in validas))
    motores = [m for m in ORDEN_MOTORES if any(k[1] == m for k in por_clave)]

    # ---------------- salidas
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    sello = datetime.now().strftime("%Y%m%d")

    filas = []
    for p in prompts:
        for m in motores:
            evs = por_clave.get((p, m), [])
            if not evs:
                continue
            n = len(evs)
            menciones = sum(e["mencion"] for e in evs)
            posiciones = [e["posicion"] for e in evs if e["posicion"]]
            citas = sum(len(e["citas_propias"]) for e in evs)
            con_cita = sum(1 for e in evs if e["citas_propias"])
            filas.append({
                "prompt": p, "motor": m, "corridas": n, "menciones": menciones,
                "tasa": menciones / n,
                "posicion_media": (sum(posiciones) / len(posiciones)) if posiciones else None,
                "corridas_con_cita_propia": con_cita, "citas_propias": citas,
            })

    with open(salida / f"ia-visibilidad-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Prompt", "Motor", "Corridas", "Menciones", "Tasa de mención %", "Posición media",
                    "Corridas que citan el sitio", "Citas al sitio"])
        for r in filas:
            w.writerow([r["prompt"], r["motor"], r["corridas"], r["menciones"], round(r["tasa"] * 100, 1),
                        round(r["posicion_media"], 1) if r["posicion_media"] else "",
                        r["corridas_con_cita_propia"], r["citas_propias"]])

    with open(salida / f"ia-dominios-citados-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Dominio", "Citas", "Es del sitio"] + motores)
        for dom, n in dominios.most_common():
            w.writerow([dom, n, "sí" if es_propio(dom, propio) else "no"] + [dominios_por_motor[m][dom] for m in motores])

    with open(salida / f"ia-marcas-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Marca", "Corridas en que aparece"])
        for t, n in marcas.most_common():
            w.writerow([t, n])

    with open(salida / f"ia-fan-out-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Prompt", "Búsqueda de fan-out", "Veces"])
        for p in prompts:
            for q, n in fan_out[p].most_common():
                w.writerow([p, q, n])

    # Código de respuesta HTTP de las URLs citadas (las del sitio, o todas con --estado todas)
    estados = {}
    if args.estado != "no":
        a_revisar = [u for u in urls_todas if args.estado == "todas" or es_propio(dominio_de(u), propio)]
        if a_revisar:
            print(f"Comprobando el código HTTP de {len(a_revisar)} URL citadas...")
        for u in a_revisar:
            estados[u] = comprobar_estado(u)
        with open(salida / f"ia-estado-urls-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["URL citada", "Es del sitio", "Citas", "Código", "Código final", "URL final", "Saltos", "Diagnóstico", "Nota"])
            for u in sorted(estados, key=lambda x: -urls_todas[x]):
                r = estados[u]
                w.writerow([u, "sí" if es_propio(dominio_de(u), propio) else "no", urls_todas[u],
                            r["codigo"], r["codigo_final"], r["url_final"], r["saltos"], r["diagnostico"], r["nota"]])

    # Bloque listo para el informe (visibilidad_ia en informe.json)
    tasas_por_prompt = []
    for p in prompts:
        tasas = {m: None for m in motores}
        for r in filas:
            if r["prompt"] == p:
                tasas[r["motor"]] = round(r["tasa"], 3)
        tasas_por_prompt.append({"prompt": p, "tasas": tasas})
    totales = {}
    for m in motores:
        vals = [r["tasa"] for r in filas if r["motor"] == m]
        totales[m] = round(sum(vals) / len(vals), 3) if vals else None
    corridas_tipicas = Counter(r["corridas"] for r in filas).most_common(1)[0][0]
    bloque = {
        "motores": motores,
        "corridas": corridas_tipicas,
        "prompts": tasas_por_prompt,
        "totales": totales,
        "tablas": [
            {"titulo": "Dominios más citados por la IA en estos prompts",
             "columnas": ["Dominio", "Citas", "¿Es del sitio?"], "columnas_numericas": ["Citas"],
             "filas": [[d, n, {"estado": "ok", "texto": "Sí"} if es_propio(d, propio) else "No"]
                       for d, n in dominios.most_common(10)]},
            {"titulo": "Páginas del sitio que cita la IA",
             "columnas": ["URL", "Citas"] + (["Respuesta HTTP"] if estados else []), "columnas_numericas": ["Citas"],
             "filas": [[u, n] + ([estado_informe(estados[u]) if u in estados else "—"] if estados else [])
                       for u, n in urls_propias.most_common(15)]
             or [["(ninguna página del sitio fue citada)", 0] + (["—"] if estados else [])],
             "nota": "Respuesta HTTP comprobada al generar el informe. Una página citada que redirige o da error "
                     "desperdicia la cita: hay que arreglarla o redirigirla a la página correcta." if estados else ""},
        ],
    }
    (salida / f"ia-bloque-informe-{sello}.json").write_text(json.dumps(bloque, ensure_ascii=False, indent=2), encoding="utf-8")

    # Test de memoria: respuestas listas para clasificar
    if args.memoria:
        cm = leer_carpeta(Path(args.memoria))
        cm = [c for c in cm if "error" not in c]
        with open(salida / f"ia-memoria-{sello}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Motor", "Prompt", "Nombra la marca", "Respuesta", "Clasificación (reconoce / confunde / no_identifica)"])
            for c in cm:
                w.writerow([c["motor"] or "?", c["prompt"], "sí" if patron.search(normalizar(c["texto"])) else "no",
                            c["texto"][:1500], ""])
        print(f"Memoria: {len(cm)} respuestas en ia-memoria-{sello}.csv (clasifícalas leyendo cada respuesta).")

    # ---------------- resumen en pantalla
    print(f"Corridas leídas: {len(validas)}  ·  con error: {len(errores)}  ·  sin motor identificado: {len(sin_motor)}")
    if coste_modelos:
        print(f"Coste de los modelos registrado en las respuestas: {coste_modelos:.4f} USD")
    print()
    ancho = max([len(p) for p in prompts] + [6])
    ancho = min(ancho, 60)
    print("Prompt".ljust(ancho) + "".join(m.rjust(10) for m in motores))
    for item in tasas_por_prompt:
        celdas = "".join(("—" if item["tasas"][m] is None else f"{item['tasas'][m] * 100:.0f}%").rjust(10) for m in motores)
        print(item["prompt"][:ancho].ljust(ancho) + celdas)
    print("Media".ljust(ancho) + "".join(("—" if totales[m] is None else f"{totales[m] * 100:.0f}%").rjust(10) for m in motores))
    pocas = [r for r in filas if r["corridas"] < 10]
    if pocas:
        print(f"\nAviso: {len(pocas)} combinaciones prompt×motor tienen menos de 10 corridas; las tasas son poco fiables.")
    if estados:
        cuenta = Counter(estado_informe(r)["estado"] for r in estados.values())
        print(f"\nURL citadas comprobadas: {len(estados)}  ·  200: {cuenta['ok']}  ·  redirigen o aviso: {cuenta['atencion']}"
              f"  ·  rotas: {cuenta['critico']}  ·  no comprobables: {cuenta['sin_datos']}")
        for u, r in sorted(estados.items(), key=lambda x: -urls_todas[x[0]]):
            if estado_informe(r)["estado"] in ("critico", "atencion") and es_propio(dominio_de(u), propio):
                print(f"  DEL SITIO: {r['diagnostico']}  {u}")
    print(f"\nResultados en {salida} (ia-visibilidad, ia-dominios-citados, ia-marcas, ia-fan-out, ia-estado-urls, ia-bloque-informe).")
    return 0


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Calcula la visibilidad de una marca en respuestas de IA (DataForSEO).")
    ap.add_argument("--carpeta", required=True, help="Carpeta con los JSON de las corridas de los prompts")
    ap.add_argument("--marca", required=True, help="Nombre de la marca")
    ap.add_argument("--variantes", help="Otras formas de escribir la marca, separadas por comas")
    ap.add_argument("--dominio", required=True, help="Dominio del sitio (ejemplo.com)")
    ap.add_argument("--salida", required=True, help="Carpeta donde escribir los resultados")
    ap.add_argument("--memoria", help="Carpeta con los JSON del test de memoria (opcional)")
    ap.add_argument("--estado", choices=["propias", "todas", "no"], default="propias",
                    help="Comprobar el código HTTP de las URL citadas: solo las del sitio (por defecto), todas, o ninguna")
    sys.exit(analizar(ap.parse_args()))


if __name__ == "__main__":
    main()
