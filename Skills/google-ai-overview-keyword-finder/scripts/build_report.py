#!/usr/bin/env python3
"""Construye la lista de oportunidades de keywords con AI Overview a partir de los
resultados de DataForSEO Keyword Ideas (`include_serp_info: true`).

Este script hace *todo* el trabajo determinista, para que ocurra en código y no en
la cabeza del modelo. De lo que haya devuelto la llamada a DataForSEO conserva solo
los campos que necesita el informe, descarta el resto, se queda con las filas cuya
SERP realmente contiene un ``ai_overview``, elimina keywords duplicadas, ordena por
volumen de búsqueda en Google (de mayor a menor) y escribe una hoja limpia. Quien lo
llama solo guarda la(s) respuesta(s) de la herramienta en un archivo y ejecuta esto:
sin extracción manual, sin tablas armadas a mano, sin volver a teclear historiales
mensuales extensos.

Formatos aceptados en --input (cualquiera de estos; la extracción se hace aquí):

  * La respuesta del MCP ``api_request`` / REST con un array ``items`` en la raíz.
  * El sobre REST crudo con ``tasks[].result[].items``.
  * Un objeto ``result`` (o una lista de ellos), cada uno con ``items``.
  * Una lista simple de objetos item.
  * Una lista que mezcle cualquiera de los anteriores, p. ej. una entrada por lote.
    Todo se aplana y se deduplica, así que puedes concatenar varios lotes en una
    sola lista.
  * Items de Related Keywords, cuyos campos por keyword vienen anidados en
    ``keyword_data``: el extractor los desenvuelve automáticamente. Así que las
    respuestas de Keyword Ideas, Keyword Suggestions y Related Keywords pueden
    pasarse tal cual, incluso mezcladas.

Por cada item lee exactamente:

  keyword
  keyword_info.search_volume / .cpc / .competition / .competition_level
             / .monthly_searches / .search_volume_trend
  keyword_properties.keyword_difficulty
  search_intent_info.main_intent
  serp_info.serp_item_types / .check_url / .last_updated_time

Cualquier otro campo (avg_backlinks_info, categories, bids, …) se ignora.

El filtro de AI Overview también se aplica aquí, como red de seguridad: solo se
conservan las keywords cuyo ``serp_info.serp_item_types`` contiene ``ai_overview``.
Así la salida es fiable aunque quien llame haya olvidado el filtro del lado de la API
o haya mezclado un lote sin filtrar. Usa ``--keep-all`` para desactivarlo (p. ej.
para inspeccionar lo que se descartó).

Columnas de salida (primero las de la especificación, luego señales extra y al
final la tendencia mensual):

  Palabra clave, Volumen de búsqueda, Dificultad, Intención, CPC, Competencia,
  Elementos de la SERP, URL de la SERP,
  Índice de competencia, Tendencia mensual %, Tendencia trimestral %,
  Tendencia anual %, Última actualización SERP,
  Vol. <AAAA-MM> ...          (historial mensual, el mes más reciente primero)

Las filas se ordenan por Volumen de búsqueda descendente; una keyword sin volumen
va al final con la celda en blanco: nunca se inventan valores.

Filtro de relevancia opcional: Keyword Ideas expande por categoría, así que semillas
amplias arrastran términos de alto volumen que no vienen al caso.
`--relevance on --seeds "<semilla1>,<semilla2>,..."` conserva solo las keywords que
comparten la(s) palabra(s) temática(s) recurrente(s) de las semillas, para que las
primeras filas por volumen sean pertinentes. Desactivado por defecto (fiel a la API
cruda).

La salida es siempre un CSV (solo biblioteca estándar, sin dependencias extra).

Uso:
    py build_report.py --input response.json --out ai_overview_keywords.csv \
        --location "United States" --language English
    # opcional, para recortar el ruido de categoría:
    #   --relevance on --seeds "crm software,sales crm,crm for small business"
"""
import argparse
import csv
import json
import re
import unicodedata

