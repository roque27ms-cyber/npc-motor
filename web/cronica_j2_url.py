"""17-19 dic: la crónica J2 (post 26982) quedó en /uncategorized/ porque Permalink Manager armó la URL al crearla,
antes de tener categorías. Se pasa a borrador y se vuelve a publicar (como hace el motor) para que la rehaga."""
import json, time
from comun import req, guardar
P = 26982
a = req("POST", f"/wp/v2/posts/{P}", json={"status": "draft"}).status_code
time.sleep(2)
b = req("POST", f"/wp/v2/posts/{P}", json={"status": "publish", "date": None}).status_code
d = req("GET", f"/wp/v2/posts/{P}", params={"_fields": "link,status,categories"}).json()
guardar("cronica_j2_url.json", {"draft": a, "publish": b, "ahora": d})
print(json.dumps(d, ensure_ascii=False))
