"""Publicación en Instagram (@npclatino) con la API Graph de Meta.

Usa un token de usuario del sistema del portfolio NPC Latino (no caduca), guardado en el secreto NPC_IG_TOKEN.
Flujo oficial: crear contenedor con image_url + caption -> esperar FINISHED -> media_publish.
"""
import json
import os
import time

import requests

TOKEN = os.environ.get("NPC_IG_TOKEN", "").strip()
IG_ID = os.environ.get("NPC_IG_ID", "17841462140805075").strip()  # @npclatino
API = "https://graph.facebook.com/v23.0"


def disponible():
    return bool(TOKEN and IG_ID)


def _req(metodo, ruta, **datos):
    datos["access_token"] = TOKEN
    r = getattr(requests, metodo)(f"{API}/{ruta}", data=datos if metodo == "post" else None,
                                  params=datos if metodo == "get" else None, timeout=60)
    j = r.json()
    if "error" in j:
        e = j["error"]
        raise RuntimeError(f"Instagram {e.get('code')}: {e.get('error_user_msg') or e.get('message')}")
    return j


def cuenta():
    return _req("get", IG_ID, fields="username,media_count")


def _colab(colaboradores):
    """Parámetro de colaboradores de Meta (máx. 5 usuarios, sin @; Meta subió el límite de 3 a 5)."""
    c = [x.strip().lstrip("@") for x in (colaboradores or []) if x and x.strip()][:5]
    return {"collaborators": json.dumps(c)} if c else {}


def publicar(image_url, caption, colaboradores=None):
    """Publica una foto en el feed. Devuelve el enlace permanente."""
    if not image_url.startswith("http"):
        raise RuntimeError("la pieza no tiene una URL pública")
    cont = _req("post", f"{IG_ID}/media", image_url=image_url, caption=caption[:2200], **_colab(colaboradores))["id"]
    for _ in range(20):
        estado = _req("get", cont, fields="status_code").get("status_code")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no procesó la imagen ({estado})")
        time.sleep(3)
    media = _req("post", f"{IG_ID}/media_publish", creation_id=cont)["id"]
    try:
        return _req("get", media, fields="permalink").get("permalink") or media
    except Exception:
        return media


def _esperar(cont):
    for _ in range(25):
        estado = _req("get", cont, fields="status_code").get("status_code")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no procesó la imagen ({estado})")
        time.sleep(3)


def publicar_carrusel(urls, caption, colaboradores=None):
    """Publica un carrusel (2 a 10 imágenes JPEG públicas). Devuelve el enlace permanente."""
    if not 2 <= len(urls) <= 10:
        raise RuntimeError("un carrusel lleva de 2 a 10 imágenes")
    hijos = []
    for u in urls:
        c = _req("post", f"{IG_ID}/media", image_url=u, is_carousel_item="true")["id"]
        _esperar(c)
        hijos.append(c)
    cont = _req("post", f"{IG_ID}/media", media_type="CAROUSEL", children=",".join(hijos), caption=caption[:2200], **_colab(colaboradores))["id"]
    _esperar(cont)
    media = _req("post", f"{IG_ID}/media_publish", creation_id=cont)["id"]
    try:
        return _req("get", media, fields="permalink").get("permalink") or media
    except Exception:
        return media


def limite():
    """Publicaciones usadas en las últimas 24 h (Meta permite 50 por API)."""
    try:
        d = _req("get", f"{IG_ID}/content_publishing_limit", fields="quota_usage")["data"]
        return d[0].get("quota_usage", 0) if d else 0
    except Exception:
        return 0


def publicar_reel(video_url, caption, colaboradores=None, portada_ms=None, portada_url=None):
    """Publica un reel (MP4 público, 9:16). El video tarda en procesarse: se espera hasta ~5 minutos."""
    if not video_url.startswith("http"):
        raise RuntimeError("el reel no tiene una URL pública")
    # Portada: imagen propia (cover_url) o, si no hay, un cuadro del video (nunca el primero, que puede ser negro).
    extra = {"cover_url": portada_url} if portada_url else {"thumb_offset": str(int(portada_ms if portada_ms is not None else 2000))}
    cont = _req("post", f"{IG_ID}/media", media_type="REELS", video_url=video_url, caption=caption[:2200],
                share_to_feed="true", **extra, **_colab(colaboradores))["id"]
    for _ in range(60):
        estado = _req("get", cont, fields="status_code").get("status_code")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram no procesó el video ({estado})")
        time.sleep(5)
    else:
        raise RuntimeError("Instagram tardó demasiado procesando el video")
    media = _req("post", f"{IG_ID}/media_publish", creation_id=cont)["id"]
    try:
        return _req("get", media, fields="permalink").get("permalink") or media
    except Exception:
        return media


def publicar_historia(image_url):
    """Publica una historia (imagen JPEG pública 1080x1920). La API no permite stickers de enlace."""
    cont = _req("post", f"{IG_ID}/media", image_url=image_url, media_type="STORIES")["id"]
    _esperar(cont)
    media = _req("post", f"{IG_ID}/media_publish", creation_id=cont)["id"]
    return media
