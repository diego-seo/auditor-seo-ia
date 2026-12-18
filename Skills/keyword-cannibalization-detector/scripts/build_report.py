"""
Canibalización de keywords -- generador del informe PDF.

Uso:
    py build_report.py <ruta_a_data.json>

Escribe <dominio>_cannibalization_<fecha>.pdf junto al JSON (o en data["meta"]["out_path"]
si se indica). Consulta el bloque FORMATO DE DATOS de abajo para ver el JSON exacto que
debe armar el skill. Las claves y los valores internos (p. ej. "verdict") se mantienen en
inglés; el informe los traduce al español solo al mostrarlos.

FORMATO DE DATOS
----------------
{
  "meta": {
    "domain": "acme.com",
    "date": "2026-07-03",
    "location": "United States",
    "language": "en",
    "out_path": "reports/acme.com_cannibalization_20260703.pdf",   # opcional
    "intent_lang_fallback": false                                    # opcional
  },
  "summary": {
    "checked": 40, "clean": 30, "candidates": 10,
    "strong": 3, "investigate": 4, "harmless": 3
  },
  "flagged": [                       # TODOS los candidatos (>=2 URLs del mismo dominio), por prioridad
    {
      "priority_rank": 1,
      "priority_score": 88.4,
      "keyword": "zapatillas de trail running",
      "intent": "commercial",        # commercial | transactional | informational | navigational
      "intent_probability": 0.91,
      "search_volume": 3400,         # int o null
      "clicks_at_risk": 58,          # int o null  (CTR(mejor) × volumen × fragmentación)
      "value_at_risk": 210.0,        # float o null (clicks_at_risk × CPC) — define el orden
      "verdict": "strong candidate", # strong candidate | investigate | harmless overlap
      "n_pages": 2,                  # páginas distintas del dominio que compiten en el tiempo
      "rotating": true,              # Google alterna qué página posiciona entre capturas
      "best_pos": 8,                 # mejor posición que alcanzó cualquiera de las páginas
      "n_snapshots": 4,              # capturas de SERP unidas (en vivo + históricas)
      "urls": [                      # TODAS las URLs del mismo dominio vistas (unión en el tiempo)
        {"url": "https://acme.com/shop/trail", "position": 8,  "type": "commercial"},
        {"url": "https://acme.com/products/x", "position": 12, "type": "commercial"}
      ],
      "reason": "Ambas en el top 15 (#8 y #12) en una consulta comercial: dos páginas de producto se reparten la autoridad.",
      "recommendation": "Consolidar: fusionar /products/x (#12) en /shop/trail (#8) y redirigirla con 301."
    }
  ]
}
"""

import sys, os, json

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# ── Fuentes ───────────────────────────────────────────────────────────────────
# Se prefieren las TTF DejaVu incluidas (Unicode completo, necesario para SERPs no latinas).
# Si faltan por cualquier motivo, se recurre a Helvetica integrada registrada con los mismos
# nombres para que el informe se genere igual (solo latín) en lugar de fallar.
_FONTS = os.path.join(os.path.dirname(__file__), "fonts")

def _register_fonts():
    try:
        pdfmetrics.registerFont(TTFont("DejaVu",         os.path.join(_FONTS, "DejaVuSans.ttf")))
        pdfmetrics.registerFont(TTFont("DejaVu-Bold",    os.path.join(_FONTS, "DejaVuSans-Bold.ttf")))
        pdfmetrics.registerFont(TTFont("DejaVu-Oblique", os.path.join(_FONTS, "DejaVuSans-Oblique.ttf")))
        pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu-Oblique")
    except Exception as e:
        from reportlab.pdfbase.pdfmetrics import Font
        pdfmetrics.registerFont(Font("DejaVu",         "Helvetica",         "WinAnsiEncoding"))
        pdfmetrics.registerFont(Font("DejaVu-Bold",    "Helvetica-Bold",    "WinAnsiEncoding"))
        pdfmetrics.registerFont(Font("DejaVu-Oblique", "Helvetica-Oblique", "WinAnsiEncoding"))
        pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu-Oblique")
        sys.stderr.write(f"[build_report] Fuentes DejaVu no disponibles ({e}); se usa Helvetica como respaldo.\n")

_register_fonts()

PW, PH = A4
MARGIN = 18 * mm
CONTENT_W = PW - 2 * MARGIN

T = {
    "primary": HexColor("#191919"),
    "accent":  HexColor("#257DE0"),
    "danger":  HexColor("#B02A2B"),   # strong candidate
    "warn":    HexColor("#8A5A00"),   # investigate
    "success": HexColor("#006C10"),   # harmless / clean
    "bg":      HexColor("#F2F2F2"),
    "muted":   HexColor("#6B6B6B"),
    "grid":    HexColor("#E0E0E0"),
}

