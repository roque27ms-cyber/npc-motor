"""Agenda gamer, 28 dic 2026: corrige fechas/lugares verificados y agrega eventos que faltaban.
Guarda respaldo de lo que cambia en informes/agenda_respaldo_dic28.json."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, todos, guardar

evs = {e["id"]: e for e in todos("/wp/v2/eventos", status="publish,draft", context="edit", _fields="id,title,meta,excerpt")}
respaldo, hecho = {}, []

def cambiar(i, meta=None, excerpt=None, titulo=None):
    e = evs[i]; respaldo[i] = {"title": e["title"].get("raw"), "meta": e.get("meta"), "excerpt": e["excerpt"].get("raw")}
    datos = {}
    if meta: datos["meta"] = meta
    if excerpt is not None: datos["excerpt"] = excerpt
    if titulo: datos["title"] = titulo
    r = req("POST", f"/wp/v2/eventos/{i}", json=datos)
    hecho.append({"id": i, "http": r.status_code, "cambio": datos})

# Correcciones
cambiar(26006, meta={"npc_ev_lugar": "Anaheim Convention Center, Anaheim, California, EE. UU.",
                     "npc_ev_enlace": "https://blizzcon.com/"})
cambiar(23735, meta={"npc_ev_fin": "2027-01-10"})
cambiar(23723, meta={"npc_ev_fin": "2027-03-14", "npc_ev_lugar": "Ryōgoku Kokugikan, Tokio, Japón"})
cambiar(23724, meta={"npc_ev_inicio": "2027-03-10", "npc_ev_fin": "2027-03-14", "npc_ev_lugar": "Ryōgoku Kokugikan, Tokio, Japón",
                     "npc_ev_enlace": "https://sf.esports.capcom.com/"})
cambiar(23728, meta={"npc_ev_lugar": "París, Francia"})
cambiar(23721, meta={"npc_ev_lugar": "Marina Bay Sands Expo & Convention Centre, Singapur"})

# Nuevos
nuevos = [
 {"title": "Patria al Mando: jornada 4", "excerpt": "Cuarta jornada de la Liga Dominicana de Street Fighter 6, de eFight Club RD y TeleRadioAmérica: Perfect Dark vs Mentality OG, Perfect Dark vs Cross Academy y Salary Men vs Mentality OG. Se ve por TeleRadioAmérica y el canal de YouTube TRA Podcast Studios.",
  "meta": {"npc_ev_inicio": "2027-01-23", "npc_ev_fin": "2027-01-23", "npc_ev_hora": "2:00 p. m.", "npc_ev_lugar": "TeleRadioAmérica y YouTube (TRA Podcast Studios)",
           "npc_ev_ambito": "local", "npc_ev_juego": "Street Fighter 6", "npc_ev_enlace": "https://www.efightclubrd.com", "npc_ev_nota": 27295}},
 {"title": "VCT Americas Kickoff 2027", "excerpt": "Primer torneo de VALORANT de la temporada en las Américas: 12 equipos, eliminación triple y tres cupos para el Masters de Seúl. Juegan Leviatán, KRÜ, 2GAME, 9z y los equipos de Brasil y Norteamérica.",
  "meta": {"npc_ev_inicio": "2027-01-14", "npc_ev_fin": "2027-02-07", "npc_ev_hora": "", "npc_ev_lugar": "Riot Games Arena, São Paulo, Brasil",
           "npc_ev_ambito": "internacional", "npc_ev_juego": "VALORANT", "npc_ev_enlace": "https://valorantesports.com/"}},
 {"title": "VALORANT Masters Seoul 2027", "excerpt": "Primer torneo internacional de la temporada 2027 de VALORANT: 12 equipos de las cuatro regiones en el KINTEX de Goyang, Corea del Sur.",
  "meta": {"npc_ev_inicio": "2027-02-20", "npc_ev_fin": "2027-03-07", "npc_ev_hora": "", "npc_ev_lugar": "KINTEX, Goyang (Seúl), Corea del Sur",
           "npc_ev_ambito": "internacional", "npc_ev_juego": "VALORANT", "npc_ev_enlace": "https://valorantesports.com/"}},
 {"title": "VALORANT Champions Austin 2027", "excerpt": "Mundial de VALORANT que cierra la temporada 2027.",
  "meta": {"npc_ev_inicio": "2027-09-16", "npc_ev_fin": "2027-10-10", "npc_ev_hora": "", "npc_ev_lugar": "Austin, Texas, EE. UU.",
           "npc_ev_ambito": "internacional", "npc_ev_juego": "VALORANT", "npc_ev_enlace": "https://valorantesports.com/"}},
]
titulos = {(e["title"].get("raw") or "").lower() for e in evs.values()}
for n in nuevos:
    if n["title"].lower() in titulos:
        hecho.append({"ya_existe": n["title"]}); continue
    r = req("POST", "/wp/v2/eventos", json={**n, "status": "publish"})
    hecho.append({"nuevo": n["title"], "http": r.status_code, "id": r.json().get("id") if r.status_code in (200, 201) else r.text[:200]})

# Masters Valencia: enlace oficial en vez de la wiki
cambiar(23726, meta={"npc_ev_lugar": "Valencia, España", "npc_ev_enlace": "https://valorantesports.com/"})
# Pokémon: enlace oficial
cambiar(23727, meta={"npc_ev_enlace": "https://worlds.pokemon.com/"})

guardar("agenda_respaldo_dic28.json", respaldo)
guardar("agenda_actualizar_dic28.json", hecho)
print(json.dumps(hecho, ensure_ascii=False, indent=1))
