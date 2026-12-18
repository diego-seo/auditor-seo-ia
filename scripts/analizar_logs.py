"""Analiza logs de acceso del servidor para saber si los bots de IA y de búsqueda
llegan a las páginas y qué reciben.

Responde las dos preguntas de la fase de acceso:
  1. ¿Los bots llegan a las money pages?
  2. ¿Reciben una página normal o un bloqueo/error?

Verifica que cada visita sea auténtica comparando la IP con las listas oficiales
que publica cada empresa (cualquiera puede hacerse pasar por GPTBot).

Solo usa la biblioteca estándar de Python. Los logs no salen del computador:
lo único que se descarga son las listas públicas de IP de los bots.

Uso:
  py scripts/analizar_logs.py --logs "Proyectos/<dominio>/logs" \
      --money-pages "Proyectos/<dominio>/datos/money-pages-AAAAMMDD.csv" \
      --salida "Proyectos/<dominio>/datos"

Opciones:
  --sin-red     No descarga las listas de IP (las visitas quedan como "no verificadas").
  --cache DIR   Carpeta donde guardar/leer las listas de IP descargadas.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import ipaddress
import json
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

# --------------------------------------------------------------------------
# Bots que interesan. El orden importa: se comprueba de arriba abajo y gana
# el primero cuyo patrón aparezca en el user agent.
# --------------------------------------------------------------------------
BOTS = [
    # nombre, patrón en el user agent, empresa, tipo, URL de la lista oficial de IP
    ("OAI-SearchBot", "oai-searchbot", "OpenAI (ChatGPT)", "búsqueda", "https://openai.com/searchbot.json"),
    ("ChatGPT-User", "chatgpt-user", "OpenAI (ChatGPT)", "usuario", "https://openai.com/chatgpt-user.json"),
    ("GPTBot", "gptbot", "OpenAI (ChatGPT)", "entrenamiento", "https://openai.com/gptbot.json"),
    ("Claude-SearchBot", "claude-searchbot", "Anthropic (Claude)", "búsqueda", "https://claude.com/crawling/bots.json"),
    ("Claude-User", "claude-user", "Anthropic (Claude)", "usuario", "https://claude.com/crawling/bots.json"),
    ("ClaudeBot", "claudebot", "Anthropic (Claude)", "entrenamiento", "https://claude.com/crawling/bots.json"),
    ("Googlebot", "googlebot", "Google (buscador, AI Overviews, Gemini)", "búsqueda",
     "https://developers.google.com/static/crawling/ipranges/common-crawlers.json"),
    ("bingbot", "bingbot", "Microsoft (Bing, usado por ChatGPT y Copilot)", "búsqueda",
     "https://www.bing.com/toolbox/bingbot.json"),
]

# Formato "combined" de Apache/Nginx, con un posible prefijo de host virtual
# (por ejemplo "www.ejemplo.com:443 1.2.3.4 - - [...] ...").
LINEA_RE = re.compile(
    r'^(?:\S+\s+)??'                       # host virtual opcional
    r'(?P<ip>[0-9a-fA-F:.]+)\s+\S+\s+\S+\s+'
    r'\[(?P<fecha>[^\]]+)\]\s+'
    r'"(?P<peticion>[^"]*)"\s+'
    r'(?P<codigo>\d{3})\s+\S+'
    r'(?:\s+"(?P<referer>[^"]*)"\s+"(?P<ua>[^"]*)")?'
)

ESTADOS_BLOQUEO = {401, 403, 429}


# --------------------------------------------------------------------------
# Listas de IP
# --------------------------------------------------------------------------
def descargar_lista(url: str, cache: Path | None) -> list:
    """Devuelve las redes de una lista oficial. Usa la caché si la descarga falla."""
    archivo_cache = None
    if cache:
        cache.mkdir(parents=True, exist_ok=True)
        archivo_cache = cache / (re.sub(r"[^a-zA-Z0-9]+", "_", url) + ".json")
    datos = None
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (auditor-seo)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            datos = json.loads(r.read().decode("utf-8"))
        if archivo_cache:
            archivo_cache.write_text(json.dumps(datos), encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        if archivo_cache and archivo_cache.exists():
            datos = json.loads(archivo_cache.read_text(encoding="utf-8"))
            print(f"  Aviso: no se pudo descargar {url} ({e}); uso la copia guardada.")
        else:
            print(f"  Aviso: no se pudo descargar {url} ({e}); esas visitas quedan sin verificar.")
            return []
    redes = []
    for p in datos.get("prefixes", []):
        pref = p.get("ipv4Prefix") or p.get("ipv6Prefix")
        if pref:
            try:
                redes.append(ipaddress.ip_network(pref, strict=False))
            except ValueError:
                pass
    return redes


def ip_en_redes(ip: str, redes: list) -> bool:
    try:
        direccion = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return any(direccion.version == red.version and direccion in red for red in redes)


# --------------------------------------------------------------------------
# Lectura de logs
# --------------------------------------------------------------------------
def archivos_de_log(ruta: Path) -> list[Path]:
    if ruta.is_file():
        return [ruta]
    return sorted(p for p in ruta.rglob("*") if p.is_file() and not p.name.startswith("."))


def abrir(archivo: Path):
    if archivo.suffix == ".gz":
        return gzip.open(archivo, "rt", encoding="utf-8", errors="replace")
    return open(archivo, "r", encoding="utf-8", errors="replace")


def identificar_bot(ua: str):
    ua_min = ua.lower()
    for bot in BOTS:
        if bot[1] in ua_min:
            return bot
    return None


def normalizar_ruta(url: str) -> str:
    """Convierte una URL o ruta en una ruta comparable: sin dominio, sin query, sin / final."""
    url = url.strip()
    if not url:
        return ""
    partes = urlsplit(url if "://" in url else "http://x" + (url if url.startswith("/") else "/" + url))
    ruta = partes.path or "/"
    if len(ruta) > 1:
        ruta = ruta.rstrip("/")
    return ruta.lower()


def leer_money_pages(ruta: Path | None) -> dict[str, str]:
    """Devuelve {ruta_normalizada: url_original}. Busca una columna url/URL/página."""
    if not ruta:
        return {}
    if not ruta.exists():
        print(f"  Aviso: no existe {ruta}; sigo sin money pages.")
        return {}
    resultado = {}
    with open(ruta, "r", encoding="utf-8-sig", newline="") as f:
        lector = csv.DictReader(f)
        columnas = {c.lower().strip(): c for c in (lector.fieldnames or [])}
        col = next((columnas[c] for c in ("url", "url que lo cubre", "página", "pagina", "money page") if c in columnas), None)
        if not col:
            print(f"  Aviso: {ruta} no tiene columna 'url'; sigo sin money pages.")
            return {}
        for fila in lector:
            url = (fila.get(col) or "").strip()
            if url:
                resultado[normalizar_ruta(url)] = url
    return resultado


def parsear_fecha(texto: str):
    try:
        return datetime.strptime(texto.split()[0], "%d/%b/%Y:%H:%M:%S")
    except (ValueError, IndexError):
        return None


# --------------------------------------------------------------------------
# Análisis
# --------------------------------------------------------------------------
def categoria_codigo(codigo: int) -> str:
    if 200 <= codigo < 300:
        return "2xx"
    if 300 <= codigo < 400:
        return "3xx"
    if codigo in ESTADOS_BLOQUEO:
        return "bloqueo"
    if codigo == 404 or codigo == 410:
        return "404"
    if 400 <= codigo < 500:
        return "4xx"
    return "5xx"


def veredicto(st: dict, hay_money_pages: bool) -> str:
    total = st["visitas"]
    if total == 0:
        return "No aparece"
    malos = st["codigos"]["bloqueo"] + st["codigos"]["5xx"]
    if malos / total >= 0.5:
        return "Bloqueado"
    if hay_money_pages and not st["money_visitadas"]:
        return "No llega a las money pages"
    return "Llega y recibe la página"


def analizar(args) -> int:
    ruta_logs = Path(args.logs)
    if not ruta_logs.exists():
        print(f"No existe la ruta de logs: {ruta_logs}")
        print("Resultado: SIN DATOS (no se entregaron logs). No dar el acceso por limpio.")
        return 2

    archivos = archivos_de_log(ruta_logs)
    if not archivos:
        print(f"La carpeta {ruta_logs} está vacía.")
        print("Resultado: SIN DATOS (no se entregaron logs). No dar el acceso por limpio.")
        return 2

    money = leer_money_pages(Path(args.money_pages) if args.money_pages else None)
    cache = Path(args.cache) if args.cache else None

    # Listas oficiales (una descarga por URL distinta)
    redes_por_url: dict[str, list] = {}
    if not args.sin_red:
        print("Descargando listas oficiales de IP de los bots...")
        for url in sorted({b[4] for b in BOTS}):
            redes_por_url[url] = descargar_lista(url, cache)

    # Contadores
    stats = {}
    for b in BOTS:
        stats[b[0]] = {
            "empresa": b[2], "tipo": b[3], "visitas": 0, "falsas": 0, "sin_verificar": 0,
            "codigos": Counter(), "money_visitadas": set(), "rutas": defaultdict(Counter),
        }
    lineas_total = lineas_validas = lineas_sin_ua = 0
    fecha_min = fecha_max = None

    for archivo in archivos:
        try:
            with abrir(archivo) as f:
                for linea in f:
                    lineas_total += 1
                    m = LINEA_RE.match(linea)
                    if not m:
                        continue
                    lineas_validas += 1
                    ua = m.group("ua")
                    if ua is None:
                        lineas_sin_ua += 1
                        continue
                    fecha = parsear_fecha(m.group("fecha"))
                    if fecha:
                        fecha_min = fecha if not fecha_min or fecha < fecha_min else fecha_min
                        fecha_max = fecha if not fecha_max or fecha > fecha_max else fecha_max
                    bot = identificar_bot(ua)
                    if not bot:
                        continue
                    st = stats[bot[0]]
                    redes = redes_por_url.get(bot[4])
                    if not redes:
                        autentico = None  # sin lista: no verificable
                    else:
                        autentico = ip_en_redes(m.group("ip"), redes)
                    if autentico is False:
                        st["falsas"] += 1
                        continue
                    if autentico is None:
                        st["sin_verificar"] += 1
                    partes = m.group("peticion").split()
                    ruta = normalizar_ruta(partes[1]) if len(partes) >= 2 else ""
                    codigo = int(m.group("codigo"))
                    cat = categoria_codigo(codigo)
                    st["visitas"] += 1
                    st["codigos"][cat] += 1
                    st["rutas"][ruta][codigo] += 1
                    if ruta in money:
                        st["money_visitadas"].add(ruta)
        except OSError as e:
            print(f"  Aviso: no se pudo leer {archivo}: {e}")

    if lineas_validas == 0:
        print("No reconocí ninguna línea con formato de log de acceso (Apache/Nginx 'combined').")
        print("Comprueba que es el log de ACCESO (no el de errores). Si el hosting usa otro formato,")
        print("enséñale al agente las primeras líneas para adaptarlo.")
        return 3

    # ------------------------------------------------------------------
    # Salidas
    # ------------------------------------------------------------------
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    sello = datetime.now().strftime("%Y%m%d")

    detalle = salida / f"logs-bots-detalle-{sello}.csv"
    with open(detalle, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Bot", "Empresa", "Tipo", "Ruta", "Es money page", "Visitas", "Códigos de respuesta"])
        for nombre, st in stats.items():
            for ruta, cods in sorted(st["rutas"].items(), key=lambda x: -sum(x[1].values())):
                w.writerow([
                    nombre, st["empresa"], st["tipo"], ruta, "sí" if ruta in money else "no",
                    sum(cods.values()), "; ".join(f"{c}×{n}" for c, n in sorted(cods.items())),
                ])

    resumen = {
        "fecha_analisis": datetime.now().isoformat(timespec="seconds"),
        "archivos": [str(a) for a in archivos],
        "periodo": {
            "desde": fecha_min.isoformat() if fecha_min else None,
            "hasta": fecha_max.isoformat() if fecha_max else None,
            "dias": ((fecha_max - fecha_min).days + 1) if fecha_min and fecha_max else None,
        },
        "lineas": {"total": lineas_total, "reconocidas": lineas_validas, "sin_user_agent": lineas_sin_ua},
        "verificacion_ip": "no realizada (--sin-red)" if args.sin_red else "listas oficiales",
        "money_pages": len(money),
        "bots": {},
    }
    for nombre, st in stats.items():
        money_no = sorted(set(money) - st["money_visitadas"])
        resumen["bots"][nombre] = {
            "empresa": st["empresa"],
            "tipo": st["tipo"],
            "visitas_autenticas": st["visitas"] - st["sin_verificar"],
            "visitas_sin_verificar": st["sin_verificar"],
            "visitas_falsas": st["falsas"],
            "respuestas": dict(st["codigos"]),
            "money_pages_visitadas": [money[r] for r in sorted(st["money_visitadas"])],
            "money_pages_no_visitadas": [money[r] for r in money_no],
            "veredicto": veredicto(st, bool(money)),
        }
    archivo_resumen = salida / f"logs-bots-resumen-{sello}.json"
    archivo_resumen.write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")

    # Resumen en pantalla
    p = resumen["periodo"]
    print()
    print(f"Líneas leídas: {lineas_total:,} (reconocidas: {lineas_validas:,}) en {len(archivos)} archivo(s)")
    if p["dias"]:
        print(f"Periodo: {p['desde'][:10]} a {p['hasta'][:10]} ({p['dias']} días)")
        if p["dias"] < 7:
            print("  Aviso: periodo corto (menos de 7 días); los bots que pasan poco pueden no aparecer.")
    if lineas_sin_ua and lineas_sin_ua == lineas_validas:
        print("  Aviso: el log no incluye el user agent (formato 'common'); no se pueden identificar bots.")
    print()
    print(f"{'Bot':<18}{'Tipo':<15}{'Auténticas':>11}{'Falsas':>8}  Veredicto")
    for nombre, b in resumen["bots"].items():
        aut = b["visitas_autenticas"] + b["visitas_sin_verificar"]
        marca = " (sin verificar)" if b["visitas_sin_verificar"] else ""
        print(f"{nombre:<18}{b['tipo']:<15}{aut:>11}{b['visitas_falsas']:>8}  {b['veredicto']}{marca}")
    print()
    print(f"Detalle: {detalle}")
    print(f"Resumen: {archivo_resumen}")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Analiza logs de acceso: bots de IA y de búsqueda.")
    parser.add_argument("--logs", required=True, help="Archivo o carpeta con los logs (.log, .gz)")
    parser.add_argument("--money-pages", help="CSV con una columna 'url' de las money pages")
    parser.add_argument("--salida", required=True, help="Carpeta donde escribir los resultados")
    parser.add_argument("--cache", help="Carpeta para guardar las listas de IP descargadas")
    parser.add_argument("--sin-red", action="store_true", help="No descargar listas de IP")
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    sys.exit(analizar(args))


if __name__ == "__main__":
    main()
