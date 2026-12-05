"""Prueba real del módulo motor/liquipedia.py desde GitHub Actions (no toca WordPress)."""
import json, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
import liquipedia as lp

r = {"cuando": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "paginas": [], "busquedas": [], "fuentes": None}
for wiki, t in [("fighters", "MenaRD"), ("fighters", "Evolution Championship Series/2026"), ("valorant", "VCT 2026: Americas League"), ("freefire", "Free Fire World Series")]:
    try:
        r["paginas"].append({"wiki": wiki, "pedido": t, "resultado": lp.pagina(wiki, t)})
    except Exception as e:
        r["paginas"].append({"wiki": wiki, "pedido": t, "error": repr(e)})
for wiki, q in [("fighters", "Capcom Cup 12"), ("leagueoflegends", "LLA 2026")]:
    try:
        r["busquedas"].append({"wiki": wiki, "q": q, "resultado": lp.buscar(wiki, q)})
    except Exception as e:
        r["busquedas"].append({"wiki": wiki, "q": q, "error": repr(e)})
r["fuentes"] = lp.fuentes_de({"liquipedia": [{"wiki": "fighters", "pagina": "MenaRD"}, {"wiki": "fighters", "pagina": "Pagina Que No Existe 123"}]})
os.makedirs("informes", exist_ok=True)
with open("informes/prueba_liquipedia.json", "w") as f:
    json.dump(r, f, ensure_ascii=False, indent=1)
print(json.dumps(r, ensure_ascii=False, indent=1))
