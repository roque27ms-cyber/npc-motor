"""Crónica de la jornada 3 de Patria al Mando (26 dic 2026), verificada en el marcador de pantalla de la transmisión.
Sube la tabla oficial como imagen destacada, publica en Noticias/Esports/Escena Latina/Patria al Mando y deja el
informe. Si ya existe una entrada con el slug, la actualiza en vez de duplicarla."""
import json, os, sys, requests
from comun import req, guardar

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "motor"))
import types
for m in ("captar", "ia"):
    sys.modules.setdefault(m, types.ModuleType(m))
from wordpress import enlaces_externos_nueva_pestana

SLUG = "patria-al-mando-jornada-3-resultados"
RAIZ = os.path.join(os.path.dirname(__file__), "..")
TITULO = "Patria al Mando, jornada 3: Salary Men gana sus dos series y hay triple empate"
SEO_T = "Patria al Mando jornada 3: resultados y tabla"
META = ("Patria al Mando, jornada 3: Salary Men ganó sus dos series, Mentality OG lidera con 195 y hay triple empate "
        "en 120. Resultados, MVP y tabla de la liga de SF6.")
EXTRACTO = ("Salary Men ganó sus dos series en la jornada 3 de Patria al Mando y Mentality OG barrió a Cross Academy. "
            "Lord Dimos fue el jugador de la noche y tres equipos quedan empatados con 120.")

inf = {}
img = open(os.path.join(RAIZ, "fotos", "patria-j3-tabla-final.jpg"), "rb").read()
m = req("POST", "/wp/v2/media", data=img, headers={
    "Content-Disposition": 'attachment; filename="patria-al-mando-jornada-3-tabla.jpg"', "Content-Type": "image/jpeg"})
mj = m.json() if m.status_code in (200, 201) else {}
inf["media"] = [m.status_code, mj.get("id")]
if mj.get("id"):
    req("POST", f"/wp/v2/media/{mj['id']}", json={
        "alt_text": "Tabla de posiciones de Patria al Mando tras la jornada 3: Mentality OG 195, Perfect Dark 120, "
                    "Salary Men 120 y Cross Academy 120", "caption": "Imagen: TeleRadioAmérica"})
html = open(os.path.join(RAIZ, "borradores", "patria-al-mando-j3.html"), encoding="utf-8").read()
html = html.replace("__TABLA__", mj.get("source_url", ""))
html = enlaces_externos_nueva_pestana(html)

datos = {"title": TITULO, "slug": SLUG, "status": "draft", "content": html, "excerpt": EXTRACTO,
         "categories": [181, 149, 1101, 1103],
         "meta": {"_yoast_wpseo_title": SEO_T, "_yoast_wpseo_metadesc": META,
                  "_yoast_wpseo_focuskw": "Patria al Mando jornada 3"}}
if mj.get("id"):
    datos["featured_media"] = mj["id"]
ya = req("GET", "/wp/v2/posts", params={"slug": SLUG, "status": "publish,draft", "context": "edit", "_fields": "id"})
lista = ya.json() if ya.status_code == 200 else []
w = req("POST", f"/wp/v2/posts/{lista[0]['id']}" if lista else "/wp/v2/posts", json=datos)
r = w.json() if w.headers.get("content-type", "").startswith("application/json") else {}
inf.update({"http": w.status_code, "id": r.get("id"), "link": r.get("link"), "status": r.get("status"),
            "actualizada": bool(lista)})
if r.get("id") and r.get("status") == "draft":
    p2 = req("POST", f"/wp/v2/posts/{r['id']}", json={"status": "publish"})
    rr = p2.json() if p2.status_code == 200 else {}
    inf.update({"publicada": p2.status_code, "link": rr.get("link"), "status": rr.get("status")})
guardar("cronica_patria_j3.json", inf)
print(json.dumps(inf, ensure_ascii=False))
