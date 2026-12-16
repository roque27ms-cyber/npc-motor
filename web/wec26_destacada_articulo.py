"""WEC26: imagen destacada del artículo actualizable (26607) = la de la selección ya subida (26606)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from comun import req, guardar
w = req("POST", "/wp/v2/posts/26607", json={"featured_media": 26606})
r = req("GET", "/wp/v2/posts/26607", params={"context": "edit", "_fields": "id,status,featured_media,link,title"})
inf = {"http": w.status_code, "post": r.json()}
for pid in (26609, 26611, 26613, 26615, 26617, 26619):
    x = req("GET", f"/wp/v2/posts/{pid}", params={"context": "edit", "_fields": "id,status,featured_media,slug"}).json()
    inf[str(pid)] = x
print(inf); guardar("wec26_destacada_articulo.json", inf)
