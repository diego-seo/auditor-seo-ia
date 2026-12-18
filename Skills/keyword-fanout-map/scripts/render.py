#!/usr/bin/env python3
"""
Rellena una plantilla de panel a partir de un data.json. Solo biblioteca estándar.

Uso:
    py scripts/render.py <plantilla.html.template> <data.json> <salida.html>

Por qué un script en lugar de escribir el HTML directamente: estos paneles
contienen tablas largas (un plan de enlazado interno puede pasar de 40 filas).
Generar filas a mano es de donde salen los descuadres de diseño, el marcado roto y
las erratas. El skill produce los datos y esto produce el HTML, así que cada
ejecución tiene una estructura idéntica byte a byte.

Estructura de data.json:
{
  "tokens": { "KW_TOTAL": 42, "PRIMARY_KEYWORD": "herramientas seo con ia" },
  "rows": {
    "KEYWORD_ROW": [ { "ROW_KEYWORD": "...", "ROW_VOLUME": 1200 }, ... ],
    "FANOUT_ROW": [ { "ROW_QUESTION": "..." } ]
  },
  "raw": ["SCHEMA_JSON", "DRAFT_HTML"]
}

Reglas:
- Un bloque repetible cuya lista de filas falta o está vacía se elimina por completo.
- Los valores se escapan para HTML salvo que el token figure en "raw".
- Todo token que quede sin rellenar se convierte en "sin datos" y se reporta en
  stderr, para que un panel nunca salga con un {{TOKEN}} visible ni muestre un
  número inventado.
"""

import html
import json
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
MISSING = "sin datos"


def block_re(name):
    return re.compile(
        r"[ \t]*<!--\s*BEGIN\s+" + re.escape(name) + r"\s*-->(.*?)[ \t]*<!--\s*END\s+"
        + re.escape(name) + r"\s*-->\n?",
        re.DOTALL,
    )


def find_block_names(template):
    return list(dict.fromkeys(re.findall(r"<!--\s*BEGIN\s+([A-Z0-9_]+)\s*-->", template)))


def fill(text, values, raw_tokens):
    def sub(match):
        key = match.group(1)
        if key not in values:
            return match.group(0)  # se deja para que lo resuelva quien llama
        val = values[key]
        val = "" if val is None else str(val)
        return val if key in raw_tokens else html.escape(val, quote=True)
    return TOKEN_RE.sub(sub, text)


def render(template, data):
    tokens = {str(k): v for k, v in (data.get("tokens") or {}).items()}
    rows = data.get("rows") or {}
    raw = set(data.get("raw") or [])

    out = template

    # 1. Primero se expanden los bloques repetibles, para que los tokens de fila no choquen con los globales.
    for name in find_block_names(out):
        pattern = block_re(name)
        match = pattern.search(out)
        if not match:
            continue
        inner = match.group(1)
        row_list = rows.get(name) or []
        if not row_list:
            out = pattern.sub("", out)
            continue
        rendered = []
        for row in row_list:
            row_vals = {str(k): v for k, v in row.items()}
            chunk = fill(inner, row_vals, raw)
            # Los tokens de fila sin valor en esta fila quedan en blanco, no como "sin datos",
            # porque una celda vacía se lee mejor que "sin datos" repetido en toda una columna.
            chunk = TOKEN_RE.sub(lambda m: "" if m.group(1).startswith("ROW_") else m.group(0), chunk)
            rendered.append(chunk)
        out = pattern.sub(lambda _m: "".join(rendered), out, count=1)

    # 2. Tokens globales.
    out = fill(out, tokens, raw)

    # 3. Lo que siga sin rellenar se convierte en un marcador honesto y se reporta.
    leftovers = sorted(set(TOKEN_RE.findall(out)))
    if leftovers:
        print(
            "advertencia: no se dio valor para %d token(s); se escribió %r en su lugar:\n  %s"
            % (len(leftovers), MISSING, ", ".join(leftovers)),
            file=sys.stderr,
        )
        out = TOKEN_RE.sub(MISSING, out)

    return out


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    template_path, data_path, out_path = Path(argv[1]), Path(argv[2]), Path(argv[3])
    for p in (template_path, data_path):
        if not p.exists():
            print(f"error: no se encontró {p}", file=sys.stderr)
            return 1

    template = template_path.read_text(encoding="utf-8")
    data = json.loads(data_path.read_text(encoding="utf-8"))
    result = render(template, data)
    out_path.write_text(result, encoding="utf-8")

    rows = data.get("rows") or {}
    counts = ", ".join(f"{k}={len(v or [])}" for k, v in rows.items()) or "sin filas repetibles"
    print(f"escrito {out_path} ({len(result):,} bytes; {counts})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
