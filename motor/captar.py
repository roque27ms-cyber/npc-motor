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


# Fuentes oficiales: la empresa, la plataforma o el organizador (no medios). Solo estas se citan y se enlazan.
OFICIALES = {
    "playstation.com": "PlayStation", "sony.com": "Sony", "xbox.com": "Xbox", "microsoft.com": "Microsoft",
    "nintendo.com": "Nintendo", "nintendo.co.jp": "Nintendo", "nintendo.es": "Nintendo", "nintendo-europe.com": "Nintendo",
    "pokemon.com": "Pokémon", "pokemon.co.jp": "Pokémon", "ea.com": "EA", "ubisoft.com": "Ubisoft",
    "rockstargames.com": "Rockstar Games", "take2games.com": "Take-Two", "2k.com": "2K",
    "riotgames.com": "Riot Games", "leagueoflegends.com": "League of Legends", "playvalorant.com": "Valorant",
    "lolesports.com": "LoL Esports", "valorantesports.com": "Valorant Esports",
    "capcom.com": "Capcom", "capcom-games.com": "Capcom", "capcomusa.com": "Capcom", "streetfighter.com": "Street Fighter",
    "capcomprotour.com": "Capcom Pro Tour", "bandainamcoent.com": "Bandai Namco", "bandainamcoent.co.jp": "Bandai Namco",
    "tekken.com": "Tekken", "sega.com": "SEGA", "sega.jp": "SEGA", "atlus.com": "Atlus", "square-enix.com": "Square Enix",
    "square-enix-games.com": "Square Enix", "konami.com": "Konami", "epicgames.com": "Epic Games", "fortnite.com": "Fortnite",
    "activision.com": "Activision", "callofduty.com": "Call of Duty", "blizzard.com": "Blizzard", "battle.net": "Blizzard",
    "bethesda.net": "Bethesda", "steampowered.com": "Steam", "steamcommunity.com": "Steam",
    "valvesoftware.com": "Valve", "counter-strike.net": "Counter-Strike", "wbgames.com": "WB Games",
    "cdprojekt.com": "CD PROJEKT", "cdprojektred.com": "CD PROJEKT RED", "bungie.net": "Bungie",
    "minecraft.net": "Minecraft", "mojang.com": "Mojang", "arcsystemworks.jp": "Arc System Works",
    "snk-corp.co.jp": "SNK", "garena.com": "Garena", "ff.garena.com": "Free Fire", "krafton.com": "Krafton",
    "pubg.com": "PUBG", "supercell.com": "Supercell", "hoyoverse.com": "HoYoverse", "embark-studios.com": "Embark Studios",
    "evo.gg": "Evo", "pgl.ro": "PGL", "pglesports.com": "PGL", "blast.tv": "BLAST", "eslgaming.com": "ESL",
    "esl.com": "ESL", "eslfaceitgroup.com": "ESL FACEIT Group", "esportsworldcup.com": "Esports World Cup",
    "thegameawards.com": "The Game Awards",
    # Liquipedia no es un medio: es la base de datos de referencia de los esports (resultados, estadísticas,
    # perfiles de jugadores y equipos, y eventos). Se cita como fuente de datos.
    "liquipedia.net": "Liquipedia",
}


def dominio(url):
    return urlparse(url or "").netloc.lower().split(":")[0].removeprefix("www.")


def nombre_oficial(url, fuente=""):
    """Nombre de la empresa si el enlace es de una fuente oficial; None si es un medio.
    Los canales de YouTube de fuentes.json marcados «(YouTube)» y tipo primaria son oficiales."""
    d = dominio(url)
    if d in ("youtube.com", "youtu.be", "m.youtube.com"):
        return fuente.replace("(YouTube)", "").strip() if fuente.endswith("(YouTube)") else None
    for k, v in OFICIALES.items():
        if d == k or d.endswith("." + k):
            return v
    return None


def id_youtube(url):
    m = re.search(r"(?:youtube\.com/(?:watch\?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{11})", url or "")
    return m.group(1) if m else None


def analizar_articulo(url, maximo=6000):
    """Texto principal (párrafos), imagen og:image, enlaces oficiales citados y videos de YouTube del artículo."""
    url = enlace_real(url)
    vacio = {"texto": "", "og": None, "oficiales": [], "videos": []}
    for intento in range(2):
        try:
            r = requests.get(url, headers=UA, timeout=25)
            if r.status_code == 200:
                break
        except requests.RequestException:
            pass
        time.sleep(2)
    else:
        return vacio
    h = r.text
    og = re.search(r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)', h) or \
        re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image', h)
    cuerpo = re.sub(r"(?is)<(script|style|nav|footer|header|aside|form)[^>]*>.*?</\1>", " ", h)
    parrafos_html = [p for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", cuerpo) if len(limpiar(p, 2000)) > 60]
    texto = " ".join(limpiar(p, 2000) for p in parrafos_html)[:maximo]
    oficiales, vistos = [], set()
    for p in parrafos_html:  # solo enlaces dentro del texto del artículo (no menús ni anuncios)
        for link in re.findall(r'href=["\'](https?://[^"\'#]+)', p):
            link = html.unescape(link)
            nombre = nombre_oficial(link)
            if nombre and link not in vistos and dominio(link) != dominio(url):
                vistos.add(link)
                oficiales.append({"fuente": nombre, "link": link})
    videos = []
    for v in re.findall(r'<iframe[^>]+src=["\']([^"\']+)', h):
        vid = id_youtube(html.unescape(v))
        if vid and vid not in videos:
            videos.append(vid)
    return {"texto": texto, "og": html.unescape(og.group(1)) if og else None,
            "oficiales": oficiales[:4], "videos": videos[:2]}


def texto_articulo(url, maximo=6000):
    a = analizar_articulo(url, maximo)
    return a["texto"], a["og"]
