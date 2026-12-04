"""Diagnóstico de npclatino.com por la API de WordPress. SOLO LEE: no cambia nada.
Deja el resultado en web/informes/diagnostico.json y un resumen en web/informes/diagnostico.md."""
import base64
import json
import os
import re
import time
from collections import Counter
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

SITIO = "https://npclatino.com"
API = SITIO + "/wp-json"
U, C = os.environ.get("NPC_WP_USUARIO", ""), os.environ.get("NPC_WP_CLAVE", "")
AUTH = {"Authorization": "Basic " + base64.b64encode(f"{U}:{C}".encode()).decode(), "User-Agent": "NPC Latino web"}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "informes")
os.makedirs(OUT, exist_ok=True)
R = {"fecha": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "errores": []}


def get(ruta, **params):
    r = requests.get(API + ruta, params=params, headers=AUTH, timeout=60)
    return r


def todos(ruta, campos, **params):
    out, p = [], 1
    while True:
        r = get(ruta, per_page=100, page=p, _fields=campos, **params)
        if r.status_code != 200:
            if p == 1:
                R["errores"].append(f"{ruta}: HTTP {r.status_code} {r.text[:200]}")
            break
        datos = r.json()
        out += datos
        if p >= int(r.headers.get("X-WP-TotalPages", 1)):
            break
        p += 1
    return out


def paso(nombre, f):
    try:
        R[nombre] = f()
    except Exception as e:
        R["errores"].append(f"{nombre}: {e.__class__.__name__}: {e}")


# 1. Quién soy y qué permisos tengo
def yo():
    r = get("/wp/v2/users/me", context="edit", _fields="id,name,roles,capabilities")
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}", "detalle": r.text[:200]}
    j = r.json()
    caps = j.get("capabilities", {})
    return {"nombre": j.get("name"), "roles": j.get("roles"),
            "puede": {k: bool(caps.get(k)) for k in ("manage_options", "activate_plugins", "delete_plugins",
                                                     "update_plugins", "manage_categories", "edit_others_posts",
                                                     "edit_theme_options")}}


# 2. Plugins y temas
def plugins():
    r = get("/wp/v2/plugins")
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}", "detalle": r.text[:200]}
    return [{"plugin": p["plugin"], "nombre": p["name"], "version": p["version"], "estado": p["status"]}
            for p in r.json()]


def temas():
    r = get("/wp/v2/themes")
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}"}
    return [{"tema": t.get("stylesheet"), "nombre": (t.get("name") or {}).get("rendered") if isinstance(t.get("name"), dict) else t.get("name"),
             "version": t.get("version"), "estado": t.get("status")} for t in r.json()]


# 3. Categorías y etiquetas
def categorias():
    cats = todos("/wp/v2/categories", "id,name,slug,count,parent")
    return sorted(cats, key=lambda c: -c["count"])


# 4. Notas: estados, categorías y enlaces internos
def notas():
    posts = todos("/wp/v2/posts", "id,link,date,title,categories,content", status="publish")
    total = len(posts)
    por_mes = Counter(p["date"][:7] for p in posts)
    sin_cat = [p["id"] for p in posts if not p["categories"] or p["categories"] == [1]]
    host = urlparse(SITIO).netloc
    def norm(u):
        u = u.split("#")[0].split("?")[0].rstrip("/")
        return re.sub(r"^https?://(www\.)?", "", u)
    links_de = {norm(p["link"]): p["id"] for p in posts}
    recibe = Counter()
    salientes = {}
    for p in posts:
        html = p["content"]["rendered"]
        hrefs = re.findall(r'href="([^"]+)"', html)
        internos = [h for h in hrefs if host in h and "/wp-content/" not in h]
        salientes[p["id"]] = len(internos)
        for h in internos:
            destino = links_de.get(norm(h))
            if destino and destino != p["id"]:
                recibe[destino] += 1
    huerfanas = [p for p in posts if recibe[p["id"]] == 0]
    sin_salientes = [p for p in posts if salientes[p["id"]] == 0]
    sin_h2 = sum(1 for p in posts if "<h2" not in p["content"]["rendered"])
    sin_img = sum(1 for p in posts if "<img" not in p["content"]["rendered"])
    return {"publicadas": total, "por_mes": dict(sorted(por_mes.items())[-14:]),
            "sin_categoria_o_solo_uncategorized": len(sin_cat),
            "huerfanas_sin_enlaces_entrantes": len(huerfanas),
            "sin_enlaces_internos_salientes": len(sin_salientes),
            "sin_subtitulos_h2": sin_h2, "sin_imagen_en_el_cuerpo": sin_img,
            "ultima": max((p["date"] for p in posts), default=None),
            "muestra_huerfanas": [{"id": p["id"], "titulo": p["title"]["rendered"][:90], "link": p["link"]}
                                   for p in huerfanas[:15]]}


