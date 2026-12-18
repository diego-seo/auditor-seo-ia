#!/usr/bin/env python3
"""
Agrupa keywords por solapamiento de SERP. Solo biblioteca estándar.

Uso:
    py scripts/cluster.py <serp.json> <clusters.json> [--threshold N]

La idea: si buscas la keyword A y la keyword B y Google devuelve casi las mismas
URLs en ambos top 10, Google las trata como la misma intención, así que una sola
página puede posicionar para las dos. NO adivinamos similitud semántica; le
preguntamos al único juez que importa (la SERP en vivo) y contamos URLs
compartidas. La keyword de mayor volumen de cada grupo se convierte en su head:
la candidata a principal de esa página.

Por qué un script en lugar de hacerlo a ojo: la intersección de conjuntos entre
más de 100 pares de keywords es justo el tipo de aritmética en la que una persona
se equivoca sin notarlo. Misma división que render.py: el skill obtiene los datos
y esto hace el cálculo determinista, así que cada ejecución con la misma entrada
da los mismos clústeres.

ENTRADA (serp.json):
{
  "threshold": 3,                     # URLs compartidas en el top 10 para entrar en un clúster
  "ignore_domains": ["youtube.com"],  # dominios omnipresentes excluidos del solapamiento
  "keywords": [
    {
      "keyword": "agencia seo bogota",
      "volume": 1300,
      "ai_volume": 40,                # opcional, solo se usa para desempatar volúmenes
      "urls": ["https://a.com/x", "https://b.com/y", ...]   # las 10 primeras URLs orgánicas
    },
    ...
  ]
}

SALIDA (clusters.json):
{
  "clusters": [
    {
      "head": "agencia seo bogota",
      "head_volume": 1300,
      "members": [
        {"keyword": "...", "volume": 900, "overlap_with_head": 4},
        ...
      ]
    }
  ],
  "assignments": { "keyword": "keyword head a la que pertenece", ... },
  "stats": { "keywords_in": 42, "clusters": 9, "singletons": 3, "threshold": 3 },
  "warnings": [ "no hay URLs de SERP para 'x' — se deja como su propio clúster", ... ]
}

Reglas de diseño que lo mantienen honesto y estable:
- Se comparan URLs EXACTAS, no dominios. Si no, un directorio que posiciona para
  todo pegaría keywords sin relación solo por coincidir el dominio.
- Cada keyword se mide contra el HEAD del clúster, nunca contra un miembro
  cualquiera. Esto bloquea el encadenamiento transitivo (A~B, B~C, pero A y C no
  comparten nada).
- Las keywords se procesan de mayor a menor volumen, así que los heads son los
  términos más fuertes y la principal de cada clúster sale sola.
- Una keyword que supera el umbral contra varios heads se une a aquel con el que
  más se solapa; los empates van al head de mayor volumen (el orden de
  procesamiento lo garantiza). Determinista, sin azar.
- No se inventa nada. Una keyword sin URLs utilizables se reporta y se mantiene
  como su propio clúster de una sola keyword en lugar de forzarla en otro lado.
"""

import json
import re
import sys
from urllib.parse import urlsplit, urlunsplit

DEFAULT_THRESHOLD = 3
TRACKING_PARAMS = ("utm_", "gclid", "fbclid", "mc_", "ref", "ref_src")


def normalize_url(raw):
    """Elimina diferencias cosméticas para que la misma página cuente como la misma URL.

    Se unifican http/https, el host pasa a minúsculas, se quita el www inicial,
    se eliminan los parámetros de seguimiento y los fragmentos, y se quita la barra
    final. El resto de ruta+query se conserva, porque ?p=2 o ?service=x suelen SER
    una página distinta y no deben fusionarse con la página padre.
    """
    if not raw or not isinstance(raw, str):
        return None
    raw = raw.strip()
    if "//" not in raw:  # dominio sin esquema, como "example.com/x"
        raw = "//" + raw
    parts = urlsplit(raw)
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    if not host:
        return None
    kept = []
    for pair in parts.query.split("&"):
        if not pair:
            continue
        key = pair.split("=", 1)[0].lower()
        if any(key == t or key.startswith(t) for t in TRACKING_PARAMS):
            continue
        kept.append(pair)
    query = "&".join(sorted(kept))
    path = re.sub(r"/+$", "", parts.path) or "/"
    return urlunsplit(("", host, path, query, ""))


