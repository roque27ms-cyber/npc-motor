"""Conexión con la hoja de Google (aplicación web de Apps Script en apps_script/Codigo.gs)."""
import os

import requests

URL = os.environ.get("NPC_BANDEJA_URL", "").strip()
CLAVE = os.environ.get("NPC_BANDEJA_CLAVE", "").strip()


def disponible():
    return bool(URL and CLAVE)


def _post(cuerpo):
    cuerpo = {"clave": CLAVE, **cuerpo}
    r = requests.post(URL, json=cuerpo, timeout=60, allow_redirects=True)
    r.raise_for_status()
    j = r.json()
    if j.get("error"):
        raise RuntimeError(f"bandeja: {j['error']}")
    return j


def leer():
    r = requests.get(URL, params={"clave": CLAVE}, timeout=60)
    r.raise_for_status()
    j = r.json()
    if j.get("error"):
        raise RuntimeError(f"bandeja: {j['error']}")
    return j["filas"]


def agregar(filas):
    return _post({"accion": "agregar", "filas": filas}).get("agregadas", 0)


def actualizar(id_, campos):
    return _post({"accion": "actualizar", "id": id_, "campos": campos})


def salud(filas):
    return _post({"accion": "salud", "filas": filas})
