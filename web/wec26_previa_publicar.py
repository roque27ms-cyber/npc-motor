"""WEC26: sube la versión final de la previa RD vs Turquía (26600, filtros OK) y la publica (v2)."""
import json, os, sys, types
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
for m in ("captar", "ia"):
    sys.modules.setdefault(m, types.ModuleType(m))
from comun import req, guardar
import wordpress as wp, redactor
n = json.load(open(os.path.join(os.path.dirname(__file__), "..", "estado", "manual", "wec26rdtur.json")))
f = redactor.revisar_yoast_todo(n)
inf = {"yoast": f}
if not f:
    r = req("GET", "/wp/v2/posts/26600", params={"context": "edit", "_fields": "content"})
    viejo = r.json()["content"]["raw"]
    # se conserva lo que el motor agregó alrededor (fuentes, imagen); se reemplaza el cuerpo del editor
    i = viejo.find("<p>La selección dominicana de Mobile Legends se juega la vida")
    j = viejo.find("¿Le alcanza a RD para sacar a Turquía y seguir vivo en el Mundial?</p>")
    cuerpo = wp.enlaces_externos_nueva_pestana(n["cuerpo_html"])
    nuevo = viejo[:i] + cuerpo + viejo[j + len("¿Le alcanza a RD para sacar a Turquía y seguir vivo en el Mundial?</p>"):] if i >= 0 and j > i else cuerpo
    w = req("POST", "/wp/v2/posts/26600", json={"content": nuevo, "status": "publish", "slug": n["slug"],
            "meta": {"_yoast_wpseo_focuskw": n["frase_clave"], "_yoast_wpseo_title": n["titulo_seo"],
                     "_yoast_wpseo_metadesc": n["meta_descripcion"]}})
    inf.update({"reemplazo_en_su_lugar": i >= 0 and j > i, "http": w.status_code, "link": w.json().get("link"), "status": w.json().get("status")})
print(inf); guardar("wec26_previa_publicar.json", inf)
