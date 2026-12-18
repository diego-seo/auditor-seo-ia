"""
╔══════════════════════════════════════════════════════════╗
║         INTERLINKING BUILDER — SEO Skill Tool            ║
║         Genera planes de enlazado interno desde          ║
║         archivos CSV o Excel con URLs                    ║
╚══════════════════════════════════════════════════════════╝

USO:
    python interlinking_builder.py --input urls.csv
    python interlinking_builder.py --input urls.xlsx
    python interlinking_builder.py --input urls.csv --modelo hub-and-spoke
    python interlinking_builder.py --input urls.csv --output mi_plan.xlsx

MODELOS DISPONIBLES:
    auto            → Detecta automáticamente el mejor modelo (default)
    hub-and-spoke   → Para blogs con páginas pilar + artículos de apoyo
    cadena          → Para webs pequeñas monotemáticas (<30 URLs)
    silo            → Para e-commerce o sitios multitemáticos grandes
    vertizontal     → Híbrido SILO + cadena (recomendado para >50 URLs)

INSTALACIÓN DE DEPENDENCIAS:
    pip install pandas openpyxl
"""

import argparse
import os
import sys
import re
from pathlib import Path

# ── Dependencias ──────────────────────────────────────────
try:
    import pandas as pd
except ImportError:
    print("❌ Falta pandas. Instálalo con: pip install pandas")
    sys.exit(1)

try:
    import openpyxl
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("❌ Falta openpyxl. Instálalo con: pip install openpyxl")
    sys.exit(1)


# ══════════════════════════════════════════════════════════
# COLORES DE MARCA
# ══════════════════════════════════════════════════════════
COLORES = {
    "header_bg":      "090909",
    "header_font":    "BBF340",
    "alta_prioridad": "BBF340",
    "media_prioridad":"E9E9E9",
    "baja_prioridad": "F8F8F8",
    "alerta_roja":    "FF4444",
    "alerta_amarilla":"FFD700",
    "texto_oscuro":   "090909",
    "texto_gris":     "666666",
    "borde":          "D0D0D0",
    "blanco":         "FFFFFF",
}

# Columnas aceptadas por nombre (español e inglés)
COLUMN_MAP = {
    "url":       ["url", "link", "página", "pagina", "address", "href", "URL", "Page"],
    "titulo":    ["titulo", "título", "title", "h1", "nombre", "name", "page title", "Title"],
    "tipo":      ["tipo", "type", "categoria", "categoría", "category", "template", "Type"],
    "keyword":   ["keyword", "keyword_principal", "kw", "palabra clave", "query", "Keyword"],
    "volumen":   ["volumen", "volume", "busquedas", "búsquedas", "msv", "monthly searches", "Volume"],
    "autoridad": ["autoridad", "authority", "da", "pa", "trafico", "tráfico", "traffic", "Authority"],
}

ANCLAS_PROHIBIDAS = [
    "haz clic aquí", "clic aquí", "haga clic", "leer más", "ver más",
    "más información", "aquí", "este artículo", "este post", "enlace",
    "link", "visita", "visitar", "sitio web", "página web", "ir a",
    "click here", "read more", "here", "this article",
]


# ══════════════════════════════════════════════════════════
# 1. LECTURA Y NORMALIZACIÓN
# ══════════════════════════════════════════════════════════

def leer_archivo(filepath: str) -> pd.DataFrame:
    """Lee CSV o Excel y devuelve un DataFrame."""
    ext = Path(filepath).suffix.lower()
    if ext in [".xlsx", ".xls"]:
        df = pd.read_excel(filepath, dtype=str)
    elif ext == ".csv":
        df = None
        for enc in ["utf-8", "latin-1", "cp1252"]:
            for sep in [",", ";", "\t", "|"]:
                try:
                    tmp = pd.read_csv(filepath, encoding=enc, sep=sep, dtype=str)
                    if len(tmp.columns) >= 1:
                        df = tmp
                        break
                except Exception:
                    continue
            if df is not None:
                break
        if df is None:
            raise ValueError("No se pudo leer el CSV. Verifica el encoding y separador.")
    else:
        raise ValueError(f"Formato no soportado: {ext}. Usa .csv o .xlsx")
    return df


