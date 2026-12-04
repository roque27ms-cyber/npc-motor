"""Enlaces internos (aprobado por Roque, 4 dic 2026): a cada nota le agrega al final un bloque «Sigue leyendo»
con 2 o 3 notas del MISMO juego, torneo, jugador o equipo, dando prioridad a las notas huérfanas (las que
ninguna otra enlaza). Por tandas de 100. Antes de tocar una nota guarda su contenido original en
informes/respaldo_enlaces_01.json.gz. Para deshacer: deshacer_enlaces_01.py (quita solo el bloque)."""
import gzip, html, json, os, re, time
from collections import Counter
from comun import req, todos, guardar, OUT, SITIO

RESPALDO = f"respaldo_enlaces_{time.strftime('%Y%m%d_%H%M')}.json.gz"
MARCA_A, MARCA_B = "<!-- npc-sigue-leyendo -->", "<!-- /npc-sigue-leyendo -->"
VACIAS = set("""de la el los las un una y o en a con por para del al que se su sus es son ya the of and to in for on with
from as at by new nuevo nueva nuevos nuevas game games juego juegos videojuego videojuegos video gaming trailer tráiler
update actualización season temporada stage fase major round ronda team equipo esports news noticias official oficial
review análisis how why what cómo por qué qué este esta estos estas más gets gives says has have will can now ahora llega
llegan todo todos todas toda así sobre tras desde hasta entre cuando donde fecha precio gratis nueva nuevo primer primera
mejor mejores npc latino república dominicana rd guía guia lanzamiento anuncia anunciado confirma confirmado revela
revelado presenta disponible ya hoy año años día días semana mes edición versión parte capítulo final finales vs""".split())


def claves(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    ws = [w for w in re.findall(r"[A-Za-zÁÉÍÓÚÑÜáéíóúñü0-9]+", t) if len(w) > 1 and w.lower() not in VACIAS]
    out = {w.lower() for w in ws if (w[0].isupper() or any(c.isdigit() for c in w))
           and not re.fullmatch(r"(19|20)\d\d|\d", w)}
    return out


def norm(u):
    return re.sub(r"^https?://(www\.)?", "", u.split("#")[0].split("?")[0].rstrip("/"))


posts = todos("/wp/v2/posts", status="publish", context="edit", _fields="id,link,date,title,categories,content")
print("notas:", len(posts))
por_link = {norm(p["link"]): p["id"] for p in posts}
info = {}
entrantes = Counter()
for p in posts:
    crudo = p["content"].get("raw") or ""
    rend = p["content"].get("rendered") or ""
    for h in re.findall(r'href="([^"]+)"', rend):
        d = por_link.get(norm(h))
        if d and d != p["id"]:
            entrantes[d] += 1
    info[p["id"]] = {"id": p["id"], "link": p["link"], "fecha": p["date"],
                     "titulo": html.unescape(re.sub(r"<[^>]+>", "", p["title"].get("rendered") or p["title"].get("raw", ""))),
                     "cats": set(p["categories"]) - {1, 181}, "claves": claves(p["title"].get("rendered") or ""),
                     "crudo": crudo, "elementor": "elementor" in crudo.lower() or not crudo.strip(),
                     "ya": MARCA_A in crudo}
huerfanas_antes = sum(1 for i in info if entrantes[i] == 0)
print("huérfanas antes:", huerfanas_antes)

# índice inverso por clave para encontrar candidatas rápido
idx = {}
for i in info.values():
    for k in i["claves"]:
        idx.setdefault(k, set()).add(i["id"])
# claves demasiado comunes no dicen «mismo tema» (p. ej. «PlayStation», «Nintendo»)
comunes = {k for k, v in idx.items() if len(v) > 60}


def relacionadas(s):
    cand = Counter()
    for k in s["claves"] - comunes:
        for t in idx.get(k, ()):
            if t != s["id"]:
                cand[t] += 3
    out = []
    for t, base in cand.items():
        o = info[t]
        puntaje = base + (1 if s["cats"] & o["cats"] else 0) + (3 if entrantes[t] == 0 else 0) - min(entrantes[t], 5) * 0.3
        out.append((puntaje, o["fecha"], t))
    out.sort(reverse=True)
    return [t for _, _, t in out[:3]]


# primero las fuentes que no tienen enlaces, después el resto; huérfanas como destino preferido
fuentes = sorted(info.values(), key=lambda i: i["fecha"], reverse=True)
plan = []
for s in fuentes:
    if s["ya"] or s["elementor"]:
        continue
    rel = relacionadas(s)
    if len(rel) < 2:
        continue
    for t in rel:
        entrantes[t] += 1
    plan.append((s["id"], rel))
print("notas a modificar:", len(plan))

respaldo, hechos, errores, seguidos = {}, [], [], 0
for n, (sid, rel) in enumerate(plan, 1):
    s = info[sid]
    lis = "".join(f'<li><a href="{info[t]["link"]}">{html.escape(info[t]["titulo"])}</a></li>' for t in rel)
    bloque = f'\n\n{MARCA_A}\n<div class="npc-sigue-leyendo"><h3>Sigue leyendo</h3><ul>{lis}</ul></div>\n{MARCA_B}'
    respaldo[sid] = s["crudo"]
    r = req("POST", f"/wp/v2/posts/{sid}", json={"content": s["crudo"].rstrip() + bloque})
    if r.status_code == 200:
        hechos.append({"id": sid, "http": 200, "enlaza_a": rel}); seguidos = 0
    else:
        respaldo.pop(sid, None)
        errores.append({"id": sid, "http": r.status_code, "detalle": r.text[:200], "enlaza_a": rel}); seguidos += 1
        if seguidos >= 10:  # el servidor nos está frenando: paramos sin insistir y se sigue en otra corrida
            print("10 errores seguidos: paro. Último:", r.status_code, r.text[:300])
            break
    time.sleep(2)  # sin prisa: el hosting frena si van muy seguidas
    if n % 50 == 0:
        time.sleep(60)
    if n % 100 == 0:
        print(f"tanda {n // 100}: {n} notas, {len(errores)} errores")
        with gzip.open(os.path.join(OUT, RESPALDO), "wt", encoding="utf-8") as f:
            json.dump(respaldo, f, ensure_ascii=False)
        time.sleep(10)

with gzip.open(os.path.join(OUT, RESPALDO), "wt", encoding="utf-8") as f:
    json.dump(respaldo, f, ensure_ascii=False)
huerfanas_despues = sum(1 for i in info if entrantes[i] == 0)
resumen = {"notas": len(info), "huerfanas_antes": huerfanas_antes, "huerfanas_despues_estimado": huerfanas_despues,
           "modificadas": len(hechos), "errores": len(errores),
           "saltadas_elementor_o_vacias": sum(1 for i in info.values() if i["elementor"]),
           "ya_tenian_bloque": sum(1 for i in info.values() if i["ya"])}
print(resumen)
guardar("enlaces_01.json", {"resumen": resumen, "errores": errores[:50], "muestra": hechos[:20]})
