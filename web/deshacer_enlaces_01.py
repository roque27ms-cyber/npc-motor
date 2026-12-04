"""Deshace enlaces_01: quita SOLO el bloque «Sigue leyendo» de cada nota (no toca nada más)."""
import re
from comun import req, todos
pat = re.compile(r"\s*<!-- npc-sigue-leyendo -->.*?<!-- /npc-sigue-leyendo -->", re.S)
n = 0
for p in todos("/wp/v2/posts", status="publish", context="edit", _fields="id,content"):
    crudo = p["content"].get("raw") or ""
    if "<!-- npc-sigue-leyendo -->" in crudo:
        req("POST", f"/wp/v2/posts/{p['id']}", json={"content": pat.sub("", crudo)}); n += 1
print("bloques quitados:", n)
