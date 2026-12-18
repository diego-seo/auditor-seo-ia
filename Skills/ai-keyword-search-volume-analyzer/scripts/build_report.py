#!/usr/bin/env python3
"""Genera un informe priorizado de volumen de búsqueda en IA a partir de los
resultados de la API AI Keyword Search Volume de DataForSEO.

Este script se encarga de *todo* el trabajo determinista para que ocurra en código y
no en la cabeza del modelo: lee lo que haya devuelto la llamada a DataForSEO / MCP,
extrae solo ``keyword`` / ``ai_search_volume`` / ``ai_monthly_searches`` (descarta
todos los demás campos), pivota el histórico mensual de cada keyword en una columna
por mes, ordena las keywords por volumen de búsqueda en IA actual (de mayor a menor) y
escribe un CSV limpio. Así, quien lo llama solo guarda la respuesta de la herramienta
en un archivo y ejecuta esto: sin extracción manual ni tablas armadas a mano.

Formatos aceptados para --input (cualquiera de estos; la extracción se hace aquí):

  * La respuesta en bruto, con ``tasks[].result[].items`` (lo que devuelve la API /
    herramienta MCP de DataForSEO).
  * Un objeto ``result``, o una lista de objetos ``result``, cada uno con ``items``.
  * Una lista simple de objetos item.
  * El formato compacto ``{"location", "language", "items": [...]}``.

Cualquier objeto item puede traer campos extra (``search_partners``,
``location_code``, …): se ignoran. Cada item necesita ``keyword``,
``ai_search_volume`` y ``ai_monthly_searches`` (una lista de
``{year, month, ai_search_volume}``).

Los valores de las columnas Ubicación / Idioma salen de ``--location`` / ``--language``
(preferido) o, si no se indican, de un payload en formato compacto; si no, quedan vacíos.

Columnas de salida:
    Keyword, Ubicación, Idioma, Volumen IA, Volumen IA <AAAA-M> ...  (meses, el más reciente primero)

Las filas se ordenan por Volumen IA de mayor a menor. Las keywords sin volumen van al
final con la celda de Volumen IA vacía: los valores nunca se inventan.

Uso:
    py build_report.py --input response.json --out ai_search_volume.csv \
        --location "España" --language Español
"""
import argparse
import csv
import json


def month_label(year, month):
    return f"Volumen IA {int(year)}-{int(month)}"


def _iter_raw_items(data):
    """Devuelve los dicts de item de cualquiera de los formatos aceptados,
    recorriendo el envoltorio de DataForSEO (tasks -> result -> items) si existe."""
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
    # Un único objeto item (tiene keyword y no está anidado).
    if "keyword" in data:
        yield data


def _extract(it):
    """Conserva solo los campos que necesita el informe; descarta el resto en código."""
    return {
        "keyword": it.get("keyword"),
        "ai_search_volume": it.get("ai_search_volume"),
        "ai_monthly_searches": [
            {
                "year": m.get("year"),
                "month": m.get("month"),
                "ai_search_volume": m.get("ai_search_volume"),
            }
            for m in (it.get("ai_monthly_searches") or [])
        ],
    }


def load_items(path, location=None, language=None):
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    # Ubicación/idioma del formato compacto, salvo que se indiquen por línea de comandos.
    loc = location
    lang = language
    if isinstance(data, dict):
        loc = location if location is not None else data.get("location", "")
        lang = language if language is not None else data.get("language", "")
    items = [_extract(it) for it in _iter_raw_items(data)]
    return {"location": loc or "", "language": lang or "", "items": items}


def collect_month_columns(items):
    """Unión de todos los (año, mes) vistos, ordenados del más reciente al más antiguo."""
    seen = set()
    for it in items:
        for m in it.get("ai_monthly_searches") or []:
            y, mo = m.get("year"), m.get("month")
            if y is not None and mo is not None:
                seen.add((int(y), int(mo)))
    return sorted(seen, key=lambda ym: (ym[0], ym[1]), reverse=True)


def sort_key(it):
    """Mayor Volumen IA primero; los que no tienen volumen van al final."""
    v = it.get("ai_search_volume")
    return (0, 0) if v is None else (1, v)


def build_rows(payload):
    items = payload.get("items") or []
    location = payload.get("location", "") or ""
    language = payload.get("language", "") or ""
    months = collect_month_columns(items)

    header = ["Keyword", "Ubicación", "Idioma", "Volumen IA"] + [month_label(y, m) for (y, m) in months]

    ordered = sorted(items, key=sort_key, reverse=True)
    rows = []
    for it in ordered:
        by_month = {}
        for m in it.get("ai_monthly_searches") or []:
            y, mo = m.get("year"), m.get("month")
            if y is not None and mo is not None:
                by_month[(int(y), int(mo))] = m.get("ai_search_volume")
        vol = it.get("ai_search_volume")
        row = [
            it.get("keyword", ""),
            location,
            language,
            "" if vol is None else vol,
        ]
        for (y, m) in months:
            val = by_month.get((y, m))
            row.append("" if val is None else val)
        rows.append(row)
    return header, rows


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True,
                    help="Ruta al JSON guardado con la respuesta / resultados (cualquier formato aceptado).")
    ap.add_argument("--out", required=True, help="Ruta donde escribir el CSV.")
    ap.add_argument("--location", help="Etiqueta para la columna Ubicación (p. ej. 'España').")
    ap.add_argument("--language", help="Etiqueta para la columna Idioma (p. ej. 'Español').")
    args = ap.parse_args()

    payload = load_items(args.input, location=args.location, language=args.language)
    header, rows = build_rows(payload)
    write_csv(args.out, header, rows)

    month_cols = len(header) - 4
    with_data = sum(1 for r in rows if r[3] != "")
    print(f"Se escribieron {len(rows)} keywords x {month_cols} columna(s) de mes en {args.out}")
    print(f"Keywords: {len(rows)} | con Volumen IA: {with_data}")
    if rows and rows[0][3] != "":
        print("Top por Volumen IA:")
        for r in rows[:10]:
            if r[3] == "":
                break
            print(f"  {r[3]}\t{r[0]}")


if __name__ == "__main__":
    main()