VERDICT_COLOR = {
    "strong candidate": T["danger"],
    "investigate":      T["warn"],
    "harmless overlap": T["success"],
}

# Etiquetas visibles en español. Las claves son los valores internos (en inglés) que
# produce cannibalization.py; no las cambies.
VERDICT_LABEL = {
    "strong candidate": "Candidato fuerte",
    "investigate":      "Investigar",
    "harmless overlap": "Solapamiento inofensivo",
}

INTENT_LABEL = {
    "commercial":    "comercial",
    "transactional": "transaccional",
    "informational": "informativa",
    "navigational":  "navegacional",
}

PAGE_TYPE_LABEL = {
    "commercial":    "comercial",
    "informational": "informativa",
    "ambiguous":     "ambigua",
}

def verdict_label(v):
    return VERDICT_LABEL.get(v or "", v or "")

def intent_label(v):
    return INTENT_LABEL.get(str(v or "").lower(), v or "")

def page_type_label(v):
    return PAGE_TYPE_LABEL.get(str(v or "").lower(), v or "")


# ── Utilidades ────────────────────────────────────────────────────────────────

def fmt_vol(v):
    if v is None:
        return "s/d"
    try:
        return f"{int(v):,}"
    except (TypeError, ValueError):
        return str(v)

def fmt_money(v):
    if v is None:
        return "s/d"
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if v >= 1:
        return f"${v:,.0f}"
    return f"${v:,.2f}"

def short_url(u, maxlen=58):
    """Quita el esquema para mostrarla compacta; conserva la ruta (donde está la identidad de la página)."""
    s = u or ""
    for pre in ("https://", "http://"):
        if s.startswith(pre):
            s = s[len(pre):]
    if len(s) > maxlen:
        s = s[:maxlen - 1] + "…"
    return s

def cell(val, bold=False, color=None, size=8, align="LEFT", italic=False):
    if isinstance(val, Paragraph):
        return val
    txt = str(val) if val is not None else "s/d"
    font = "DejaVu-Bold" if bold else ("DejaVu-Oblique" if italic else "DejaVu")
    amap = {"LEFT": 0, "CENTER": 1, "RIGHT": 2}
    return Paragraph(txt, ParagraphStyle(
        "tc", fontName=font, fontSize=size, textColor=color or T["primary"],
        leading=size * 1.35, alignment=amap.get(align, 0), wordWrap="LTR",
    ))

def hcell(val, size=8):
    return cell(val, bold=True, color=colors.white, size=size, align="CENTER")

def styles():
    return {
        "h2":   ParagraphStyle("h2", fontName="DejaVu-Bold", fontSize=13,
                               textColor=T["primary"], spaceAfter=3*mm, leading=16),
        "h3":   ParagraphStyle("h3", fontName="DejaVu-Bold", fontSize=10.5,
                               textColor=T["accent"], spaceAfter=2*mm, leading=13),
        "body": ParagraphStyle("body", fontName="DejaVu", fontSize=9,
                               textColor=T["primary"], leading=13, spaceAfter=2*mm),
        "muted":ParagraphStyle("muted", fontName="DejaVu", fontSize=8,
                               textColor=T["muted"], leading=11),
    }

def std_table(headers, rows, ratios, header_bg=None):
    cw = [CONTENT_W * r for r in ratios]
    data = [[hcell(h) for h in headers]] + rows
    t = Table(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",     (0, 0), (-1, 0),  header_bg or T["primary"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, T["bg"]]),
        ("VALIGN",         (0, 0), (-1, -1), "TOP"),
        ("GRID",           (0, 0), (-1, -1), 0.3, T["grid"]),
        ("TOPPADDING",     (0, 0), (-1, -1), 1.8*mm),
        ("BOTTOMPADDING",  (0, 0), (-1, -1), 1.8*mm),
        ("LEFTPADDING",    (0, 0), (-1, -1), 1.8*mm),
        ("RIGHTPADDING",   (0, 0), (-1, -1), 1.8*mm),
    ]))
    return t

def kpi_row(items):
    """items: lista de (etiqueta, valor, color). Dibuja una fila de tarjetas de métricas."""
    cells = []
    for label, value, color in items:
        inner = Table(
            [[cell(str(value), bold=True, color=color, size=18, align="CENTER")],
             [cell(label.upper(), color=T["muted"], size=7, align="CENTER")]],
            colWidths=[CONTENT_W / len(items) - 3*mm])
        inner.setStyle(TableStyle([
            ("BACKGROUND",   (0, 0), (-1, -1), T["bg"]),
            ("TOPPADDING",   (0, 0), (-1, 0), 3*mm),
            ("BOTTOMPADDING",(0, 1), (-1, 1), 3*mm),
            ("LINEBEFORE",   (0, 0), (0, -1), 2.5, color),
        ]))
        cells.append(inner)
    wrap = Table([cells], colWidths=[CONTENT_W / len(items)] * len(items))
    wrap.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 1.5*mm),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 1.5*mm)]))
    return wrap


