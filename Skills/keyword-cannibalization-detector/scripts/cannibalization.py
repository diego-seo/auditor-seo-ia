"""
Canibalización de keywords — núcleo determinista (modelo en el tiempo).

Este módulo es el motor de diagnóstico. Recibe observaciones ya procesadas y compactas
(las (url, posición) orgánicas del dominio objetivo en cada captura de SERP, en una o
varias fechas) y devuelve veredictos, valor en riesgo, prioridades, motivos y
recomendaciones. NO hace ninguna E/S de red y nunca ve las respuestas crudas de la API:
la descarga y el parseo ocurren antes (en un subagente/worker) y aquí solo llega el
extracto pequeño. El comportamiento queda fijado por test_core.py.

POR QUÉ EN EL TIEMPO
--------------------
El Google actual aplica host-crowding: normalmente solo se muestra UNA URL por dominio en
cada SERP. Así que "≥2 de mis páginas en una misma captura" casi nunca ocurre, y un único
scraping subdetecta la canibalización real. El patrón verdadero es: **el dominio tiene más
de una página propia compitiendo por la consulta, y Google alterna cuál muestra según la
búsqueda o la fecha.** Lo detectamos uniendo las URLs del dominio vistas para una keyword
en una SERP en vivo + varias capturas históricas de SERP.

DOS PREGUNTAS, POR SEPARADO
---------------------------
1. ¿Se está REPARTIENDO la autoridad? (estructural, sin volumen) — el dominio tiene ≥2
   páginas distintas compitiendo, sobre todo si Google *alterna* cuál posiciona entre
   fechas (inestabilidad = no logra consolidar). La mejor posición alcanzada decide si
   importa.
2. ¿Cuánto CUESTA? (económica, fija la prioridad) — value_at_risk = clics_perdidos ×
   CPC, clics_perdidos = CTR(mejor posición) × volumen × fragmentación. Ponderar por CPC
   (y no por volumen bruto) hace subir los términos de alto valor y bajo volumen.

El tipo de página puede anular una etiqueta de intención *débil* (una página /pricing/ o de
producto que posiciona para un término lo vuelve comercial aunque el clasificador dijera
informativa con baja confianza). El tipo de página también elige la *solución*, no la
gravedad.

Nota: los valores internos (p. ej. veredictos "strong candidate" / "investigate" /
"harmless overlap", tipos "commercial" / "informational") se mantienen en inglés porque
son claves que leen otros scripts; los textos de motivo y recomendación salen en español.
"""

import sys, json, fnmatch, csv
from urllib.parse import urlsplit

# ── Curva de CTR (orgánico de escritorio, agregado) ───────────────────────────────
CTR_TABLE = {
    1: 0.281, 2: 0.152, 3: 0.099, 4: 0.070, 5: 0.053,
    6: 0.041, 7: 0.033, 8: 0.028, 9: 0.024, 10: 0.021,
    11: 0.019, 12: 0.017, 13: 0.015, 14: 0.014, 15: 0.013,
    16: 0.012, 17: 0.011, 18: 0.0105, 19: 0.010, 20: 0.0095,
}

def ctr(pos):
    if pos is None or pos < 1:
        return 0.0
    pos = int(pos)
    if pos in CTR_TABLE:
        return CTR_TABLE[pos]
    if pos <= 30:
        return round(0.0095 - (pos - 20) * 0.00033, 5)
    if pos <= 50:
        return round(0.0062 - (pos - 30) * 0.00013, 5)
    if pos <= 100:
        return round(max(0.0035 - (pos - 50) * 0.00005, 0.0010), 5)
    return 0.0008

# ── Umbrales ──────────────────────────────────────────────────────────────────────
DEEP_POS   = 40      # si la mejor página no llega aquí → nada que valga la pena repartir → inofensivo
SOFT_INTENT = 0.80   # una probabilidad de intención por debajo de esto puede anularla el tipo de página
BAND = {"COMMERCIAL": 30, "INFORMATIONAL": 20}   # corte de "posiciona lo bastante alto como para importar"