def host_of(normalized):
    # normalized es "//host/ruta..."; se extrae de nuevo el host para compararlo con ignore.
    return normalized[2:].split("/", 1)[0] if normalized else ""


def domain_ignored(host, ignore):
    # Coincide con el dominio y cualquier subdominio suyo (m.youtube.com coincide con youtube.com).
    return any(host == d or host.endswith("." + d) for d in ignore)


def url_set(entry, ignore, warnings):
    urls = entry.get("urls") or []
    keep = set()
    for u in urls:
        n = normalize_url(u)
        if n and not domain_ignored(host_of(n), ignore):
            keep.add(n)
    if not keep:
        why = ("no hay URLs de SERP" if not urls
               else "todas las URLs de SERP estaban en ignore_domains")
        warnings.append(f"{why} para {entry.get('keyword')!r} — se deja como su propio clúster")
    return keep


def sort_key(entry):
    # Primero el volumen alto; el volumen de IA y luego el orden alfabético solo hacen reproducibles los empates.
    return (-(entry.get("volume") or 0), -(entry.get("ai_volume") or 0), str(entry.get("keyword", "")))


def cluster(data):
    threshold = int(data.get("threshold") or DEFAULT_THRESHOLD)
    ignore = {d.lower().lstrip(".") for d in (data.get("ignore_domains") or [])}
    keywords = data.get("keywords") or []
    warnings = []

    prepared = []
    for entry in keywords:
        kw = entry.get("keyword")
        if not kw:
            warnings.append("se omitió una entrada sin el campo 'keyword'")
            continue
        prepared.append({
            "keyword": kw,
            "volume": entry.get("volume") or 0,
            "ai_volume": entry.get("ai_volume") or 0,
            "urls": url_set(entry, ignore, warnings),
        })
    prepared.sort(key=sort_key)

    clusters = []  # cada uno: {"head","head_volume","urls","members"}
    for kw in prepared:
        best, best_overlap = None, 0
        if kw["urls"]:
            for cl in clusters:
                overlap = len(kw["urls"] & cl["urls"])
                if overlap >= threshold and overlap > best_overlap:
                    best, best_overlap = cl, overlap
        if best is None:
            clusters.append({
                "head": kw["keyword"],
                "head_volume": kw["volume"],
                "urls": set(kw["urls"]),
                "members": [],
            })
        else:
            best["members"].append({
                "keyword": kw["keyword"],
                "volume": kw["volume"],
                "overlap_with_head": best_overlap,
            })

    assignments = {}
    out_clusters = []
    singletons = 0
    for cl in clusters:
        assignments[cl["head"]] = cl["head"]
        for m in cl["members"]:
            assignments[m["keyword"]] = cl["head"]
        if not cl["members"]:
            singletons += 1
        out_clusters.append({
            "head": cl["head"],
            "head_volume": cl["head_volume"],
            "members": cl["members"],
        })

    return {
        "clusters": out_clusters,
        "assignments": assignments,
        "stats": {
            "keywords_in": len(prepared),
            "clusters": len(out_clusters),
            "singletons": singletons,
            "threshold": threshold,
        },
        "warnings": warnings,
    }


def main(argv):
    args, threshold_override = [], None
    tokens = argv[1:]
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok == "--threshold":                      # "--threshold 3"
            if i + 1 < len(tokens):
                threshold_override = int(tokens[i + 1])
                i += 2
                continue
        elif tok.startswith("--threshold="):          # "--threshold=3"
            threshold_override = int(tok.split("=", 1)[1])
        elif not tok.startswith("--"):
            args.append(tok)
        i += 1
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2

    src, dst = args
    try:
        data = json.loads(open(src, encoding="utf-8").read())
    except FileNotFoundError:
        print(f"error: no se encontró {src}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as e:
        print(f"error: {src} no es un JSON válido ({e})", file=sys.stderr)
        return 1

    if threshold_override is not None:
        data["threshold"] = threshold_override

    result = cluster(data)
    open(dst, "w", encoding="utf-8").write(json.dumps(result, ensure_ascii=False, indent=2))

    s = result["stats"]
    print(f"escrito {dst}: {s['clusters']} clústeres a partir de {s['keywords_in']} keywords "
          f"({s['singletons']} de una sola keyword, umbral {s['threshold']})")
    for w in result["warnings"]:
        print(f"  advertencia: {w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