def normalizar_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """Mapea nombres de columnas al estándar interno."""
    col_rename = {}
    df_cols_lower = {c.lower().strip(): c for c in df.columns}

    for campo, variantes in COLUMN_MAP.items():
        for v in variantes:
            if v.lower() in df_cols_lower:
                col_rename[df_cols_lower[v.lower()]] = campo
                break

    df = df.rename(columns=col_rename)

    # Asegurar que exista columna 'url'
    if "url" not in df.columns:
        # Intentar la primera columna como URL
        df = df.rename(columns={df.columns[0]: "url"})
        print(f"⚠️  No se encontró columna 'url'. Usando primera columna: '{df.columns[0]}'")

    # Columnas opcionales con valor por defecto
    for col in ["titulo", "tipo", "keyword", "volumen", "autoridad"]:
        if col not in df.columns:
            df[col] = ""

    df["url"] = df["url"].astype(str).str.strip()
    df = df[df["url"].notna() & (df["url"] != "") & (df["url"] != "nan")]
    df = df.drop_duplicates(subset=["url"])
    df = df.reset_index(drop=True)
    return df


# ══════════════════════════════════════════════════════════
# 2. INFERENCIA Y CLASIFICACIÓN
# ══════════════════════════════════════════════════════════

def extraer_slug_palabras(url: str) -> list:
    """Extrae palabras del slug de una URL."""
    # Quitar protocolo, dominio y extensiones
    slug = re.sub(r"https?://[^/]+", "", url)
    slug = re.sub(r"\.(html?|php|aspx?)$", "", slug)
    palabras = re.split(r"[-_/\s]+", slug)
    stopwords = {"como", "que", "para", "una", "los", "las", "del", "con",
                 "por", "sus", "mas", "sin", "sobre", "en", "de", "la", "el",
                 "y", "a", "the", "and", "of", "to", "in", "for", "is", "are"}
    return [p.lower() for p in palabras if p and p.lower() not in stopwords and len(p) > 2]


def inferir_titulo(row: pd.Series) -> str:
    """Devuelve título limpio o lo infiere del slug."""
    if row.get("titulo") and str(row["titulo"]) not in ["", "nan"]:
        return str(row["titulo"]).strip()
    palabras = extraer_slug_palabras(str(row["url"]))
    return " ".join(palabras[:6]).title() if palabras else str(row["url"])


def inferir_tipo(row: pd.Series) -> str:
    """Clasifica la URL por tipo."""
    if row.get("tipo") and str(row["tipo"]) not in ["", "nan"]:
        return str(row["tipo"]).lower()

    url = str(row["url"]).lower()
    segmentos = [s for s in url.split("/") if s and s not in ["http:", "https:", ""]]

    # Home
    if len(segmentos) <= 1:
        return "home"

    # Patrones de producto
    if any(p in url for p in ["/producto/", "/product/", "/shop/", "/tienda/", "/item/"]):
        return "producto"

    # Patrones de servicio/landing
    if any(p in url for p in ["/servicio", "/service", "/landing", "/lp/", "/contratar"]):
        return "landing"

    # Patrones de categoría (URLs cortas, 1-2 niveles)
    if len(segmentos) <= 2 and not any(c.isdigit() for c in segmentos[-1]):
        return "categoria"

    # Por defecto: artículo
    return "articulo"


def inferir_volumen(row: pd.Series) -> int:
    """Devuelve volumen numérico o 0."""
    try:
        v = str(row.get("volumen", "")).replace(".", "").replace(",", "")
        return int(float(v)) if v and v != "nan" else 0
    except (ValueError, TypeError):
        return 0


def inferir_autoridad(row: pd.Series) -> int:
    """Devuelve autoridad numérica o 0."""
    try:
        a = str(row.get("autoridad", "")).replace(".", "").replace(",", "")
        return int(float(a)) if a and a != "nan" else 0
    except (ValueError, TypeError):
        return 0


def preparar_inventario(df: pd.DataFrame) -> pd.DataFrame:
    """Enriquece el DataFrame con campos inferidos."""
    df["titulo_limpio"] = df.apply(inferir_titulo, axis=1)
    df["tipo_inferido"] = df.apply(inferir_tipo, axis=1)
    df["volumen_num"] = df.apply(inferir_volumen, axis=1)
    df["autoridad_num"] = df.apply(inferir_autoridad, axis=1)
    df["slug_palabras"] = df["url"].apply(extraer_slug_palabras)
    df["keyword_efectiva"] = df.apply(
        lambda r: str(r["keyword"]).strip() if str(r.get("keyword", "")) not in ["", "nan"]
        else " ".join(r["slug_palabras"][:4]),
        axis=1
    )
    return df