COMMERCIAL_SLUGS = (
    "/product", "/products", "/p/", "/pd/", "/item", "/shop", "/store", "/category",
    "/categories", "/collection", "/collections", "/c/", "/service", "/services",
    "/solutions", "/pricing", "/plans", "/buy", "/order", "/apis", "/api",
)
INFO_SLUGS = (
    "/blog", "/news", "/article", "/articles", "/post", "/posts", "/guide", "/guides",
    "/how-to", "/howto", "/learn", "/resources", "/tips", "/faq", "/help", "/docs",
    "/glossary", "/wiki", "/magazine", "/stories",
)


# ── Manejo de URLs ──────────────────────────────────────────────────────────────

def normalize_host(host):
    host = (host or "").lower().strip()
    return host[4:] if host.startswith("www.") else host

def url_key(url):
    try:
        parts = urlsplit(url if "//" in url else "http://" + url)
        host = normalize_host(parts.netloc)
        path = (parts.path or "/").rstrip("/") or "/"
        return f"{host}{path}"
    except Exception:
        return (url or "").lower().rstrip("/")

def host_of(url):
    try:
        return normalize_host(urlsplit(url if "//" in url else "http://" + url).netloc)
    except Exception:
        return ""

def domain_matches(url, domain, include_subdomains):
    host = normalize_host(host_of(url))
    dom = normalize_host(domain)
    return host == dom or (include_subdomains and host.endswith("." + dom))


# ── Clasificación del tipo de página ──────────────────────────────────────────────

def classify_page_type(url, url_map=None, signals=None):
    """commercial | informational | ambiguous. Mapa de URLs > señales de la SERP > heurística del slug."""
    path = "/" + (urlsplit(url if "//" in url else "http://" + url).path or "").lstrip("/")
    path_l = path.lower()
    if url_map:
        for pattern, ptype in url_map.items():
            pat = pattern.lower()
            if fnmatch.fnmatch(path_l, pat) or fnmatch.fnmatch(url.lower(), pat) or path_l.startswith(pat.rstrip("*")):
                return ptype
    signals = signals or {}
    if signals.get("price") or signals.get("rating") or signals.get("is_shop"):
        return "commercial"
    crumb = signals.get("breadcrumb")
    crumb = " ".join(map(str, crumb)).lower() if isinstance(crumb, list) else str(crumb or "").lower()
    if crumb:
        if any(s in crumb for s in ("shop", "products", "product", "category", "collections", "pricing")):
            return "commercial"
        if any(s in crumb for s in ("blog", "news", "guide", "articles", "resources")):
            return "informational"
    if path_l in ("/", ""):
        return "commercial"
    comm = any(s in path_l for s in COMMERCIAL_SLUGS)
    info = any(s in path_l for s in INFO_SLUGS)
    if comm and not info:
        return "commercial"
    if info and not comm:
        return "informational"
    return "ambiguous"


# ── Extracción: una captura de SERP → las (url, posición) orgánicas del dominio ────

def extract_domain_urls(serp_items, domain, include_subdomains=False, url_map=None):
    """
    Extractor incluido (rec. 11). De los items de una SERP, devuelve las páginas del
    dominio que realmente posicionan como [{url, position, type, signals}], sin duplicados
    por URL (mejor posición). Solo orgánicos; featured_snippet se funde con su gemelo
    orgánico; PAA/vídeo/relacionadas se ignoran. Es el ÚNICO lugar donde se leen items casi
    crudos; quien llama pasa el resultado pequeño.
    """
    best = {}
    for it in serp_items or []:
        if it.get("type") not in ("organic", "featured_snippet"):
            continue
        url = it.get("url") or ""
        if not url or not domain_matches(url, domain, include_subdomains):
            continue
        pos = it.get("rank_group")
        if pos is None:
            pos = it.get("rank_absolute")
        if pos is None:
            continue
        k = url_key(url)
        signals = {"price": it.get("price"), "rating": it.get("rating"),
                   "breadcrumb": it.get("breadcrumb"), "is_shop": it.get("is_shop") or it.get("shop")}
        rec = {"url": url, "position": int(pos), "signals": signals}
        if k not in best or rec["position"] < best[k]["position"]:
            if k in best and not any(signals.values()) and any(best[k]["signals"].values()):
                rec["signals"] = best[k]["signals"]
            best[k] = rec
    urls = sorted(best.values(), key=lambda r: r["position"])
    for r in urls:
        r["type"] = classify_page_type(r["url"], url_map=url_map, signals=r["signals"])
    return urls


