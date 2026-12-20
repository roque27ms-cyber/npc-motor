"""Sube los reels del torneo de Cinema Oasis (videos/npc-oasis-*.mp4) a la biblioteca de medios."""
import os
from comun import req, guardar
res = {}
for f in sorted(os.listdir("../videos")):
    if not f.startswith("npc-oasis-"):
        continue
    ya = req("GET", "/wp/v2/media", params={"search": f[:-4], "per_page": 5})
    hit = [m for m in (ya.json() if ya.status_code == 200 else []) if m.get("source_url", "").endswith(f)]
    if hit:
        res[f] = hit[0]["source_url"]; continue
    r = req("POST", "/wp/v2/media", files={"file": (f, open("../videos/" + f, "rb").read(), "video/mp4")})
    res[f] = r.json().get("source_url") if r.status_code in (200, 201) else f"error {r.status_code} {r.text[:200]}"
guardar("reels_oasis.json", res)
print(res)
