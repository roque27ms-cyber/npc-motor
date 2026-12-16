"""WEC26: pone como imagen destacada del borrador de la previa (26600) la foto de la selección dominicana (v2: alineación con la identidad de NPC)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar

POST = 26600
ruta = os.path.join(os.path.dirname(__file__), "..", "fotos", "wec26-seleccion-rd.jpg")
alt = "Selección dominicana de Mobile Legends en el WEC26: Junn, Desz, INSTNCT, PANINI., Ricky y LOYAL"
r = req("POST", "/wp/v2/media", data=open(ruta, "rb").read(),
        headers={"Content-Disposition": 'attachment; filename="seleccion-dominicana-mobile-legends-wec26.jpg"',
                 "Content-Type": "image/jpeg"})
inf = {"media_http": r.status_code}
if r.status_code < 300:
    mid = r.json()["id"]
    req("POST", f"/wp/v2/media/{mid}", json={"alt_text": alt, "title": "Selección dominicana de Mobile Legends WEC26"})
    w = req("POST", f"/wp/v2/posts/{POST}", json={"featured_media": mid})
    inf.update({"media_id": mid, "post_http": w.status_code, "featured": w.json().get("featured_media") if w.status_code < 300 else None})
else:
    inf["error"] = r.text[:300]
print(inf)
guardar("wec26_destacada.json", inf)