# ── Agrupación de intención + anulación de etiqueta débil ─────────────────────────

def bucket_intent(label):
    return "COMMERCIAL" if (label or "").lower() in ("commercial", "transactional") else "INFORMATIONAL"

def effective_intent(label, probability, page_types):
    base = bucket_intent(label)
    if base == "COMMERCIAL":
        return base, False
    if any(t == "commercial" for t in page_types) and (probability is None or probability < SOFT_INTENT):
        return "COMMERCIAL", True
    return base, False


# ── Unión en el tiempo + análisis ─────────────────────────────────────────────────

def _union_observations(observations):
    """
    observations: [{date, urls:[{url,position,type?,signals?}]}, ...]  (cada una ya extraída)
    Devuelve:
      pages: url_key -> {url, type, best_pos, positions:[(date,pos)], dates:set}
      top_by_date: date -> url_key de la página del dominio mejor posicionada en esa fecha
    """
    pages, top_by_date = {}, {}
    for obs in observations:
        date = obs.get("date", "live")
        urls = sorted(obs.get("urls", []), key=lambda u: u["position"])
        if not urls:
            continue
        top_by_date[date] = url_key(urls[0]["url"])
        for u in urls:
            k = url_key(u["url"])
            p = pages.get(k)
            if p is None:
                pages[k] = {"url": u["url"], "type": u.get("type"), "best_pos": u["position"],
                            "positions": [(date, u["position"])], "dates": {date}}
            else:
                p["best_pos"] = min(p["best_pos"], u["position"])
                p["positions"].append((date, u["position"]))
                p["dates"].add(date)
                if not p["type"] and u.get("type"):
                    p["type"] = u["type"]
    return pages, top_by_date

SEVERITY = {"strong candidate": 1.0, "investigate": 0.55, "harmless overlap": 0.10}

