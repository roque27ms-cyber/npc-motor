"""17 dic 2026: Google manda las búsquedas «fortnite wrapped» a la nota de 2024 (1.683 impresiones en 28 días, 0 clics).
Se le pone arriba un aviso con enlace a la guía de 2026. No se toca el resto del texto. Respaldo en informes/."""
import json, os
from comun import req, guardar, OUT

POST = 7614
GUIA = "https://npclatino.com/noticias/videojuegos/guias/2026/fortnite-wrapped-2026-2/"
MARCA = "<!-- npc-aviso-wrapped-2026 -->"
AVISO = MARCA + f"""
<div style="border-left:4px solid #ff6b00;background:#fff4ec;padding:14px 18px;margin:0 0 24px;border-radius:6px">
<p style="margin:0"><strong>¿Buscas el de este año?</strong> Ya salió Fortnite Wrapped 2026. Aquí te explicamos <a href="{GUIA}">cómo ver tu Fortnite Wrapped 2026 y qué estadísticas muestra</a>.</p>
</div>
"""
p = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "link,content"}).json()
c = p["content"]["raw"]
resp = os.path.join(OUT, "respaldo_wrapped2024.json")
if not os.path.exists(resp):
    json.dump({"contenido": c}, open(resp, "w", encoding="utf-8"), ensure_ascii=False)
if MARCA in c:
    inf = {"link": p["link"], "resultado": "ya tenía el aviso"}
else:
    w = req("POST", f"/wp/v2/posts/{POST}", json={"content": AVISO + c})
    v = req("GET", f"/wp/v2/posts/{POST}", params={"context": "edit", "_fields": "content"}).json()["content"]["raw"]
    inf = {"link": p["link"], "http": w.status_code, "aviso_ok": MARCA in v}
guardar("wrapped2024_aviso.json", inf)
print(json.dumps(inf, ensure_ascii=False))