CORE_HEADER = [
    "Palabra clave",
    "Volumen de búsqueda",
    "Dificultad",
    "Intención",
    "CPC",
    "Competencia",
    "Elementos de la SERP",
    "URL de la SERP",
]
EXTRA_HEADER = [
    "Índice de competencia",
    "Tendencia mensual %",
    "Tendencia trimestral %",
    "Tendencia anual %",
    "Última actualización SERP",
]


def _iter_raw_items(data):
    """Devuelve dicts de items desde cualquier formato aceptado, entrando en el
    sobre de DataForSEO (tasks -> result -> items) o en un ``items`` de raíz si existe."""
    if isinstance(data, list):
        for el in data:
            yield from _iter_raw_items(el)
        return
    if not isinstance(data, dict):
        return
    if "tasks" in data:
        for task in data.get("tasks") or []:
            for result in (task or {}).get("result") or []:
                yield from _iter_raw_items(result)
        return
    if "result" in data and "items" not in data:
        for result in data.get("result") or []:
            yield from _iter_raw_items(result)
        return
    if "items" in data:
        for it in data.get("items") or []:
            if isinstance(it, dict):
                yield it
        return
    if "keyword" in data or "keyword_data" in data:  # un único item suelto
        yield data


def _norm_monthly(monthly):
    """Devuelve {(año, mes): volumen}. Acepta el formato dict del MCP
    {"AAAA-MM": vol} y el formato lista de REST [{year, month, search_volume}]."""
    out = {}
    if isinstance(monthly, dict):
        for key, vol in monthly.items():
            try:
                y, m = str(key).split("-")
                out[(int(y), int(m))] = vol
            except (ValueError, AttributeError):
                continue
    elif isinstance(monthly, list):
        for m in monthly:
            if not isinstance(m, dict):
                continue
            y, mo = m.get("year"), m.get("month")
            if y is not None and mo is not None:
                out[(int(y), int(mo))] = m.get("search_volume")
    return out


def _extract(it):
    # Related Keywords anida los campos por keyword en `keyword_data`; Keyword
    # Ideas / Suggestions los ponen en la raíz del item. Se desenvuelve para que el
    # resto sea idéntico.
    src = it.get("keyword_data") if isinstance(it.get("keyword_data"), dict) else it
    ki = src.get("keyword_info") or {}
    kp = src.get("keyword_properties") or {}
    si = src.get("search_intent_info") or {}
    sp = src.get("serp_info") or {}
    trend = ki.get("search_volume_trend") or {}
    return {
        "keyword": src.get("keyword"),
        "search_volume": ki.get("search_volume"),
        "cpc": ki.get("cpc"),
        "competition": ki.get("competition"),
        "competition_level": ki.get("competition_level"),
        "keyword_difficulty": kp.get("keyword_difficulty"),
        "main_intent": si.get("main_intent"),
        "serp_item_types": list(sp.get("serp_item_types") or []),
        "check_url": sp.get("check_url"),
        "serp_last_updated": sp.get("last_updated_time"),
        "trend_monthly": trend.get("monthly"),
        "trend_quarterly": trend.get("quarterly"),
        "trend_yearly": trend.get("yearly"),
        "monthly": _norm_monthly(ki.get("monthly_searches")),
    }


def _has_ai_overview(rec):
    return any(str(t).lower() == "ai_overview" for t in rec.get("serp_item_types") or [])


# --- Filtro de relevancia --------------------------------------------------
# Keyword Ideas expande por *categoría*, así que semillas amplias (p. ej. términos
# de CRM) arrastran ideas de alto volumen pero fuera de tema ("black friday sales").
# Con --relevance on conservamos solo las keywords que comparten la(s) palabra(s)
# temática(s) recurrente(s) de las semillas, para que las primeras filas por volumen
# sean realmente pertinentes. Es una heurística aplicada en código: compara tokens
# compartidos, así que no puede saber que "customer relationship management" ==
# "crm" (un sinónimo sin tokens en común) y descartará esa fila; por eso es una
# opción y nunca se fuerza. Desactivado por defecto (fiel a la API).