def analyze_keyword(kw):
    """
    kw = {
      keyword,
      observations: [{date, urls|serp_items}, ...]   # ≥1; SERP en vivo + fechas históricas
        (heredado: kw["urls"] o kw["serp_items"] se trata como una sola observación "live"),
      intent_label, intent_probability, search_volume, cpc, url_map?, domain?, include_subdomains?
    }
    """
    url_map = kw.get("url_map")
    domain = kw.get("domain")
    inc_sub = kw.get("include_subdomains", False)

    # normalizar a observaciones, cada una con sus `urls` extraídas
    observations = kw.get("observations")
    if observations is None:
        if "urls" in kw:
            observations = [{"date": "live", "urls": kw["urls"]}]
        elif "serp_items" in kw:
            observations = [{"date": "live", "serp_items": kw["serp_items"]}]
        else:
            observations = []
    for obs in observations:
        if "urls" not in obs and "serp_items" in obs:
            obs["urls"] = extract_domain_urls(obs["serp_items"], domain, inc_sub, url_map)
        for u in obs.get("urls", []):
            if not u.get("type"):
                u["type"] = classify_page_type(u["url"], url_map=url_map, signals=u.get("signals"))

    pages, top_by_date = _union_observations(observations)
    n_dates = len({o.get("date", "live") for o in observations})

    if len(pages) < 2:
        return {"keyword": kw.get("keyword"), "status": "clean",
                "n_pages": len(pages), "n_snapshots": n_dates,
                "urls": [_page_out(p) for p in pages.values()],
                "reason": ("Solo una página del dominio posiciona para esta consulta en todas las capturas: "
                           "no hay competencia." if pages else
                           "El dominio no posiciona en el top 100 para esta consulta.")}

    ordered = sorted(pages.values(), key=lambda p: p["best_pos"])
    primary, secondary = ordered[0], ordered[1]
    best_pos = primary["best_pos"]
    n_pages = len(pages)
    rotation_count = len(set(top_by_date.values()))   # URLs distintas que ocuparon el mejor puesto del dominio
    page_types = [primary.get("type"), secondary.get("type")]

    eint, overridden = effective_intent(kw.get("intent_label"), kw.get("intent_probability"), page_types)
    verdict = _verdict(eint, best_pos, n_pages, rotation_count, page_types)

    vol, cpc = kw.get("search_volume"), kw.get("cpc")
    frag = (n_pages - 1) / n_pages
    clicks_at_risk = round(ctr(best_pos) * vol * frag) if vol else (0 if vol == 0 else None)
    value_at_risk = round((clicks_at_risk or 0) * cpc, 2) if (clicks_at_risk and cpc) else \
        (0.0 if (clicks_at_risk is not None and cpc is not None) else None)

    rec = {
        "keyword": kw.get("keyword"), "status": "candidate",
        "intent": bucket_intent(kw.get("intent_label")).lower(),
        "intent_label": kw.get("intent_label"), "intent_probability": kw.get("intent_probability"),
        "intent_overridden_by_page_type": overridden, "effective_intent": eint.lower(),
        "search_volume": vol, "cpc": cpc,
        "n_pages": n_pages, "n_snapshots": n_dates,
        "rotation_count": rotation_count, "rotating": rotation_count >= 2,
        "best_pos": best_pos,
        "urls": [_page_out(p) for p in ordered],
        "pair": {"stronger": _page_out(primary), "weaker": _page_out(secondary)},
        "clicks_at_risk": clicks_at_risk, "value_at_risk": value_at_risk,
        "verdict": verdict,
    }
    rec["reason"] = _reason(rec)
    rec["recommendation"] = _recommendation(rec)
    return rec

def _page_out(p):
    return {"url": p["url"], "position": p["best_pos"], "type": p.get("type"),
            "dates": sorted(p["dates"]) if isinstance(p.get("dates"), set) else p.get("dates")}

def _verdict(eint, best_pos, n_pages, rotation_count, page_types):
    if n_pages < 2:
        return "harmless overlap"
    if best_pos > DEEP_POS:                      # nunca posiciona lo bastante alto como para importar
        return "harmless overlap"
    rotating = rotation_count >= 2
    band = BAND[eint]
    if best_pos <= band:
        v = "strong candidate" if rotating else "investigate"
    else:                                        # band < best_pos <= DEEP_POS
        v = "investigate" if (rotating or eint == "COMMERCIAL") else "harmless overlap"
    # consulta informativa con páginas de tipos distintos = necesidades distintas
    if v == "strong candidate" and eint == "INFORMATIONAL" and _mixed_types(page_types):
        v = "investigate"
    return v

def _mixed_types(types):
    return ("commercial" in types) and ("informational" in types)


# ── Motivo y recomendación ────────────────────────────────────────────────────────

def _pct(x): return f"{round(x * 100)}%"
def _money(v):
    if v is None:
        return None
    return f"${v:,.0f}/mes" if v >= 1 else f"${v:,.2f}/mes"
def _short(url):
    p = urlsplit(url if "//" in url else "http://" + url)
    return (host_of(url) + (p.path or "/")).rstrip("/") or host_of(url)

