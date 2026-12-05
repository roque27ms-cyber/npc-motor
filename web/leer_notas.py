"""Copia el texto actual de unas notas (para preparar revisiones). Solo lee: no cambia nada en la web.
Las notas a leer van en web/leer_notas.json ({"nombre": "...", "ids": [...]}); el resultado queda en informes/<nombre>.json."""
import json, os
from comun import req, guardar

pedido = json.load(open(os.path.join(os.path.dirname(__file__), "leer_notas.json"), encoding="utf-8"))
out = []
for i in pedido["ids"]:
    r = req("GET", f"/wp/v2/posts/{i}", params={"context": "edit", "_fields": "id,link,slug,date,modified,title,content,excerpt,categories,tags,meta,featured_media"})
    if r.status_code != 200:
        out.append({"id": i, "error": r.status_code})
        continue
    p = r.json()
    m = p.get("meta") or {}
    out.append({"id": p["id"], "link": p["link"], "fecha": p["date"], "modificada": p["modified"],
                "titulo": p["title"].get("raw"), "contenido": p["content"].get("raw"),
                "extracto": p["excerpt"].get("raw"), "categorias": p["categories"], "etiquetas": p["tags"],
                "seo_titulo": m.get("_yoast_wpseo_title"), "seo_meta": m.get("_yoast_wpseo_metadesc"),
                "seo_frase": m.get("_yoast_wpseo_focuskw")})
print(len(out), "notas leídas")
guardar(pedido["nombre"] + ".json", out)