# ══════════════════════════════════════════════════════════
# 3. SELECCIÓN DE MODELO
# ══════════════════════════════════════════════════════════

def elegir_modelo(df: pd.DataFrame, modelo_forzado: str = "auto") -> str:
    """Determina el modelo de arquitectura óptimo."""
    if modelo_forzado != "auto":
        return modelo_forzado

    n = len(df)
    tipos = df["tipo_inferido"].value_counts().to_dict()
    tiene_categorias = tipos.get("categoria", 0) > 0
    n_tipos = len([t for t, c in tipos.items() if c > 0 and t not in ["home"]])

    if n <= 20:
        return "cadena"
    elif n <= 50 and n_tipos <= 2:
        return "hub-and-spoke"
    elif tiene_categorias and n_tipos >= 3:
        return "vertizontal" if n > 50 else "silo"
    else:
        return "hub-and-spoke"


MODELO_DESCRIPCIONES = {
    "hub-and-spoke": "Páginas pilar enlazan hacia artículos de apoyo y viceversa (bidireccional). Ideal para blogs y sitios de contenido.",
    "cadena":        "Enlace lineal de menor volumen → mayor volumen. Concentra autoridad en las URLs más competitivas.",
    "silo":          "Estructura piramidal por categorías temáticas aisladas. Evita canibalización en sitios grandes.",
    "vertizontal":   "Híbrido: silos temáticos aislados + cadena interna en cada silo. Máximo control de autoridad.",
}


# ══════════════════════════════════════════════════════════
# 4. GENERACIÓN DE ANCHOR TEXTS
# ══════════════════════════════════════════════════════════

def generar_anclas(row_destino: pd.Series) -> tuple:
    """
    Genera 3 anchor texts semánticamente distintos para una URL destino.
    Retorna (ancla_exacta, ancla_semantica, ancla_longtail)
    """
    tipo  = row_destino["tipo_inferido"]
    kw    = row_destino["keyword_efectiva"]
    titulo = row_destino["titulo_limpio"]
    palabras = row_destino["slug_palabras"]

    # Construir variantes semánticas
    palabras_titulo = titulo.split()
    kw_palabras = kw.split()

    # — Ancla 1: Exacta / parcial alta —
    ancla1 = kw if kw else titulo[:40]

    # — Ancla 2: Semántica / sinónimo —
    # Combinar palabras del título que NO estén en la kw exacta
    palabras_extra = [p for p in palabras_titulo if p.lower() not in kw.lower() and len(p) > 3]
    if palabras_extra:
        ancla2 = f"{kw} {palabras_extra[0]}".strip()
    else:
        # Rotar el orden de las palabras como variante mínima
        partes = kw_palabras
        ancla2 = " ".join(partes[1:] + partes[:1]) if len(partes) > 1 else f"guía de {kw}"

    # Ajuste por tipo de página
    if tipo == "producto":
        ancla2 = f"{titulo} características"
    elif tipo == "landing":
        ancla2 = f"servicios de {kw}" if kw else f"contratar {titulo}"
    elif tipo == "categoria":
        ancla2 = f"todo sobre {kw}" if kw else f"categoría {titulo}"

    # — Ancla 3: Long-tail descriptivo —
    if tipo == "articulo":
        ancla3 = f"cómo {kw} paso a paso" if kw else f"guía completa de {titulo}"
    elif tipo == "producto":
        ancla3 = f"comprar {titulo} al mejor precio"
    elif tipo == "landing":
        ancla3 = f"contratar {kw} para tu negocio" if kw else f"servicio profesional de {titulo}"
    elif tipo == "categoria":
        ancla3 = f"ver todos los recursos sobre {kw}" if kw else f"explorar {titulo}"
    elif tipo == "home":
        ancla3 = f"inicio — {titulo}"
    else:
        ancla3 = f"aprende más sobre {kw} en esta guía" if kw else f"recursos sobre {titulo}"

    # Verificar que ninguna ancla esté en la lista negra
    for prohibida in ANCLAS_PROHIBIDAS:
        for ancla in [ancla1, ancla2, ancla3]:
            if ancla.lower().strip() == prohibida:
                ancla = f"recurso sobre {kw}"

    return (ancla1[:80], ancla2[:80], ancla3[:120])


