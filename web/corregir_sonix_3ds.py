"""Corrección pedida por Roque (8 dic 2026): en la nota del Documental Smash Bros RD, episodio 6 (Sonix, post 23779),
la consola es un 3DS, no un 2DS. Cambia «2DS» por «3DS» en título, contenido, extracto y meta descripción de Yoast.
Guarda la versión anterior en informes/respaldo_sonix_3ds.json. Si ya no queda ningún «2DS», no toca nada."""
import json, os
from comun import req, guardar, OUT

POST = 23779
g = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "id,link,title,content,excerpt,meta"})
if g.status_code != 200:
    guardar("corregir_sonix_3ds.json", {"error": f"no pude leer la nota ({g.status_code})"})
    raise SystemExit(1)
p = g.json()
titulo, contenido, extracto = p["title"]["raw"], p["content"]["raw"], p["excerpt"]["raw"]
meta = (p.get("meta") or {}).get("_yoast_wpseo_metadesc") or ""
antes = {"titulo": titulo.count("2DS"), "contenido": contenido.count("2DS"), "extracto": extracto.count("2DS"), "meta": meta.count("2DS")}
if not any(antes.values()):
    guardar("corregir_sonix_3ds.json", {"link": p["link"], "resultado": "ya no había ningún 2DS; no se tocó nada"})
    raise SystemExit(0)
respaldo = os.path.join(OUT, "respaldo_sonix_3ds.json")
if not os.path.exists(respaldo):
    json.dump({"titulo": titulo, "contenido": contenido, "extracto": extracto, "meta": meta},
              open(respaldo, "w", encoding="utf-8"), ensure_ascii=False)
datos = {"title": titulo.replace("2DS", "3DS"), "content": contenido.replace("2DS", "3DS"),
         "excerpt": extracto.replace("2DS", "3DS")}
if meta:
    datos["meta"] = {"_yoast_wpseo_metadesc": meta.replace("2DS", "3DS")}
w = req("POST", f"/wp/v2/posts/{POST}", json=datos)
v = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "title,content,excerpt,meta"}).json()
quedan = sum(x.count("2DS") for x in (v["title"]["raw"], v["content"]["raw"], v["excerpt"]["raw"],
                                       (v.get("meta") or {}).get("_yoast_wpseo_metadesc") or ""))
guardar("corregir_sonix_3ds.json", {"link": p["link"], "http": w.status_code, "cambios": antes, "quedan_2DS": quedan})
print(json.dumps({"http": w.status_code, "cambios": antes, "quedan_2DS": quedan}, ensure_ascii=False))
