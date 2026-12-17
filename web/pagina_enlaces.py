"""Pedido de Roque (17 dic 2026, revisión de analíticas): Instagram casi no manda visitas a la web (27 sesiones en
28 días) porque el primer enlace de la bio es el chat de WhatsApp y los captions dicen «link en la bio».
Crea la página npclatino.com/enlaces/: botones a lo principal + las últimas 12 notas con su portada, que se
actualizan solas (bloque «Últimas entradas» de WordPress). Si la página ya existe, la actualiza."""
import json
from comun import req, guardar

SLUG = "enlaces"
WHATSAPP = "https://chat.whatsapp.com/JB2fnAS4jC20gdREeUOMuJ"
YOUTUBE = "https://www.youtube.com/playlist?list=PLyeNH4aNbTbhgnenWcFSK5z1haUzYzCXb"

BOTONES = [
    ("Patria al Mando: tabla y resultados", "https://npclatino.com/patria-al-mando/", False),
    ("Escena latina y esports", "https://npclatino.com/escena-latina/", False),
    ("Guías de videojuegos", "https://npclatino.com/noticias/videojuegos/guias/", False),
    ("Únete a la comunidad en WhatsApp", WHATSAPP, True),
    ("Entrevistas en YouTube", YOUTUBE, True),
]


def boton(texto, url, externo):
    extra = ' target="_blank" rel="noopener noreferrer"' if externo else ""
    return f'<a class="npc-bio-btn" href="{url}"{extra}>{texto}</a>'


HTML = """<!-- wp:html -->
<style>
.npc-bio{max-width:560px;margin:0 auto;text-align:center;font-family:inherit}
.npc-bio p.npc-bio-sub{color:#555;margin:0 0 18px}
.npc-bio-btn{display:block;background:#0b1530;color:#fff !important;text-decoration:none !important;font-weight:700;
 padding:14px 18px;border-radius:12px;margin:0 0 10px;border:2px solid #0b1530}
.npc-bio-btn:hover{background:#ff6b00;border-color:#ff6b00}
.npc-bio-btn.principal{background:#ff6b00;border-color:#ff6b00}
.npc-bio h2{margin:28px 0 12px;font-size:1.3em}
</style>
<div class="npc-bio">
<p class="npc-bio-sub">Noticias, guías y la escena gamer latina. Toca la nota que viste en Instagram 👇</p>
<a class="npc-bio-btn principal" href="#ultimas">Últimas noticias</a>
""" + "\n".join(boton(*b) for b in BOTONES) + """
<h2 id="ultimas">Últimas noticias</h2>
</div>
<!-- /wp:html -->
<!-- wp:latest-posts {"postsToShow":12,"displayPostDate":true,"displayFeaturedImage":true,"featuredImageSizeSlug":"medium","addLinkToFeaturedImage":true,"postLayout":"grid","columns":2} /-->"""

existente = req("GET", "/wp/v2/pages", params={"slug": SLUG, "status": "publish,draft", "context": "edit",
                                                "_fields": "id,link,status"})
datos = {"title": "Enlaces de NPC Latino", "slug": SLUG, "status": "publish", "content": HTML,
         "meta": {"_yoast_wpseo_metadesc": "Las últimas noticias, guías y la escena gamer latina de NPC Latino en "
                                           "un solo lugar: la página de enlaces de nuestro Instagram."}}
lista = existente.json() if existente.status_code == 200 else []
if lista:
    pid = lista[0]["id"]
    w = req("POST", f"/wp/v2/pages/{pid}", json=datos)
else:
    w = req("POST", "/wp/v2/pages", json=datos)
r = w.json() if w.headers.get("content-type", "").startswith("application/json") else {}
informe = {"http": w.status_code, "id": r.get("id"), "link": r.get("link"), "status": r.get("status"),
           "actualizada": bool(lista)}
guardar("pagina_enlaces.json", informe)
print(json.dumps(informe, ensure_ascii=False))
