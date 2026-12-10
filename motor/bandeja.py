"""Conexión con la hoja de Google (aplicación web de Apps Script en apps_script/Codigo.gs)."""
import os

import requests

URL = os.environ.get("NPC_BANDEJA_URL", "").strip()
CLAVE = os.environ.get("NPC_BANDEJA_CLAVE", "").strip()


def disponible():
    return bool(URL)


def _post(cuerpo):
    cuerpo = {"clave": CLAVE, **cuerpo}
    r = requests.post(URL, json=cuerpo, timeout=60, allow_redirects=True)
    r.raise_for_status()
    j = r.json()
    if j.get("error"):
        raise RuntimeError(f"bandeja: {j['error']}")
    return j


def leer():
    r = requests.get(URL, params={"clave": CLAVE, "api": "1"}, timeout=60)
    r.raise_for_status()
    j = r.json()
    if j.get("error"):
        raise RuntimeError(f"bandeja: {j['error']}")
    filas = j["filas"]
    for f in filas:
        f["_trae_imagen"] = "imagen" in f
        for k in ("producir", "estado", "aprobada", "web", "ig_hora", "ig_estado", "puntaje", "categoria", "articulo", "imagen", "texto_ig", "verificacion", "editor"):
            f[k] = str(f.get(k, f.get("publicar", "") if k == "producir" else "") or "")
    return filas


def agregar(filas):
    return _post({"accion": "agregar", "filas": filas}).get("agregadas", 0)


def actualizar(id_, campos):
    return _post({"accion": "actualizar", "id": id_, "campos": campos})


def salud(filas):
    return _post({"accion": "salud", "filas": filas})