_STOPWORDS = {
    # Inglés
    "a", "an", "the", "for", "to", "of", "in", "on", "at", "and", "or",
    "my", "your", "our", "with", "without", "vs", "near", "me", "is", "are",
    "how", "what", "best", "top", "review", "reviews",
    # Español (se compara sin tildes, ver _fold). Sin estas, una palabra como "de"
    # compartida por dos semillas se volvía palabra "temática" y dejaba pasar
    # cualquier idea del tipo "x de y".
    "de", "del", "la", "las", "el", "los", "un", "una", "unos", "unas", "y", "o",
    "u", "e", "en", "con", "sin", "por", "para", "al", "a", "lo", "le", "les",
    "se", "su", "sus", "mi", "mis", "tu", "tus", "que", "como", "cual", "cuales",
    "donde", "cuando", "cuanto", "cuanta", "cuantos", "cuantas", "quien",
    "es", "son", "hay", "mas", "muy", "ya", "no", "si", "sobre", "entre",
    "hasta", "desde", "segun", "este", "esta", "estos", "estas", "ese", "esa",
    "mejor", "mejores", "cerca",
    # Portugués (palabras funcionales más comunes)
    "do", "da", "dos", "das", "em", "no", "na", "nos", "nas", "um", "uma",
    "com", "sem", "pelo", "pela", "ao", "os", "as", "seu", "sua", "onde",
}


