"""Captación: lee todas las fuentes RSS de fuentes.json y devuelve noticias normalizadas.

Si una fuente falla, se anota en la salud y el motor sigue con las demás.
"""
import html
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

import feedparser
import requests

UTC = timezone.utc
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0 Safari/537.36", "Accept": "application/rss+xml, application/xml, text/xml, */*"}
RAIZ = os.path.join(os.path.dirname(__file__), "..")


def fuentes():
    return json.load(open(os.path.join(RAIZ, "fuentes.json"), encoding="utf-8"))["fuentes"]


def limpiar(texto, maximo=600):
    t = html.unescape(re.sub(r"<[^>]+>", " ", texto or ""))
    t = re.sub(r"\s+", " ", t).strip()
    return t[:maximo]


def _fecha(e):
    for k in ("published_parsed", "updated_parsed"):
        v = e.get(k)
        if v:
            try:
                return datetime(*v[:6], tzinfo=UTC)
            except (TypeError, ValueError):
                pass
    return None


def _imagen(e):
    for k in ("media_content", "media_thumbnail"):
        for m in e.get(k) or []:
            if m.get("url"):
                return m["url"]
    for l in e.get("links") or []:
        if l.get("rel") == "enclosure" and str(l.get("type", "")).startswith("image"):
            return l.get("href")
    m = re.search(r'<img[^>]+src="([^"]+)"', e.get("summary", "") or "")
    return m.group(1) if m else None


def _leer(f, desde):
    try:
        r = requests.get(f["url"], headers=UA, timeout=25)
        if r.status_code != 200:
            return f, [], f"HTTP {r.status_code}"
        d = feedparser.parse(r.content)
    except requests.RequestException as e:
        return f, [], e.__class__.__name__
    if not d.entries:
        return f, [], "sin noticias"
    out = []
    for e in d.entries[:60]:
        fecha = _fecha(e)
        if fecha and fecha < desde:
            continue
        titulo = limpiar(e.get("title"), 300)
        link = e.get("link")
        if not titulo or not link:
            continue
        fuente = f["nombre"]
        if f["tipo"] == "google":
            # Google News trae «Titular - Medio»: el medio real es la fuente.
            src = (e.get("source") or {}).get("title")
            if src:
                fuente = src
                titulo = re.sub(r"\s+-\s+" + re.escape(src) + r"$", "", titulo)
        out.append({
            "titulo": titulo,
            "link": link,
            "fuente": fuente,
            "dominio": urlparse(link).netloc.replace("www.", ""),
            "tipo": f["tipo"],
            "idioma": f["idioma"],
            "fecha": (fecha or datetime.now(UTC)).isoformat(timespec="minutes"),
            "resumen": limpiar(e.get("summary") or e.get("description")),
            "imagen": _imagen(e),
        })
    return f, out, None


def captar(horas=36):
    """Noticias de las últimas `horas`, más el estado de cada fuente."""
    desde = datetime.now(UTC) - timedelta(hours=horas)
    noticias, salud = [], []
    with ThreadPoolExecutor(max_workers=12) as ex:
        for f, items, error in ex.map(lambda x: _leer(x, desde), fuentes()):
            salud.append({"fuente": f["nombre"], "tipo": f["tipo"], "ok": error is None, "error": error,
                          "noticias": len(items)})
            noticias.extend(items)
    # sin repetidos por enlace
    vistos, unicas = set(), []
    for n in noticias:
        if n["link"] not in vistos:
            vistos.add(n["link"])
            unicas.append(n)
    return unicas, salud


def enlace_real(url):
    """Los enlaces de Google News son redirecciones: devuelve la URL del medio (o la misma si no se pudo)."""
    if "news.google.com" not in url:
        return url
    try:
        from googlenewsdecoder import gnewsdecoder
        r = gnewsdecoder(url, interval=1)
        if r.get("status") and r.get("decoded_url"):
            return r["decoded_url"]
    except Exception:
        pass
    return url


def imagen_valida(url):
    """Descarta logos y miniaturas: Google News, gstatic, imágenes de menos de 600 px."""
    if not url or re.search(r"googleusercontent|gstatic|google\.com|logo|favicon|avatar", url, re.I):
        return False
    m = re.search(r"[=-]w(\d+)|[?&]w=(\d+)|-(\d+)x\d+\.", url)
    ancho = next((int(g) for g in (m.groups() if m else []) if g), None)
    return ancho is None or ancho >= 600


def texto_articulo(url, maximo=6000):
    """Texto principal de un artículo (párrafos), para darle más detalle a la redacción."""
    url = enlace_real(url)
    for intento in range(2):
        try:
            r = requests.get(url, headers=UA, timeout=25)
            if r.status_code == 200:
                break
        except requests.RequestException:
            pass
        time.sleep(2)
    else:
        return "", None
    h = r.text
    og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', h) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', h)
    h = re.sub(r"(?is)<(script|style|nav|footer|header|aside|form)[^>]*>.*?</\1>", " ", h)
    parrafos = [limpiar(p, 2000) for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", h)]
    parrafos = [p for p in parrafos if len(p) > 60]
    return " ".join(parrafos)[:maximo], (html.unescape(og.group(1)) if og else None)