# ══════════════════════════════════════════════════════════
# 5. GENERACIÓN DE PARES DE ENLACE
# ══════════════════════════════════════════════════════════

def detectar_clusters(df: pd.DataFrame) -> dict:
    """Agrupa URLs en clusters temáticos por segmento de URL."""
    clusters = {}
    for _, row in df.iterrows():
        url = row["url"]
        segmentos = [s for s in url.replace("https://", "").replace("http://", "")
                     .split("/") if s and "." not in s]
        cluster = segmentos[0] if len(segmentos) > 1 else "general"
        clusters.setdefault(cluster, []).append(row["url"])
    return clusters


def similitud_tematica(palabras_a: list, palabras_b: list) -> float:
    """Score de solapamiento semántico entre dos conjuntos de palabras."""
    if not palabras_a or not palabras_b:
        return 0.0
    set_a, set_b = set(palabras_a), set(palabras_b)
    interseccion = set_a & set_b
    union = set_a | set_b
    return len(interseccion) / len(union) if union else 0.0


def generar_pares_hub_and_spoke(df: pd.DataFrame) -> list:
    """Genera pares para modelo Hub-and-Spoke."""
    pares = []
    # Identificar pilares (categorías, landings, o artículos con mayor volumen)
    pilares = df[df["tipo_inferido"].isin(["categoria", "landing", "home"])].copy()
    articulos = df[df["tipo_inferido"].isin(["articulo", "producto"])].copy()

    if pilares.empty:
        # Si no hay pilares explícitos, usar las URLs con mayor volumen
        top_n = max(1, len(df) // 5)
        pilares = df.nlargest(top_n, "volumen_num")
        articulos = df[~df["url"].isin(pilares["url"])]

    for _, pilar in pilares.iterrows():
        relacionados = []
        for _, art in articulos.iterrows():
            score = similitud_tematica(pilar["slug_palabras"], art["slug_palabras"])
            if score > 0.1:
                relacionados.append((score, art))

        relacionados.sort(reverse=True, key=lambda x: x[0])
        relacionados = relacionados[:6]  # máx 6 artículos por pilar

        for score, art in relacionados:
            prioridad = "Alta" if score > 0.3 else "Media"
            # Apoyo → Pilar
            pares.append({
                "url_origen":     art["url"],
                "titulo_origen":  art["titulo_limpio"],
                "url_destino":    pilar["url"],
                "titulo_destino": pilar["titulo_limpio"],
                "tipo_enlace":    "Apoyo→Pilar",
                "prioridad":      prioridad,
                "donde_insertar": "Cuerpo (párrafo relacionado)",
            })
            # Pilar → Apoyo (bidireccional)
            pares.append({
                "url_origen":     pilar["url"],
                "titulo_origen":  pilar["titulo_limpio"],
                "url_destino":    art["url"],
                "titulo_destino": art["titulo_limpio"],
                "tipo_enlace":    "Pilar→Apoyo",
                "prioridad":      "Media",
                "donde_insertar": "Intro o cuerpo",
            })
    return pares


def generar_pares_cadena(df: pd.DataFrame) -> list:
    """Genera pares para modelo Cadena (menor→mayor volumen)."""
    pares = []
    df_sorted = df.sort_values("volumen_num", ascending=True).reset_index(drop=True)

    for i in range(len(df_sorted) - 1):
        origen = df_sorted.iloc[i]
        destino = df_sorted.iloc[i + 1]

        score = similitud_tematica(origen["slug_palabras"], destino["slug_palabras"])
        # Si no hay similitud suficiente, saltar al siguiente con más similitud
        if score < 0.1:
            for j in range(i + 2, min(i + 5, len(df_sorted))):
                candidato = df_sorted.iloc[j]
                s = similitud_tematica(origen["slug_palabras"], candidato["slug_palabras"])
                if s > score:
                    score = s
                    destino = candidato

        pares.append({
            "url_origen":     origen["url"],
            "titulo_origen":  origen["titulo_limpio"],
            "url_destino":    destino["url"],
            "titulo_destino": destino["titulo_limpio"],
            "tipo_enlace":    "Cadena (↑ volumen)",
            "prioridad":      "Alta" if destino["volumen_num"] > 500 else "Media",
            "donde_insertar": "Intro (primeras 25% del artículo)",
        })
    return pares


def generar_pares_vertizontal(df: pd.DataFrame) -> list:
    """Genera pares para modelo Vertizontal (SILO + cadena interna)."""
    pares = []
    clusters = detectar_clusters(df)

    for cluster_nombre, urls_cluster in clusters.items():
        df_cluster = df[df["url"].isin(urls_cluster)].copy()
        if len(df_cluster) < 2:
            continue

        # Cadena interna del cluster
        pares_cluster = generar_pares_cadena(df_cluster)
        for par in pares_cluster:
            par["tipo_enlace"] = f"Vertizontal [{cluster_nombre}]"
        pares.extend(pares_cluster)

        # Enlace del cluster a la home o categoría padre
        home_df = df[df["tipo_inferido"] == "home"]
        if not home_df.empty:
            home = home_df.iloc[0]
            representante = df_cluster.nlargest(1, "volumen_num").iloc[0]
            pares.append({
                "url_origen":     representante["url"],
                "titulo_origen":  representante["titulo_limpio"],
                "url_destino":    home["url"],
                "titulo_destino": home["titulo_limpio"],
                "tipo_enlace":    "Cluster→Home",
                "prioridad":      "Media",
                "donde_insertar": "Conclusión o breadcrumb",
            })
    return pares


def generar_pares(df: pd.DataFrame, modelo: str) -> list:
    """Despacha al generador de pares según el modelo."""
    if modelo == "cadena":
        pares = generar_pares_cadena(df)
    elif modelo == "silo":
        # SILO usa hub-and-spoke estricto por cluster
        pares = generar_pares_hub_and_spoke(df)
    elif modelo == "vertizontal":
        pares = generar_pares_vertizontal(df)
    else:  # hub-and-spoke y default
        pares = generar_pares_hub_and_spoke(df)

    # Agregar anchor texts a cada par
    url_to_row = {row["url"]: row for _, row in df.iterrows()}
    for par in pares:
        if par["url_destino"] in url_to_row:
            a1, a2, a3 = generar_anclas(url_to_row[par["url_destino"]])
            par["ancla_1_exacta"]   = a1
            par["ancla_2_semantica"] = a2
            par["ancla_3_longtail"] = a3
        else:
            par["ancla_1_exacta"]   = par["titulo_destino"]
            par["ancla_2_semantica"] = par["titulo_destino"]
            par["ancla_3_longtail"] = f"más sobre {par['titulo_destino']}"

    return pares


# ══════════════════════════════════════════════════════════
# 6. ANÁLISIS DE COBERTURA
# ══════════════════════════════════════════════════════════

def analizar_cobertura(df: pd.DataFrame, pares: list) -> pd.DataFrame:
    """Calcula enlaces entrantes y salientes por URL."""
    entrantes = {}
    salientes = {}

    for par in pares:
        salientes[par["url_origen"]] = salientes.get(par["url_origen"], 0) + 1
        entrantes[par["url_destino"]] = entrantes.get(par["url_destino"], 0) + 1

    resumen = []
    for _, row in df.iterrows():
        url = row["url"]
        ent = entrantes.get(url, 0)
        sal = salientes.get(url, 0)
        total = ent + sal

        if ent == 0:
            estado = "🚨 Huérfana"
        elif total < 3:
            estado = "⚠️ Pocos enlaces"
        else:
            estado = "✅ Bien enlazada"

        resumen.append({
            "url":               url,
            "titulo":            row["titulo_limpio"],
            "tipo":              row["tipo_inferido"],
            "enlaces_entrantes": ent,
            "enlaces_salientes": sal,
            "total_enlaces":     total,
            "estado":            estado,
        })
    return pd.DataFrame(resumen)


def detectar_alertas(df_cobertura: pd.DataFrame, pares: list) -> list:
    """Genera lista de alertas priorizadas."""
    alertas = []

    huerfanas = df_cobertura[df_cobertura["estado"] == "🚨 Huérfana"]
    for _, row in huerfanas.iterrows():
        alertas.append({
            "tipo":      "🚨 Página huérfana",
            "url":       row["url"],
            "detalle":   "No recibe ningún enlace interno. Riesgo de no ser indexada.",
            "accion":    "Enlazar desde un artículo del mismo tema.",
        })

    saturadas = df_cobertura[df_cobertura["total_enlaces"] > 44]
    for _, row in saturadas.iterrows():
        alertas.append({
            "tipo":    "⚠️ Posible saturación",
            "url":     row["url"],
            "detalle": f"Tiene {row['total_enlaces']} enlaces (recomendado: máx. 44).",
            "accion":  "Revisar y reducir enlaces menos relevantes.",
        })

    # Anchor texts duplicados hacia la misma URL destino
    anclas_por_destino = {}
    for par in pares:
        dest = par["url_destino"]
        a1 = par.get("ancla_1_exacta", "")
        anclas_por_destino.setdefault(dest, []).append(a1)

    for dest, anclas in anclas_por_destino.items():
        if len(anclas) != len(set(anclas)):
            alertas.append({
                "tipo":    "⚠️ Anchor text repetido",
                "url":     dest,
                "detalle": "Múltiples enlaces usan el mismo Ancla 1 hacia esta URL.",
                "accion":  "Diversificar usando Ancla 2 o Ancla 3 en algunos enlaces.",
            })

    return alertas


# ══════════════════════════════════════════════════════════
# 7. EXPORTACIÓN A EXCEL
# ══════════════════════════════════════════════════════════

def estilo_header(ws, fila=1):
    """Aplica estilo de header a una fila del worksheet."""
    for cell in ws[fila]:
        cell.fill = PatternFill("solid", fgColor=COLORES["header_bg"])
        cell.font = Font(bold=True, color=COLORES["header_font"], size=10)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def estilo_borde(ws):
    """Aplica bordes ligeros a todas las celdas con contenido."""
    borde = Border(
        left=Side(style="thin", color=COLORES["borde"]),
        right=Side(style="thin", color=COLORES["borde"]),
        top=Side(style="thin", color=COLORES["borde"]),
        bottom=Side(style="thin", color=COLORES["borde"]),
    )
    for row in ws.iter_rows():
        for cell in row:
            if cell.value is not None:
                cell.border = borde


def ajustar_anchos(ws, anchos_min: dict = None):
    """Ajusta el ancho de columnas automáticamente."""
    for col_idx, col in enumerate(ws.columns, 1):
        max_len = max((len(str(c.value or "")) for c in col), default=0)
        letra = get_column_letter(col_idx)
        ancho = min(max(max_len + 2, 12), 60)
        if anchos_min and letra in anchos_min:
            ancho = max(ancho, anchos_min[letra])
        ws.column_dimensions[letra].width = ancho


def exportar_excel(pares: list, df_cobertura: pd.DataFrame,
                   alertas: list, modelo: str, output_path: str):
    """Genera el Excel de salida con 4 pestañas."""
    wb = Workbook()

    # ── Pestaña 1: Plan de Interlinking ──────────────────
    ws1 = wb.active
    ws1.title = "Plan_Interlinking"
    ws1.row_dimensions[1].height = 30

    headers1 = [
        "#", "URL Origen", "Título Origen", "URL Destino", "Título Destino",
        "Ancla 1 — Exacta", "Ancla 2 — Semántica", "Ancla 3 — Long-tail",
        "Tipo Enlace", "Prioridad", "Dónde Insertar",
    ]
    ws1.append(headers1)
    estilo_header(ws1)

    colores_prioridad = {
        "Alta":  COLORES["alta_prioridad"],
        "Media": COLORES["media_prioridad"],
        "Baja":  COLORES["baja_prioridad"],
    }

    for i, par in enumerate(pares, 1):
        prioridad = par.get("prioridad", "Media")
        fila = [
            i,
            par.get("url_origen", ""),
            par.get("titulo_origen", ""),
            par.get("url_destino", ""),
            par.get("titulo_destino", ""),
            par.get("ancla_1_exacta", ""),
            par.get("ancla_2_semantica", ""),
            par.get("ancla_3_longtail", ""),
            par.get("tipo_enlace", ""),
            prioridad,
            par.get("donde_insertar", ""),
        ]
        ws1.append(fila)

        color = colores_prioridad.get(prioridad, COLORES["baja_prioridad"])
        fill = PatternFill("solid", fgColor=color)
        for cell in ws1[ws1.max_row]:
            cell.fill = fill
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.font = Font(color=COLORES["texto_oscuro"], size=9)

    estilo_borde(ws1)
    ajustar_anchos(ws1, {"B": 35, "D": 35, "F": 30, "G": 30, "H": 40})

    # Congelar primera fila
    ws1.freeze_panes = "A2"

    # ── Pestaña 2: Resumen URLs ───────────────────────────
    ws2 = wb.create_sheet("Resumen_URLs")
    headers2 = ["URL", "Título", "Tipo", "Entrantes", "Salientes", "Total", "Estado"]
    ws2.append(headers2)
    estilo_header(ws2)

    for _, row in df_cobertura.iterrows():
        ws2.append([
            row["url"], row["titulo"], row["tipo"],
            row["enlaces_entrantes"], row["enlaces_salientes"],
            row["total_enlaces"], row["estado"],
        ])
        last = ws2[ws2.max_row]
        estado = row["estado"]
        if "Huérfana" in estado:
            fill_color = COLORES["alerta_roja"]
        elif "Pocos" in estado:
            fill_color = COLORES["alerta_amarilla"]
        else:
            fill_color = COLORES["baja_prioridad"]

        for cell in last:
            cell.fill = PatternFill("solid", fgColor=fill_color)
            cell.font = Font(color=COLORES["texto_oscuro"], size=9)
            cell.alignment = Alignment(vertical="center")

    estilo_borde(ws2)
    ajustar_anchos(ws2)
    ws2.freeze_panes = "A2"

    # ── Pestaña 3: Alertas ────────────────────────────────
    ws3 = wb.create_sheet("Alertas")
    headers3 = ["Tipo de Alerta", "URL Afectada", "Detalle", "Acción Recomendada"]
    ws3.append(headers3)
    estilo_header(ws3)

    if alertas:
        for alerta in alertas:
            ws3.append([
                alerta["tipo"], alerta["url"],
                alerta["detalle"], alerta["accion"],
            ])
            color = COLORES["alerta_roja"] if "huérfana" in alerta["tipo"].lower() else COLORES["alerta_amarilla"]
            for cell in ws3[ws3.max_row]:
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = Font(color=COLORES["texto_oscuro"], size=9)
                cell.alignment = Alignment(vertical="center", wrap_text=True)
    else:
        ws3.append(["✅ Sin alertas críticas", "", "El plan de interlinking está bien balanceado.", ""])

    estilo_borde(ws3)
    ajustar_anchos(ws3, {"B": 40, "C": 50, "D": 45})

    # ── Pestaña 4: Modelo Aplicado ────────────────────────
    ws4 = wb.create_sheet("Modelo_Aplicado")
    ws4.column_dimensions["A"].width = 80

    titulo_cell = ws4.cell(row=1, column=1, value=f"MODELO APLICADO: {modelo.upper()}")
    titulo_cell.fill = PatternFill("solid", fgColor=COLORES["header_bg"])
    titulo_cell.font = Font(bold=True, color=COLORES["header_font"], size=12)
    titulo_cell.alignment = Alignment(horizontal="center")

    descripcion = MODELO_DESCRIPCIONES.get(modelo, "Modelo personalizado.")
    ws4.cell(row=2, column=1, value=descripcion).font = Font(size=10)

    ws4.cell(row=4, column=1, value="RESUMEN DEL PLAN").font = Font(bold=True, size=10)

    stats = [
        ("Total de URLs procesadas",       len(df_cobertura)),
        ("Total de pares de enlace",        len(pares)),
        ("URLs huérfanas detectadas",       len(df_cobertura[df_cobertura["estado"] == "🚨 Huérfana"])),
        ("URLs bien enlazadas (≥3 enlaces)", len(df_cobertura[df_cobertura["total_enlaces"] >= 3])),
        ("Total de alertas",               len(alertas)),
    ]

    for idx, (label, valor) in enumerate(stats, 5):
        ws4.cell(row=idx, column=1, value=f"  {label}:  {valor}").font = Font(size=10)

    ws4.cell(row=11, column=1, value="FLUJO DE AUTORIDAD").font = Font(bold=True, size=10)

    diagramas = {
        "hub-and-spoke": "  [PILAR] ←→ [Apoyo 1]\n  [PILAR] ←→ [Apoyo 2]\n  [PILAR] ←→ [Apoyo 3]",
        "cadena":        "  [Long-tail] → [Mid-tail] → [HEAD/Pilar]\n  menor vol.    med. vol.    mayor vol.",
        "silo":          "  [HOME]\n   ├── [SILO A] → [Sub A1] → [Art A1]\n   └── [SILO B] → [Sub B1] → [Art B1]",
        "vertizontal":   "  [SILO A aislado]  +  cadena interna:\n  [art. long-tail] → [art. mid] → [pilar A]",
    }
    diagrama = diagramas.get(modelo, "")
    celda_diagrama = ws4.cell(row=12, column=1, value=diagrama)
    celda_diagrama.font = Font(name="Courier New", size=9, color=COLORES["texto_gris"])
    celda_diagrama.alignment = Alignment(wrap_text=True, vertical="top")
    ws4.row_dimensions[12].height = 60

    wb.save(output_path)


# ══════════════════════════════════════════════════════════
# 8. PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(
        description="Interlinking Builder — Genera plan de enlazado interno SEO",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--input",  "-i", required=True, help="Archivo CSV o Excel con URLs")
    parser.add_argument("--output", "-o", default=None,  help="Archivo Excel de salida (opcional)")
    parser.add_argument("--modelo", "-m", default="auto",
                        choices=["auto", "hub-and-spoke", "cadena", "silo", "vertizontal"],
                        help="Modelo de arquitectura de interlinking")
    args = parser.parse_args()

    # Validar input
    if not os.path.exists(args.input):
        print(f"❌ Archivo no encontrado: {args.input}")
        sys.exit(1)

    # Output por defecto
    nombre_base = Path(args.input).stem
    output_path = args.output or f"{nombre_base}_interlinking.xlsx"

    print(f"\n{'═'*55}")
    print(f"  INTERLINKING BUILDER")
    print(f"{'═'*55}")
    print(f"  Input:   {args.input}")
    print(f"  Output:  {output_path}")
    print(f"  Modelo:  {args.modelo}")
    print(f"{'═'*55}\n")

    # ── Pipeline ──────────────────────────────────────────
    print("📂 Leyendo archivo...")
    df = leer_archivo(args.input)
    df = normalizar_columnas(df)
    print(f"   → {len(df)} URLs detectadas")

    print("🔍 Analizando e infiriendo datos...")
    df = preparar_inventario(df)

    modelo = elegir_modelo(df, args.modelo)
    print(f"🏗️  Modelo seleccionado: {modelo.upper()}")
    print(f"   → {MODELO_DESCRIPCIONES[modelo]}")

    print("🔗 Generando pares de enlace...")
    pares = generar_pares(df, modelo)
    print(f"   → {len(pares)} pares generados")

    print("📊 Analizando cobertura...")
    df_cobertura = analizar_cobertura(df, pares)
    huerfanas = len(df_cobertura[df_cobertura["estado"] == "🚨 Huérfana"])
    bien_enlazadas = len(df_cobertura[df_cobertura["estado"] == "✅ Bien enlazada"])
    print(f"   → {bien_enlazadas} URLs bien enlazadas")
    if huerfanas > 0:
        print(f"   ⚠️  {huerfanas} URLs huérfanas detectadas")

    print("⚠️  Generando alertas...")
    alertas = detectar_alertas(df_cobertura, pares)
    print(f"   → {len(alertas)} alertas")

    print("💾 Exportando Excel...")
    exportar_excel(pares, df_cobertura, alertas, modelo, output_path)

    print(f"\n{'═'*55}")
    print(f"  ✅ Listo: {output_path}")
    print(f"{'═'*55}")
    print(f"\n  RESUMEN:")
    print(f"  • {len(df)} URLs procesadas")
    print(f"  • {len(pares)} pares de enlace generados")
    print(f"  • {len(alertas)} alertas")
    print(f"  • {huerfanas} páginas huérfanas")
    print(f"\n  Abre {output_path} en Excel para ver el plan completo.\n")


if __name__ == "__main__":
    main()
