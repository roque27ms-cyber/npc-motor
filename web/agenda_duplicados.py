"""Agenda gamer: junta los eventos repetidos (mismo evento con otro nombre o enlace) y manda las copias a la papelera.
Se queda el que tiene nota enlazada; si no, el de enlace oficial (no Instagram); si no, el más antiguo.
Al que se queda le pasa lo que le falte de los otros (nota enlazada, fecha de inicio más temprana). Papelera, no borrado."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
from comun import req, todos, guardar
import wordpress as wp

evs = todos("/wp/v2/eventos", status="publish,draft", context="edit", _fields="id,title,meta,status")
grupos = []
for e in sorted(evs, key=lambda x: x["id"]):
    m = e.get("meta") or {}
    for g in grupos:
        if any(wp._mismo_evento(o, e["title"]["raw"] if isinstance(e["title"], dict) and "raw" in e["title"] else e["title"]["rendered"],
                                m.get("npc_ev_inicio", ""), m.get("npc_ev_fin") or m.get("npc_ev_inicio", ""), "") for o in g):
            g.append(e); break
    else:
        grupos.append([e])

def prioridad(e):
    m = e.get("meta") or {}
    return (0 if m.get("npc_ev_nota") else 1, 1 if "instagram.com" in (m.get("npc_ev_enlace") or "") else 0, e["id"])

inf = {"total": len(evs), "grupos_repetidos": []}
for g in grupos:
    if len(g) < 2:
        continue
    g.sort(key=prioridad)
    queda, sobran = g[0], g[1:]
    mq = queda.get("meta") or {}
    nuevo = {}
    inicios = [ (o.get("meta") or {}).get("npc_ev_inicio") for o in g if (o.get("meta") or {}).get("npc_ev_inicio")]
    if inicios and min(inicios) < (mq.get("npc_ev_inicio") or "9999"):
        nuevo["npc_ev_inicio"] = min(inicios)
    if not mq.get("npc_ev_nota"):
        nota = next(((o.get("meta") or {}).get("npc_ev_nota") for o in sobran if (o.get("meta") or {}).get("npc_ev_nota")), None)
        if nota:
            nuevo["npc_ev_nota"] = nota
    for k in ("npc_ev_hora", "npc_ev_lugar", "npc_ev_juego"):
        if not mq.get(k):
            v = next(((o.get("meta") or {}).get(k) for o in sobran if (o.get("meta") or {}).get(k)), None)
            if v:
                nuevo[k] = v
    if nuevo:
        req("POST", f"/wp/v2/eventos/{queda['id']}", json={"meta": nuevo})
    papelera = []
    for o in sobran:
        r = req("DELETE", f"/wp/v2/eventos/{o['id']}")  # sin force: va a la papelera
        papelera.append({"id": o["id"], "http": r.status_code})
    inf["grupos_repetidos"].append({"queda": [queda["id"], queda["title"].get("raw") or queda["title"]["rendered"]],
                                    "completado": nuevo, "papelera": papelera})
print(json.dumps(inf, ensure_ascii=False, indent=1))
guardar("agenda_duplicados.json", inf)
