"""Spam de casinos (aprobado por Roque, 5 dic 2026): manda a la papelera las notas de casinos en línea
(se pueden restaurar 30 días desde Entradas → Papelera), quita los enlaces que les llegan desde los bloques
«Sigue leyendo» y revisa rastros de un posible hackeo (autores, usuarios administradores, fechas).
Antes de tocar nada guarda el contenido en informes/respaldo_casinos.json.gz."""
import gzip, html, json, os, re, time
from comun import req, todos, guardar, OUT

SPAM = re.compile(r"casino|ruleta|blackjack|crupier|tragamonedas|tragaperras|\bslots?\b|apuestas? (online|en l[ií]nea)", re.I)
MARCA_A, MARCA_B = "<!-- npc-sigue-leyendo -->", "<!-- /npc-sigue-leyendo -->"


def norm(u):
    return re.sub(r"^https?://(www\.)?", "", u.split("#")[0].split("?")[0].rstrip("/"))


posts = todos("/wp/v2/posts", status="publish,draft,pending,private,future", context="edit",
              _fields="id,link,date,modified,author,status,title,categories,content")
print("notas:", len(posts))
if not posts:
    raise SystemExit("La web no devolvió notas: no toco nada.")

spam = [p for p in posts if SPAM.search(html.unescape(p["title"].get("raw") or p["title"].get("rendered") or ""))
        and 12900 <= p["id"] <= 13300]
print("notas de casinos:", len(spam))
ids = {p["id"] for p in spam}
links = {norm(p["link"]) for p in spam}

# Rastros: quién las publicó y cuándo
usuarios = req("GET", "/wp/v2/users", params={"context": "edit", "per_page": 100, "_fields": "id,name,username,email,roles,registered_date"})
usuarios = usuarios.json() if usuarios.status_code == 200 else []
rastros = {"autores": sorted({p["author"] for p in spam}),
           "fechas": sorted({p["date"][:10] for p in spam}),
           "estados": sorted({p["status"] for p in spam}),
           "usuarios": [{k: u.get(k) for k in ("id", "name", "username", "email", "roles", "registered_date")} for u in usuarios]}
print("rastros:", json.dumps(rastros, ensure_ascii=False)[:1500])

respaldo = {p["id"]: {"titulo": p["title"].get("raw"), "link": p["link"], "contenido": p["content"].get("raw")} for p in spam}

# 1) Quitar de «Sigue leyendo» los enlaces que apuntan a notas de casinos (y los bloques de las propias notas spam no importan)
limpias = []
for p in posts:
    if p["id"] in ids:
        continue
    crudo = p["content"].get("raw") or ""
    if MARCA_A not in crudo:
        continue
    ini, fin = crudo.index(MARCA_A), crudo.index(MARCA_B) + len(MARCA_B) if MARCA_B in crudo else None
    if fin is None:
        continue
    bloque = crudo[ini:fin]
    lis = re.findall(r"<li>.*?</li>", bloque)
    malos = [li for li in lis if any(norm(h) in links for h in re.findall(r'href="([^"]+)"', li))]
    if not malos:
        continue
    nuevo = bloque
    for li in malos:
        nuevo = nuevo.replace(li, "")
    if not re.search(r"<li>", nuevo):
        nuevo = ""
    respaldo[f"bloque_{p['id']}"] = bloque
    r = req("POST", f"/wp/v2/posts/{p['id']}", json={"content": (crudo[:ini].rstrip() + ("\n\n" + nuevo if nuevo else "") + crudo[fin:])})
    limpias.append({"id": p["id"], "quitados": len(malos), "http": r.status_code})
    time.sleep(2)
print("notas con enlaces a casinos limpiadas:", len(limpias))

with gzip.open(os.path.join(OUT, "respaldo_casinos.json.gz"), "wt", encoding="utf-8") as f:
    json.dump(respaldo, f, ensure_ascii=False)

# 2) A la papelera (sin force: se pueden restaurar)
papelera = []
for p in spam:
    r = req("DELETE", f"/wp/v2/posts/{p['id']}")
    papelera.append({"id": p["id"], "titulo": html.unescape(p["title"].get("raw") or ""), "http": r.status_code})
    time.sleep(2)
print("a la papelera:", sum(1 for x in papelera if x["http"] == 200), "de", len(papelera))

guardar("casinos.json", {"resumen": {"notas_casino": len(spam), "papelera_ok": sum(1 for x in papelera if x["http"] == 200),
                                     "notas_limpiadas": len(limpias)},
                         "rastros": rastros, "papelera": papelera, "limpias": limpias})
