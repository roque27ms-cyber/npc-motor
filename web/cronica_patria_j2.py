"""Crónica de la jornada 2 de Patria al Mando (19 dic 2026), verificada en el marcador de pantalla de la transmisión.
Sube la tabla oficial como imagen destacada, publica en Noticias/Esports/Escena Latina/Patria al Mando y deja el
informe. Si ya existe una entrada con el slug, la actualiza en vez de duplicarla."""
import json, os, sys, requests
from comun import req, guardar

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
import types
for m in ("captar", "ia"):
    sys.modules.setdefault(m, types.ModuleType(m))
from wordpress import enlaces_externos_nueva_pestana

SLUG = "patria-al-mando-jornada-2-resultados"
RAIZ = os.path.join(os.path.dirname(__file__), "..")
TITULO = "Patria al Mando, jornada 2: Mentality OG barre a Salary Men y es el nuevo líder"
SEO_T = "Patria al Mando jornada 2: resultados y tabla"
META = ("Patria al Mando, jornada 2: Mentality OG barrió 60-0 a Salary Men y lidera con 135 puntos. "
        "Resultados de cada serie, MVP y tabla de la liga de SF6.")
EXTRACTO = ("Mentality OG terminó la jornada 2 de Patria al Mando como líder, con 135 puntos. Perfect Dark ganó la "
            "primera serie, Cross Academy la segunda y Luiman20 fue el jugador de la noche.")

inf = {}
img = open(os.path.join(RAIZ, "fotos", "patria-j2-tabla-final.jpg"), "rb").read()
m = req("POST", "/wp/v2/media", data=img, headers={
    "Content-Disposition": 'attachment; filename="patria-al-mando-jornada-2-tabla.jpg"', "Content-Type": "image/jpeg"})
mj = m.json() if m.status_code in (200, 201) else {}
inf["media"] = [m.status_code, mj.get("id")]
if mj.get("id"):
    req("POST", f"/wp/v2/media/{mj['id']}", json={
        "alt_text": "Tabla de posiciones de Patria al Mando tras la jornada 2: Mentality OG 135, Cross Academy 120, "
                    "Perfect Dark 105 y Salary Men 15", "caption": "Imagen: TeleRadioAmérica"})
html = open(os.path.join(RAIZ, "borradores", "patria-al-mando-j2.html"), encoding="utf-8").read()
html = html.replace("__TABLA__", mj.get("source_url", ""))
html = enlaces_externos_nueva_pestana(html)

datos = {"title": TITULO, "slug": SLUG, "status": "publish", "content": html, "excerpt": EXTRACTO,
         "categories": [181, 149, 1101, 1103],
         "meta": {"_yoast_wpseo_title": SEO_T, "_yoast_wpseo_metadesc": META,
                  "_yoast_wpseo_focuskw": "Patria al Mando jornada 2"}}
if mj.get("id"):
    datos["featured_media"] = mj["id"]
ya = req("GET", "/wp/v2/posts", params={"slug": SLUG, "status": "publish,draft", "context": "edit", "_fields": "id"})
lista = ya.json() if ya.status_code == 200 else []
w = req("POST", f"/wp/v2/posts/{lista[0]['id']}" if lista else "/wp/v2/posts", json=datos)
r = w.json() if w.headers.get("content-type", "").startswith("application/json") else {}
inf.update({"http": w.status_code, "id": r.get("id"), "link": r.get("link"), "status": r.get("status"),
            "actualizada": bool(lista)})
guardar("cronica_patria_j2.json", inf)
print(json.dumps(inf, ensure_ascii=False))