# ── Elementos de página (banda superior + pie) ────────────────────────────────

def make_chrome(meta):
    title = f"{meta.get('domain', '')}".upper()
    subtitle = f"{meta.get('location','')} · {meta.get('language','')} · {meta.get('date','')}"

    def draw(canvas, doc):
        canvas.saveState()
        # banda superior
        canvas.setFillColor(T["primary"])
        canvas.rect(0, PH - 13*mm, PW, 13*mm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("DejaVu-Bold", 9)
        canvas.drawString(MARGIN, PH - 8.5*mm, "CANIBALIZACIÓN DE KEYWORDS")
        canvas.setFont("DejaVu", 8)
        canvas.drawRightString(PW - MARGIN, PH - 8.5*mm, title)
        # pie de página
        canvas.setFillColor(T["muted"])
        canvas.setFont("DejaVu", 7.5)
        canvas.drawString(MARGIN, 8*mm, "Datos: DataForSEO")
        canvas.drawCentredString(PW / 2, 8*mm, subtitle)
        canvas.drawRightString(PW - MARGIN, 8*mm, f"Página {doc.page}")
        canvas.setStrokeColor(T["grid"])
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, 11*mm, PW - MARGIN, 11*mm)
        canvas.restoreState()

    return draw


# ── Secciones ──────────────────────────────────────────────────────────────────

def build_summary(story, s, summary, meta):
    story.append(Spacer(1, 6*mm))
    story.append(Paragraph("Resumen", s["h2"]))
    story.append(kpi_row([
        ("Keywords revisadas", summary.get("checked", 0), T["accent"]),
        ("Limpias (1 página)", summary.get("clean", 0),   T["success"]),
        ("Con 2+ URLs",       summary.get("candidates", 0), T["primary"]),
    ]))
    story.append(Spacer(1, 3*mm))
    story.append(kpi_row([
        ("Candidato fuerte", summary.get("strong", 0),      T["danger"]),
        ("Investigar",       summary.get("investigate", 0), T["warn"]),
        ("Solapamiento inofensivo", summary.get("harmless", 0),    T["success"]),
    ]))
    story.append(Spacer(1, 4*mm))
    if meta.get("intent_lang_fallback"):
        story.append(Paragraph(
            "Nota: los datos de intención de búsqueda se calcularon en inglés (el endpoint "
            "de intención no admite el idioma de este análisis).", s["muted"]))
        story.append(Spacer(1, 2*mm))


def build_priority_table(story, s, flagged):
    story.append(Paragraph("Conflictos por prioridad", s["h3"]))
    story.append(Paragraph(
        "Primero los conflictos más costosos: ordenados por valor estimado en riesgo (clics "
        "perdidos × CPC), no por volumen bruto. A continuación, el detalle de cada keyword señalada.", s["muted"]))
    story.append(Spacer(1, 2*mm))
    rows = []
    for f in flagged:
        urls = sorted(f.get("urls", []), key=lambda u: u.get("position", 999))
        pos_txt = " / ".join(f"#{u['position']}" for u in urls[:3])
        if len(urls) > 3:
            pos_txt += " …"
        vc = VERDICT_COLOR.get(f.get("verdict", ""), T["primary"])
        rows.append([
            cell(f.get("priority_rank", ""), align="CENTER", size=8),
            cell(f.get("keyword", ""), size=8),
            cell(intent_label(f.get("intent", "")), align="CENTER", size=7.5),
            cell(fmt_vol(f.get("search_volume")), align="RIGHT", size=8),
            cell(fmt_money(f.get("value_at_risk")), align="RIGHT", size=8),
            cell(pos_txt, align="CENTER", size=8),
            cell(verdict_label(f.get("verdict", "")), bold=True, color=vc, align="CENTER", size=7.5),
        ])
    story.append(std_table(
        ["#", "Keyword", "Intención", "Vol.", "Valor/mes", "Posiciones", "Veredicto"],
        rows, [0.05, 0.24, 0.12, 0.09, 0.14, 0.16, 0.20]))
    story.append(Spacer(1, 4*mm))