def _fold(text):
    """Pasa a minúsculas y quita tildes, así "médico" == "medico" y "código" sigue siendo un solo token."""
    decomposed = unicodedata.normalize("NFKD", str(text).lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def _content_tokens(text):
    """Tokens alfanuméricos sin tildes (cualquier alfabeto), sin stopwords ni ruido de 1 carácter."""
    toks = re.split(r"[\W_]+", _fold(text))
    return {t for t in toks if len(t) > 1 and t not in _STOPWORDS}


def build_theme(seeds):
    """A partir de las frases semilla devuelve (seed_tokens, theme_tokens).

    seed_tokens  — todos los tokens de contenido de todas las semillas.
    theme_tokens — tokens compartidos por >=2 semillas (el tema recurrente). Si
                   ningún token se repite, se usa seed_tokens, de modo que "tema"
                   se degrada a "cualquiera" en vez de filtrarlo todo.
    """
    seed_tokens, freq = set(), {}
    for s in seeds:
        toks = _content_tokens(s)
        seed_tokens |= toks
        for t in toks:
            freq[t] = freq.get(t, 0) + 1
    theme = {t for t, c in freq.items() if c >= 2} or set(seed_tokens)
    return seed_tokens, theme


def is_relevant(keyword, theme_tokens):
    return bool(_content_tokens(keyword) & theme_tokens)


def _fmt_int(v):
    return f"{v:,}" if isinstance(v, (int, float)) else str(v)


def _trunc(text, n=38):
    s = str(text)
    return s if len(s) <= n else s[: n - 3] + "..."


def load_records(path, keep_all=False):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    by_keyword = {}
    dropped_no_aio = 0
    for it in _iter_raw_items(data):
        rec = _extract(it)
        if not rec.get("keyword"):
            continue
        if not keep_all and not _has_ai_overview(rec):
            dropped_no_aio += 1
            continue
        key = str(rec["keyword"]).strip().lower()
        prev = by_keyword.get(key)
        # Si la keyword está duplicada, se conserva la fila con más volumen de búsqueda.
        if prev is None or (_sv(rec) > _sv(prev)):
            by_keyword[key] = rec
    return list(by_keyword.values()), dropped_no_aio


def _sv(rec):
    v = rec.get("search_volume")
    return v if isinstance(v, (int, float)) else -1


def collect_month_columns(records):
    seen = set()
    for r in records:
        seen.update(r.get("monthly", {}).keys())
    return sorted(seen, key=lambda ym: (ym[0], ym[1]), reverse=True)


def build_table(records, location, language):
    months = collect_month_columns(records)
    header = (
        CORE_HEADER
        + EXTRA_HEADER
        + [f"Vol. {y}-{m:02d}" for (y, m) in months]
    )
    # Mayor volumen de búsqueda primero; los vacíos (sin volumen) van al final.
    ordered = sorted(records, key=lambda r: (_sv(r) >= 0, _sv(r)), reverse=True)

    rows = []
    for r in ordered:
        sv = r.get("search_volume")
        row = [
            r.get("keyword", ""),
            "" if sv is None else sv,
            _blank(r.get("keyword_difficulty")),
            r.get("main_intent") or "",
            _blank(r.get("cpc")),
            r.get("competition_level") or "",
            ", ".join(r.get("serp_item_types") or []),
            r.get("check_url") or "",
            _blank(r.get("competition")),
            _blank(r.get("trend_monthly")),
            _blank(r.get("trend_quarterly")),
            _blank(r.get("trend_yearly")),
            r.get("serp_last_updated") or "",
        ]
        mon = r.get("monthly", {})
        for (y, m) in months:
            row.append(_blank(mon.get((y, m))))
        rows.append(row)
    return header, rows, location, language


def _blank(v):
    return "" if v is None else v


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True,
                    help="JSON con la(s) respuesta(s) guardada(s) de DataForSEO, en cualquier formato aceptado.")
    ap.add_argument("--out", required=True,
                    help="Ruta del CSV de salida.")
    ap.add_argument("--location", default="", help="Etiqueta solo de contexto (no es una columna).")
    ap.add_argument("--language", default="", help="Etiqueta solo de contexto (no es una columna).")
    ap.add_argument("--keep-all", action="store_true",
                    help="NO descartar filas sin ai_overview (solo para inspección).")
    ap.add_argument("--relevance", choices=["off", "on"], default="off",
                    help="off (por defecto): conserva todo lo que devolvió la API, fiel "
                         "a la petición cruda. on: conserva solo las keywords que comparten "
                         "la(s) palabra(s) temática(s) recurrente(s) de las semillas; recorta "
                         "el ruido de categoría amplia que trae Keyword Ideas. Requiere --seeds.")
    ap.add_argument("--seeds", default="",
                    help="Frases semilla separadas por comas; obligatorio con --relevance on.")
    args = ap.parse_args()

    records, dropped = load_records(args.input, keep_all=args.keep_all)

    rel_on, rel_dropped, theme_tokens = args.relevance == "on", 0, set()
    if rel_on:
        seeds = [s.strip() for s in args.seeds.split(",") if s.strip()]
        if not seeds:
            print("[aviso] se indicó --relevance on sin --seeds; se omite el filtro de relevancia.")
            rel_on = False
        else:
            _, theme_tokens = build_theme(seeds)
            before = len(records)
            records = [r for r in records if is_relevant(r.get("keyword", ""), theme_tokens)]
            rel_dropped = before - len(records)

    header, rows, loc, lang = build_table(records, args.location, args.language)

    out = args.out
    write_csv(out, header, rows)

    month_cols = len(header) - len(CORE_HEADER) - len(EXTRA_HEADER)
    print(f"Se escribieron {len(rows)} keyword(s) con AI Overview x {month_cols} "
          f"columna(s) mensual(es) en {out}")
    if loc or lang:
        print(f"Mercado: {loc or '-'} / {lang or '-'}")
    if not args.keep_all and dropped:
        print(f"Se descartaron {dropped} fila(s) sin ai_overview en la SERP.")
    if rel_on:
        theme = ", ".join(sorted(theme_tokens)) or "-"
        print(f"Filtro de relevancia (on; tema: {theme}): se conservaron {len(rows)}, "
              f"se descartaron {rel_dropped} keyword(s) fuera de tema.")
    if rows:
        print("Top por volumen de búsqueda:")
        for r in rows[:10]:
            sv = _fmt_int(r[1]) if r[1] != "" else "-"
            print(f"  {_trunc(r[0]):<39} {sv:>10}")
    else:
        print("Ninguna keyword activó un AI Overview para este conjunto de semillas / mercado.")


if __name__ == "__main__":
    main()
