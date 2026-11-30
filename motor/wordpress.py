"""Publicación en npclatino.com por la API de WordPress (contraseña de aplicación)."""
import base64
import os
import re

import requests

SITIO = os.environ.get("NPC_WP_URL", "https://npclatino.com").rstrip("/")
USUARIO = os.environ.get("NPC_WP_USUARIO", "").strip()
CLAVE = os.environ.get("NPC_WP_CLAVE", "").strip()
ESTADO = os.environ.get("NPC_WP_ESTADO", "draft")  # draft = borrador para que lo revises; publish = directo
CATEGORIAS = {"noticias": 181, "esports": 149}
UA = {"User-Agent": "NPC Latino motor"}


def disponible():
    return bool(USUARIO and CLAVE)


def _auth():
    t = base64.b64encode(f"{USUARIO}:{CLAVE}".encode()).decode()
    return {"Authorization": f"Basic {t}", **UA}


def titulos_recientes(n=100):
    """Titulares ya publicados (no hace falta clave): para no repetir temas."""
    try:
        r = requests.get(f"{SITIO}/wp-json/wp/v2/posts", params={"per_page": n, "_fields": "title"},
                         headers=UA, timeout=30)
        r.raise_for_status()
        return [re.sub(r"<[^>]+>|&#\d+;", "", p["title"]["rendered"]) for p in r.json()]
    except (requests.RequestException, ValueError, KeyError):
        return []


def subir_imagen(png, nombre, alt):
    r = requests.post(f"{SITIO}/wp-json/wp/v2/media", data=png, timeout=90,
                      headers={**_auth(), "Content-Type": "image/png",
                               "Content-Disposition": f'attachment; filename="{nombre}"'})
    r.raise_for_status()
    m = r.json()
    requests.post(f"{SITIO}/wp-json/wp/v2/media/{m['id']}", json={"alt_text": alt}, headers=_auth(), timeout=30)
    return m["id"], m.get("source_url")


def enlace_interno(frase):
    """Una nota ya publicada de npclatino.com relacionada con la frase clave (para el enlace interno de Yoast)."""
    for q in (frase, " ".join(frase.split()[:2]), frase.split()[0] if frase else ""):
        if not q:
            continue
        try:
            r = requests.get(f"{SITIO}/wp-json/wp/v2/posts", params={"search": q, "per_page": 1, "_fields": "link,title"},
                             headers=UA, timeout=30)
            if r.status_code == 200 and r.json():
                p = r.json()[0]
                return p["link"], re.sub(r"<[^>]+>|&#\d+;", "", p["title"]["rendered"])
        except (requests.RequestException, ValueError, KeyError):
            pass
    return None, None


def crear_entrada(nota, media_id=None):
    cats = [CATEGORIAS["noticias"]] + ([CATEGORIAS["esports"]] if nota.get("es_esports") else [])
    fuentes = "".join(f'<li><a href="{f["link"]}" rel="nofollow noopener" target="_blank">{f["fuente"]}</a></li>'
                      for f in nota.get("fuentes", []))
    link, titulo = enlace_interno(nota.get("frase_clave", ""))
    interno = f'<p>Te puede interesar: <a href="{link}">{titulo}</a></p>' if link else ""
    cuerpo = nota["cuerpo_html"] + interno + (f"<h2>Fuentes</h2><ul>{fuentes}</ul>" if fuentes else "")
    datos = {"title": nota["titulo"], "slug": nota.get("slug") or None, "content": cuerpo,
             "excerpt": nota["extracto"], "status": ESTADO, "categories": cats,
             "meta": {"_yoast_wpseo_focuskw": nota.get("frase_clave", ""),
                      "_yoast_wpseo_title": nota.get("titulo_seo", ""),
                      "_yoast_wpseo_metadesc": nota.get("meta_descripcion", "")}}
    if media_id:
        datos["featured_media"] = media_id
    r = requests.post(f"{SITIO}/wp-json/wp/v2/posts", json=datos, headers=_auth(), timeout=60)
    r.raise_for_status()
    p = r.json()
    return p["id"], p.get("link"), f"{SITIO}/wp-admin/post.php?post={p['id']}&action=edit"