def _reason(r):
    n, best = r["n_pages"], r["best_pos"]
    val, car = _money(r["value_at_risk"]), r["clicks_at_risk"]
    ovr = " (reclasificada como comercial por el tipo de página que posiciona)" if r["intent_overridden_by_page_type"] else ""
    if r["verdict"] == "harmless overlap":
        if best > DEEP_POS:
            return (f"La mejor página del dominio solo llega al #{best} para esta consulta: demasiado "
                    f"abajo para ganar clics relevantes, así que la competencia entre páginas no cuesta nada.")
        return (f"El dominio tiene {n} páginas aquí, pero Google mantiene una en el #{best} sin alternarlas: "
                f"la autoridad no se está repartiendo.")
    rot = (f"Google alterna entre {r['rotation_count']} de ellas en {r['n_snapshots']} capturas"
           if r["rotating"] else f"coexisten en {r['n_snapshots']} capturas")
    valpart = f" ~{car} clics/mes{(' ≈ ' + val) if val else ''} en riesgo." if car else "."
    intent_es = {"commercial": "comercial", "informational": "informativa"}.get(
        r["effective_intent"], r["effective_intent"])
    return (f"{n} páginas propias del dominio compiten por esta consulta {intent_es}{ovr}; "
            f"{rot}; mejor posición #{best}.{valpart}")

def _recommendation(r):
    if r["verdict"] == "harmless overlap":
        return f"Sin acción: una página se mantiene en el #{r['best_pos']} sin alternancia, o todas están demasiado abajo."
    s, w = r["pair"]["stronger"], r["pair"]["weaker"]
    ts, tw = s.get("type"), w.get("type")
    su, wu = _short(s["url"]), _short(w["url"])
    if ts == "commercial" and tw == "commercial":
        return (f"Consolidar: fusionar la página más débil {wu} (#{w['position']}) en la más fuerte "
                f"{su} (#{s['position']}) y redirigirla con 301; una sola página con autoridad supera a varias que se alternan.")
    if ts == "informational" and tw == "informational":
        return (f"Diferenciar los dos artículos para que cada uno se quede con una consulta distinta, o "
                f"consolidarlos en una sola guía y redirigir con 301 la más débil, {wu}.")
    if _mixed_types([ts, tw]):
        comm = su if ts == "commercial" else wu
        info = wu if ts == "commercial" else su
        return (f"Intenciones distintas, conservar ambas: canonicalizar / desoptimizar la página informativa {info} "
                f"para este término y apuntar los enlaces internos y el canonical a la página comercial {comm}. "
                f"NO fusionarlas.")
    return (f"Aclarar el rol de cada página: decidir cuál de {su} (#{s['position']}) y {wu} (#{w['position']}) "
            f"debe quedarse con este término y luego diferenciar o consolidar según corresponda.")


# ── Prioridad agregada + resumen ──────────────────────────────────────────────────

def aggregate(records):
    cands = [r for r in records if r.get("status") == "candidate"]
    max_val = max((r.get("value_at_risk") or 0) for r in cands) if cands else 0
    max_clk = max((r.get("clicks_at_risk") or 0) for r in cands) if cands else 0
    for r in cands:
        val, clk = r.get("value_at_risk") or 0, r.get("clicks_at_risk") or 0
        if max_val > 0:
            econ = 0.75 * (val / max_val) + 0.25 * (clk / max_clk if max_clk else 0)
        elif max_clk > 0:
            econ = clk / max_clk
        else:
            econ = 0.15
        r["priority_score"] = round(100 * SEVERITY[r["verdict"]] * (0.15 + 0.85 * econ), 1)
    cands.sort(key=lambda r: (r["priority_score"], r.get("best_pos", 999) * -1, r.get("value_at_risk") or 0), reverse=True)
    for i, r in enumerate(cands, 1):
        r["priority_rank"] = i
    return cands