def estados():
    out = {}
    for s in ("publish", "draft", "pending", "future", "private", "trash"):
        r = get("/wp/v2/posts", status=s, per_page=1, _fields="id")
        out[s] = int(r.headers.get("X-WP-Total", 0)) if r.status_code == 200 else f"HTTP {r.status_code}"
    return out


# 5. Páginas y menús
def paginas():
    return [{"id": p["id"], "titulo": p["title"]["rendered"], "slug": p["slug"], "estado": p["status"],
             "plantilla": p.get("template")} for p in todos("/wp/v2/pages", "id,title,slug,status,template",
                                                            status="publish,draft,private")]


def menus():
    m = todos("/wp/v2/menus", "id,name,slug,locations")
    out = []
    for x in m:
        items = todos("/wp/v2/menu-items", "id,title,url,parent,menu_order", menus=x["id"])
        out.append({"menu": x["name"], "ubicaciones": x.get("locations"),
                    "items": [{"titulo": re.sub(r"<[^>]+>", "", i["title"]["rendered"]), "url": i["url"],
                               "padre": i["parent"]} for i in sorted(items, key=lambda i: i["menu_order"])]})
    return out


# 6. Portada: HTML, recursos y SEO básico
def portada():
    t0 = time.time()
    r = requests.get(SITIO + "/", headers={"User-Agent": "Mozilla/5.0 (NPC diagnóstico)"}, timeout=60)
    total = time.time() - t0
    s = BeautifulSoup(r.text, "html.parser")
    scripts = s.find_all("script", src=True)
    estilos = s.find_all("link", rel=lambda v: v and "stylesheet" in v)
    dominios = Counter(urlparse(x.get("src") or x.get("href")).netloc for x in scripts + estilos)
    meta = s.find("meta", attrs={"name": "description"})
    return {"http": r.status_code, "segundos_html": round(total, 2), "kb_html": round(len(r.content) / 1024),
            "ttfb_aprox": round(r.elapsed.total_seconds(), 2),
            "scripts_externos": len(scripts), "scripts_en_linea": len(s.find_all("script", src=False)),
            "hojas_de_estilo": len(estilos), "imagenes": len(s.find_all("img")),
            "dominios_de_recursos": dict(dominios.most_common(15)),
            "h1": [h.get_text(" ", strip=True)[:120] for h in s.find_all("h1")],
            "title": s.title.get_text(strip=True) if s.title else None,
            "meta_description": meta.get("content") if meta else None,
            "cabeceras": {k: v for k, v in r.headers.items() if k.lower() in
                          ("server", "cache-control", "x-cache", "cf-cache-status", "x-powered-by", "content-encoding",
                           "x-litespeed-cache", "age")}}


# 7. Velocidad con Google PageSpeed (móvil y computadora)
def pagespeed():
    out = {}
    for estrategia in ("mobile", "desktop"):
        r = requests.get("https://www.googleapis.com/pagespeedonline/v5/runPagespeed",
                         params={"url": SITIO + "/", "strategy": estrategia, "category": ["performance", "seo", "accessibility", "best-practices"]},
                         timeout=120)
        if r.status_code != 200:
            out[estrategia] = f"HTTP {r.status_code}: {r.text[:150]}"
            continue
        lh = r.json()["lighthouseResult"]
        a = lh["audits"]
        out[estrategia] = {
            "puntajes": {k: round(v["score"] * 100) if v.get("score") is not None else None for k, v in lh["categories"].items()},
            "LCP": a["largest-contentful-paint"]["displayValue"], "CLS": a["cumulative-layout-shift"]["displayValue"],
            "TBT": a["total-blocking-time"]["displayValue"], "FCP": a["first-contentful-paint"]["displayValue"],
            "TTFB": a.get("server-response-time", {}).get("displayValue"),
            "peso_total": a["total-byte-weight"]["displayValue"],
            "peores": [{"auditoria": a[k]["title"], "ahorro": a[k].get("displayValue")} for k in
                       ("render-blocking-resources", "unused-javascript", "unused-css-rules", "uses-optimized-images",
                        "modern-image-formats", "offscreen-images", "uses-text-compression", "uses-long-cache-ttl")
                       if k in a and (a[k].get("score") or 1) < 0.9]}
        time.sleep(5)
    return out


for nombre, f in [("usuario", yo), ("plugins", plugins), ("temas", temas), ("categorias", categorias),
                  ("estados", estados), ("notas", notas), ("paginas", paginas), ("menus", menus),
                  ("portada", portada), ("pagespeed", pagespeed)]:
    paso(nombre, f)
    print(nombre, "ok" if nombre in R else "error")

json.dump(R, open(os.path.join(OUT, "diagnostico.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: R.get(k) for k in ("usuario", "estados", "errores")}, ensure_ascii=False, indent=1))
