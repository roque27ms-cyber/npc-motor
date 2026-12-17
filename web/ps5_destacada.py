"""17 dic 2026: la nota «Actualización de PlayStation 5» (post 26682) tenía de imagen destacada una foto con el logo de
Vandal (la tomó el motor de la fuente). Se cambia por la imagen oficial de PS5 de playstation.com. La pieza de
Instagram no se toca: su recorte ya deja fuera el logo."""
import json, requests
from comun import req, guardar

POST = 26682
URL = "https://raw.githubusercontent.com/roque27ms-cyber/npc-motor/main/fotos/ps5-oficial-playstation.jpg"
img = requests.get(URL, timeout=60).content
m = req("POST", "/wp/v2/media", data=img, headers={"Content-Disposition": 'attachment; filename="actualizacion-playstation-5-oficial.jpg"',
                                                   "Content-Type": "image/jpeg"})
mid = m.json().get("id") if m.status_code in (200, 201) else None
inf = {"media_http": m.status_code, "media_id": mid}
if mid:
    req("POST", f"/wp/v2/media/{mid}", json={"alt_text": "Consola PlayStation 5 y control DualSense (imagen oficial de PlayStation)"})
    w = req("POST", f"/wp/v2/posts/{POST}", json={"featured_media": mid})
    inf["post_http"] = w.status_code
    inf["featured_ahora"] = req("GET", f"/wp/v2/posts/{POST}", params={"_fields": "featured_media,link"}).json()
guardar("ps5_destacada.json", inf)
print(json.dumps(inf, ensure_ascii=False))
