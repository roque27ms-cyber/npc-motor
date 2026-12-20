"""Crónica de The Dooms Day en Cinema Oasis (20 dic 2026), con resultados de start.gg.
Sube la tabla oficial como imagen destacada, publica en Noticias/Esports/Escena Latina/Patria al Mando y deja el
informe. Si ya existe una entrada con el slug, la actualiza en vez de duplicarla."""
import json, os, sys, requests
from comun import req, guardar

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
import types
for m in ("captar", "ia"):
    sys.modules.setdefault(m, types.ModuleType(m))
from wordpress import enlaces_externos_nueva_pestana

SLUG = "the-dooms-day-cinema-oasis-resultados"
RAIZ = os.path.join(os.path.dirname(__file__), "..")
TITULO = "The Dooms Day en Cinema Oasis: Star Platinum, HAPPY y Shen-Long, campeones invictos"
SEO_T = "The Dooms Day en Cinema Oasis: resultados y campeones"
META = ("Resultados de The Dooms Day en Cinema Oasis, Bonao: Star Platinum gana SF6, HAPPY gana Smash Ultimate "
        "y Shen-Long gana Marvel Tōkon, los tres sin perder un set.")
EXTRACTO = ("Star Platinum, HAPPY y Shen-Long ganaron invictos Street Fighter 6, Smash Ultimate y Marvel Tōkon en The Dooms "
            "Day, el torneo de eFight Club RD y Primus Gaming en Cinema Oasis, Bonao.")

inf = {}
img = open(os.path.join(RAIZ, "fotos", "oasis-campeon-smash-feed.jpg"), "rb").read()
m = req("POST", "/wp/v2/media", data=img, headers={
    "Content-Disposition": 'attachment; filename="the-dooms-day-happy-campeon-smash.jpg"', "Content-Type": "image/jpeg"})
mj = m.json() if m.status_code in (200, 201) else {}
inf["media"] = [m.status_code, mj.get("id")]
if mj.get("id"):
    req("POST", f"/wp/v2/media/{mj['id']}", json={
        "alt_text": "HAPPY, campeón invicto de Super Smash Bros. Ultimate en The Dooms Day, Cinema Oasis",
        "caption": "Imagen: NPC Latino"})
html = open(os.path.join(RAIZ, "borradores", "the-dooms-day-cinema-oasis.html"), encoding="utf-8").read()
html = html.replace("__FOTO__", mj.get("source_url", ""))
html = enlaces_externos_nueva_pestana(html)

datos = {"title": TITULO, "slug": SLUG, "status": "publish", "content": html, "excerpt": EXTRACTO,
         "categories": [181, 149, 1101],
         "meta": {"_yoast_wpseo_title": SEO_T, "_yoast_wpseo_metadesc": META,
                  "_yoast_wpseo_focuskw": "The Dooms Day Cinema Oasis"}}
if mj.get("id"):
    datos["featured_media"] = mj["id"]
ya = req("GET", "/wp/v2/posts", params={"slug": SLUG, "status": "publish,draft", "context": "edit", "_fields": "id"})
lista = ya.json() if ya.status_code == 200 else []
w = req("POST", f"/wp/v2/posts/{lista[0]['id']}" if lista else "/wp/v2/posts", json=datos)
r = w.json() if w.headers.get("content-type", "").startswith("application/json") else {}
inf.update({"http": w.status_code, "id": r.get("id"), "link": r.get("link"), "status": r.get("status"),
            "actualizada": bool(lista)})
guardar("cronica_oasis.json", inf)
print(json.dumps(inf, ensure_ascii=False))
