"""WEC26: baja de Liquipedia (API oficial, action=query, con la pausa y caché del módulo) el texto de las fichas
de la selección dominicana de MLBB y de los torneos donde jugó, para armar perfiles e historial. No toca WordPress."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
import liquipedia as lp
lp.CACHE = "/tmp/liquipedia_cache.json"  # no ensuciar estado/ (el commit del informe falla con cambios sin guardar)

W = "mobilelegends"
r = {"cuando": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "busquedas": {}, "paginas": {}}
for nick in ["INSTNCT", "Desz", "Junn", "Junn01", "PANINI", "Ricky (Dominican player)", "LOYAL", "Shadow (Dominican player)", "Dominican Republic"]:
    try:
        r["busquedas"][nick] = lp.buscar(W, nick, n=5)
    except Exception as e:
        r["busquedas"][nick] = repr(e)
paginas = ["INSTNCT", "Desz", "Junn", "PANINI.", "PANINI", "Ricky (Dominican player)", "LOYAL",
           "IESF/World Esports Championship/2026", "IESF/World Esports Championship/2026/Group Stage",
           "IESF/World Esports Championships/2025", "IESF/World Esports Championships/2025/Group Stage",
           "Esports Nations Cup/2026", "Esports Nations Cup/2026/North America",
           "MCT/2026/Americas/Split 1", "MCT/2026/Americas/Split 2"]
for t in paginas:
    try:
        pg = lp.pagina(W, t)
        if not pg:
            r["paginas"][t] = None
            continue
        d = lp._api(W, {"action": "query", "titles": pg["titulo"], "prop": "revisions", "rvprop": "content", "rvslots": "main"})
        txt = list(d["query"]["pages"].values())[0]["revisions"][0]["slots"]["main"]["*"]
        r["paginas"][t] = {"link": pg.get("link"), "titulo": pg["titulo"], "texto": txt[:40000]}
    except Exception as e:
        r["paginas"][t] = {"error": repr(e)}
os.makedirs(os.path.join(os.path.dirname(__file__), "informes"), exist_ok=True)
json.dump(r, open(os.path.join(os.path.dirname(__file__), "informes", "wec26_liquipedia.json"), "w"), ensure_ascii=False, indent=1)
print({k: (len(json.dumps(v)) if v else 0) for k, v in r["paginas"].items()})
