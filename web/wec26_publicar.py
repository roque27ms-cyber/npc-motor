"""WEC26: sube la versión final (filtros de Yoast OK) del artículo actualizable y los 6 perfiles y los publica.
Dos pasadas: 1) contenido + publicar; 2) rehace los enlaces internos con los permalinks reales. No toca estado/."""
import json, os, sys, types
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
for m in ("captar", "ia"):
    sys.modules.setdefault(m, types.ModuleType(m))
from comun import req, guardar
import wordpress as wp, redactor, wec26

reg = json.load(open(os.path.join(os.path.dirname(__file__), "..", "estado", "wec26.json")))
d = wec26.cargar()
ps = wec26.partidos(d)
inf = {"yoast": {}, "pasada1": {}, "pasada2": {}}


def paginas():
    yield "articulo", wec26.articulo(d, ps)
    for j in d["plantilla"]:
        yield j["clave"], wec26.perfil(d, j, ps)


for clave, p in paginas():  # control de calidad antes de tocar nada
    nota = {"frase_clave": p["focus"], "slug": p["slug"], "titulo_seo": p["seo"], "meta_descripcion": p["metadesc"],
            "cuerpo_html": p["html"]}
    fallas = redactor.revisar_yoast_todo(nota)
    inf["yoast"][clave] = fallas
if any(inf["yoast"].values()):
    print("No publico: hay fallas de calidad", inf["yoast"]); guardar("wec26_publicar.json", inf); sys.exit(0)


def subir(pasada):
    for clave, p in paginas():
        pid = reg["posts"][clave]
        datos = {"title": p["titulo"], "slug": p["slug"], "content": wp.enlaces_externos_nueva_pestana(p["html"]),
                 "excerpt": p["extracto"], "status": "publish",
                 "meta": {"_yoast_wpseo_metadesc": p["metadesc"], "_yoast_wpseo_focuskw": p["focus"],
                          "_yoast_wpseo_title": p["seo"] + " - NPC Latino"}}
        r = req("POST", f"/wp/v2/posts/{pid}", json=datos)
        j = r.json() if r.status_code < 300 else {}
        inf[pasada][clave] = {"http": r.status_code, "link": j.get("link"), "status": j.get("status")}
        if j.get("link"):
            wec26.LINKS[clave] = j["link"]


subir("pasada1")
subir("pasada2")  # ahora los enlaces entre páginas usan los permalinks definitivos
print(json.dumps(inf, ensure_ascii=False, indent=1))
guardar("wec26_publicar.json", inf)