def summarize(all_records, checked_count):
    cands = [r for r in all_records if r.get("status") == "candidate"]
    return {
        "checked": checked_count,
        "clean": sum(1 for r in all_records if r.get("status") == "clean"),
        "candidates": len(cands),
        "strong": sum(1 for r in cands if r["verdict"] == "strong candidate"),
        "investigate": sum(1 for r in cands if r["verdict"] == "investigate"),
        "harmless": sum(1 for r in cands if r["verdict"] == "harmless overlap"),
    }


# ── Lista de trabajo en CSV ───────────────────────────────────────────────────────

CSV_HEADER = [
    "priority_rank", "priority_score", "keyword", "search_intent", "effective_intent",
    "intent_probability", "intent_overridden_by_page_type", "search_volume", "cpc",
    "clicks_at_risk", "value_at_risk", "verdict", "n_pages", "rotating", "rotation_count",
    "n_snapshots", "best_pos",
    "page_a_url", "page_a_position", "page_a_type",
    "page_b_url", "page_b_position", "page_b_type",
    "all_domain_urls", "reason", "recommended_action",
]

def write_csv(cands, path):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_HEADER)
        for r in cands:
            s, wk = r["pair"]["stronger"], r["pair"]["weaker"]
            all_urls = " | ".join(f"{u['url']}@{u['position']}" for u in r["urls"])
            w.writerow([
                r["priority_rank"], r["priority_score"], r["keyword"], r["intent"], r["effective_intent"],
                r.get("intent_probability"), r.get("intent_overridden_by_page_type"),
                r.get("search_volume"), r.get("cpc"), r.get("clicks_at_risk"), r.get("value_at_risk"),
                r["verdict"], r["n_pages"], r["rotating"], r["rotation_count"], r["n_snapshots"], r["best_pos"],
                s["url"], s["position"], s.get("type"), wk["url"], wk["position"], wk.get("type"),
                all_urls, r["reason"], r["recommendation"],
            ])


# ── CLI ───────────────────────────────────────────────────────────────────────────

def _flagged_for_report(cands):
    out = []
    for r in cands:
        out.append({
            "priority_rank": r["priority_rank"], "priority_score": r["priority_score"],
            "keyword": r["keyword"], "intent": r["effective_intent"],
            "intent_probability": r.get("intent_probability") or 0,
            "search_volume": r.get("search_volume"), "cpc": r.get("cpc"),
            "clicks_at_risk": r.get("clicks_at_risk"), "value_at_risk": r.get("value_at_risk"),
            "verdict": r["verdict"], "n_pages": r["n_pages"], "rotating": r["rotating"],
            "best_pos": r["best_pos"], "n_snapshots": r["n_snapshots"],
            "urls": [{"url": u["url"], "position": u["position"], "type": u.get("type")} for u in r["urls"]],
            "reason": r["reason"], "recommendation": r["recommendation"],
        })
    return out

def analyze_file(in_path, out_path=None):
    with open(in_path, "r", encoding="utf-8-sig") as fh:
        data = json.load(fh)
    meta = data.get("meta", {})
    domain, inc_sub, url_map = meta.get("domain", ""), meta.get("include_subdomains", False), meta.get("url_map")
    records = []
    for kw in data.get("keywords", []):
        kw.setdefault("domain", domain)
        kw.setdefault("include_subdomains", inc_sub)
        kw.setdefault("url_map", url_map)
        records.append(analyze_keyword(kw))
    cands = aggregate(records)
    summary = summarize(records, checked_count=len(data.get("keywords", [])))
    payload = {"meta": meta, "summary": summary, "flagged": _flagged_for_report(cands), "records": records}
    out = json.dumps(payload, ensure_ascii=False, indent=2)
    if out_path:
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(out)
        csv_path = meta.get("csv_out") or (out_path.rsplit(".", 1)[0] + ".csv")
        write_csv(cands, csv_path)
        payload["csv_path"] = csv_path
        print(out_path); print(csv_path)
    else:
        print(out)
    return payload


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "analyze":
        analyze_file(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        print("Uso: py cannibalization.py analyze <fetched.json> [out.json]")
        sys.exit(1)
