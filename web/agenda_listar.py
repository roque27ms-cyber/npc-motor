"""Agenda gamer: lista todos los eventos (publicados y borradores) con sus datos."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from comun import todos, guardar
evs = todos("/wp/v2/eventos", status="publish,draft,future,pending", context="edit", _fields="id,title,meta,status,link")
out = []
for e in evs:
    m = e.get("meta") or {}
    out.append({"id": e["id"], "status": e["status"], "titulo": e["title"].get("raw") or e["title"].get("rendered"),
                "link": e.get("link"), **{k.replace("npc_ev_", ""): v for k, v in m.items() if k.startswith("npc_ev_")}})
out.sort(key=lambda x: x.get("inicio") or "")
guardar("agenda_listado.json", out)
print(len(out))
