"""Torneos locales de eFight Club RD (organizador «Pheel» en start.gg) → agenda gamer de la web.

Usa la API oficial de start.gg (https://api.start.gg/gql/alpha) con el token en STARTGG_TOKEN.
Sin token no hace nada. Corre una vez al día: lee los torneos próximos que organiza la cuenta y crea en la
agenda (ámbito local) los que todavía no están, comparando por el enlace de start.gg.
Los «Road to …» semanales no se cargan uno por uno: van como un solo evento recurrente que pone el editor.
"""
import os
import re
from datetime import datetime, timedelta, timezone

import requests

TOKEN = os.environ.get("STARTGG_TOKEN", "").strip()
ORGANIZADORES = ["3885b8a5"]  # slug de usuario en start.gg (Pheel / eFight Club RD)
RD = timezone(timedelta(hours=-4))
CONSULTA = """
query ($slug: String!) {
  user(slug: $slug) {
    tournaments(query: {perPage: 20, filter: {upcoming: true, tournamentView: "admin"}}) {
      nodes { name slug startAt endAt city venueName venueAddress isOnline
              events { name videogame { name } } }
    }
  }
}"""


def disponible():
    return bool(TOKEN)


def proximos(slug):
    r = requests.post("https://api.start.gg/gql/alpha", json={"query": CONSULTA, "variables": {"slug": slug}},
                      headers={"Authorization": f"Bearer {TOKEN}"}, timeout=40)
    r.raise_for_status()
    j = r.json()
    if j.get("errors"):
        raise RuntimeError(str(j["errors"])[:200])
    return ((j.get("data") or {}).get("user") or {}).get("tournaments", {}).get("nodes") or []


def _fecha(ts):
    return datetime.fromtimestamp(ts, RD) if ts else None


def a_agenda(t):
    """Convierte un torneo de start.gg al formato de wordpress.guardar_eventos."""
    ini, fin = _fecha(t.get("startAt")), _fecha(t.get("endAt"))
    juegos = []
    for e in t.get("events") or []:
        nombre = ((e.get("videogame") or {}).get("name") or "").strip()
        if nombre and nombre not in juegos:
            juegos.append(nombre)
    lugar = "En línea" if t.get("isOnline") else ", ".join(x for x in (t.get("venueName"), t.get("city")) if x) or \
        (t.get("venueAddress") or "")
    hora = ini.strftime("%I:%M %p").lstrip("0").replace("AM", "a. m.").replace("PM", "p. m.") if ini else ""
    return {"nombre": t["name"].strip(), "inicio": ini.strftime("%Y-%m-%d"), "fin": (fin or ini).strftime("%Y-%m-%d"),
            "hora": hora, "lugar": lugar, "ambito": "local", "juego": ", ".join(juegos),
            "enlace": f"https://www.start.gg/{t['slug']}/details",
            "resumen": f"Torneo de eFight Club RD ({', '.join(juegos) or 'videojuegos de pelea'}). Inscripción en start.gg."}


def sincronizar(wordpress, ya_enlaces):
    """Crea en la agenda los torneos próximos que faltan. ya_enlaces: enlaces de eventos que ya existen."""
    nuevos = []
    for org in ORGANIZADORES:
        for t in proximos(org):
            if not t.get("slug") or re.search(r"road-to", t["slug"]):
                continue
            base = t["slug"].split("/")[-1]
            if any(base in (e or "") for e in ya_enlaces):
                continue
            ev = a_agenda(t)
            # el mismo torneo puede estar ya en la agenda con otro enlace (p. ej. el post de Instagram del organizador):
            # guardar_eventos lo reconoce por nombre y fechas y no lo duplica
            if any(wordpress._mismo_evento(e, ev["nombre"], ev["inicio"], ev["fin"], ev["enlace"])
                   for e in wordpress.eventos_existentes()):
                continue
            if wordpress.guardar_eventos({"agenda": [ev]}):
                nuevos.append(ev["nombre"])
    return nuevos