def build_detail(story, s, f):
    vc = VERDICT_COLOR.get(f.get("verdict", ""), T["primary"])
    blocks = []
    # encabezado
    blocks.append(Paragraph(
        f'#{f.get("priority_rank","")} &nbsp; {f.get("keyword","")}', s["h3"]))
    rot = "alternando" if f.get("rotating") else "coexistiendo"
    meta_line = (f'Intención: <b>{intent_label(f.get("intent",""))}</b> '
                 f'({int(round((f.get("intent_probability") or 0)*100))}% prob.) · '
                 f'Volumen: <b>{fmt_vol(f.get("search_volume"))}</b> · '
                 f'Páginas: <b>{f.get("n_pages","")}</b> ({rot}, {f.get("n_snapshots","")} capturas) · '
                 f'Mejor: <b>#{f.get("best_pos","")}</b> · '
                 f'Clics en riesgo: <b>{fmt_vol(f.get("clicks_at_risk"))}/mes</b> · '
                 f'Valor: <b>{fmt_money(f.get("value_at_risk"))}/mes</b> · '
                 f'Prioridad: <b>{f.get("priority_score","")}</b>')
    blocks.append(Paragraph(meta_line, s["muted"]))
    blocks.append(Spacer(1, 2*mm))
    # todas las URLs del mismo dominio
    urls = sorted(f.get("urls", []), key=lambda u: u.get("position", 999))
    url_rows = []
    for u in urls:
        tcolor = T["accent"] if str(u.get("type", "")).startswith("commercial") else T["muted"]
        url_rows.append([
            cell(f"#{u.get('position','')}", align="CENTER", bold=True, size=8),
            cell(short_url(u.get("url", "")), size=7.5),
            cell(page_type_label(u.get("type", "")), align="CENTER", color=tcolor, size=7.5),
        ])
    blocks.append(std_table(
        ["Pos.", "URL del mismo dominio", "Tipo de página"], url_rows,
        [0.10, 0.68, 0.22], header_bg=T["accent"]))
    blocks.append(Spacer(1, 2*mm))
    # recuadro de veredicto + motivo + solución
    verdict_para = Paragraph(
        f'<b>Veredicto:</b> <font color="#{vc.hexval()[2:]}">'
        f'{verdict_label(f.get("verdict","")).upper()}</font>', s["body"])
    reason_para = Paragraph(f'<b>Por qué:</b> {f.get("reason","")}', s["body"])
    fix_para = Paragraph(f'<b>Solución recomendada:</b> {f.get("recommendation","")}', s["body"])
    box = Table([[verdict_para], [reason_para], [fix_para]], colWidths=[CONTENT_W])
    box.setStyle(TableStyle([
        ("BACKGROUND",   (0, 0), (-1, -1), HexColor("#F9F9F9")),
        ("LINEBEFORE",   (0, 0), (0, -1), 3, vc),
        ("LEFTPADDING",  (0, 0), (-1, -1), 4*mm),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3*mm),
        ("TOPPADDING",   (0, 0), (-1, -1), 1*mm),
        ("BOTTOMPADDING",(0, 0), (-1, -1), 1*mm),
    ]))
    blocks.append(box)
    blocks.append(Spacer(1, 5*mm))
    story.append(KeepTogether(blocks))


# ── Principal ───────────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        print("Uso: py build_report.py <ruta_a_data.json>")
        sys.exit(1)
    data_path = sys.argv[1]
    with open(data_path, "r", encoding="utf-8-sig") as fh:  # utf-8-sig tolera un BOM
        data = json.load(fh)

    meta = data.get("meta", {})
    summary = data.get("summary", {})
    flagged = data.get("flagged", [])

    out_path = meta.get("out_path")
    if not out_path:
        domain = meta.get("domain", "report").replace("/", "_")
        date = meta.get("date", "").replace("-", "")
        out_path = os.path.join(os.path.dirname(os.path.abspath(data_path)),
                                f"{domain}_cannibalization_{date}.pdf")

    s = styles()
    story = []
    build_summary(story, s, summary, meta)

    detailed = [f for f in flagged if f.get("verdict") != "harmless overlap"]
    if flagged:
        build_priority_table(story, s, flagged)
    if detailed:
        story.append(PageBreak())
        story.append(Paragraph("Keywords señaladas: detalle", s["h2"]))
        story.append(Paragraph(
            "Una sección por cada keyword que requiere acción (candidato fuerte o "
            "investigar). Los solapamientos inofensivos se excluyen aquí y se cuentan en el "
            "resumen anterior.", s["muted"]))
        story.append(Spacer(1, 3*mm))
        for f in detailed:
            build_detail(story, s, f)
    elif not flagged:
        story.append(Paragraph(
            "Ninguna keyword devolvió 2 o más URLs de este dominio en el top 100: no hay "
            "candidatos a canibalización. Es una buena señal.", s["body"]))

    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=18*mm, bottomMargin=15*mm,
        title=f"Canibalización de keywords — {meta.get('domain','')}",
    )
    chrome = make_chrome(meta)
    doc.build(story, onFirstPage=chrome, onLaterPages=chrome)
    print(out_path)


if __name__ == "__main__":
    main()
