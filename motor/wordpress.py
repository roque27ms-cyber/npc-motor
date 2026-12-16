"""Publicación en npclatino.com por la API de WordPress (contraseña de aplicación)."""
import base64
import html
import os
import re

import requests

SITIO = os.environ.get("NPC_WP_URL", "https://npclatino.com").rstrip("/")
USUARIO = os.environ.get("NPC_WP_USUARIO", "").strip()
CLAVE = os.environ.get("NPC_WP_CLAVE", "").strip()
ESTADO = os.environ.get("NPC_WP_ESTADO", "draft")  # draft = borrador para que lo revises; publish = directo
CATEGORIAS = {"noticias": 181, "esports": 149, "opinion": 355}
UA = {"User-Agent": "NPC Latino motor"}


class _Hosting:
    """Llamadas a la web con una sesión que pasa el filtro anti-bots del hosting.
    A veces el hosting responde 409 con un reto de JavaScript (document.cookie = "humans_XXXX=1"):
    se guarda esa cookie y se repite la llamada. También espera y reintenta si responde 429 o 5xx."""
    RETO = re.compile(r'document\.cookie\s*=\s*"([A-Za-z0-9_]+)=([^";]*)')

    def __init__(self):
        self.s = requests.Session()

    def request(self, metodo, url, **kw):
        import time
        r = None
        for i in range(5):
            try:
                r = self.s.request(metodo, url, **kw)
            except requests.RequestException:
                if i == 4:
                    raise
                time.sleep(5 * (i + 1))
                continue
            m = self.RETO.search(r.text[:500]) if r.status_code == 409 else None
            if m:
                self.s.cookies.set(m.group(1), m.group(2), domain=re.sub(r"^https?://", "", SITIO).split("/")[0])
                time.sleep(2)
                continue
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(10 * (i + 1))
                continue
            return r
        return r

    def get(self, url, **kw):
        return self.request("GET", url, **kw)

    def post(self, url, **kw):
        return self.request("POST", url, **kw)


_web = _Hosting()


def disponible():
    return bool(USUARIO and CLAVE)


def _auth():
    t = base64.b64encode(f"{USUARIO}:{CLAVE}".encode()).decode()
    return {"Authorization": f"Basic {t}", **UA}


def titulos_recientes(n=100):
    """Titulares ya publicados (no hace falta clave): para no repetir temas."""
    try:
        r = _web.get(f"{SITIO}/wp-json/wp/v2/posts", params={"per_page": n, "_fields": "title"},
                         headers=UA, timeout=30)
        r.raise_for_status()
        return [re.sub(r"<[^>]+>|&#\d+;", "", p["title"]["rendered"]) for p in r.json()]
    except (requests.RequestException, ValueError, KeyError):
        return []


def subir_imagen(png, nombre, alt, tipo="image/png"):
    r = _web.post(f"{SITIO}/wp-json/wp/v2/media", data=png, timeout=90,
                      headers={**_auth(), "Content-Type": tipo,
                               "Content-Disposition": f'attachment; filename="{nombre}"'})
    r.raise_for_status()
    m = r.json()
    _web.post(f"{SITIO}/wp-json/wp/v2/media/{m['id']}", json={"alt_text": alt}, headers=_auth(), timeout=30)
    return m["id"], m.get("source_url")


VACIAS = set("de la el los las un una y o en a con por para del al que se su sus es son ya the of and to in for on "
             "with from as at by new nuevo nueva nuevos nuevas game games juego juegos videojuego video gaming "
             "trailer tráiler update actualización season temporada stage fase major round ronda team equipo "
             "esports news noticias official oficial review análisis how why what cómo por qué qué este esta "
             "estos estas más gets gives says has have will can now ahora llega llegan".split())


def _claves(texto):
    """Nombres propios del tema (juegos, sagas, personas, equipos): palabras con mayúscula o con números."""
    palabras = [w for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñ0-9]+", texto) if w.lower() not in VACIAS and len(w) > 1]
    return [w for w in palabras if w[0].isupper() or any(ch.isdigit() for ch in w)]


def relacionadas(texto, maximo=6):
    """Notas ya publicadas de npclatino.com sobre los MISMOS juegos, personas o equipos (para enlaces internos).
    Solo se aceptan las que comparten un nombre propio del tema en su título: nada de enlaces de relleno."""
    claves = _claves(texto)
    busquedas = [f"{a} {b}" for a, b in zip(claves, claves[1:])] + [w for w in claves if len(w) > 3]
    clave_set = {w.lower() for w in claves if (len(w) > 3 or any(ch.isdigit() for ch in w))
                 and not re.fullmatch(r"(19|20)\d\d", w)}  # los años no dicen que sea el mismo tema
    out, vistos = [], set()
    for q in list(dict.fromkeys(busquedas))[:10]:
        try:
            r = _web.get(f"{SITIO}/wp-json/wp/v2/posts", params={"search": q, "per_page": 3, "_fields": "link,title"},
                             headers=UA, timeout=30)
            if r.status_code != 200:
                continue
            for p in r.json():
                titulo = re.sub(r"<[^>]+>|&#\d+;", "", p["title"]["rendered"])
                comunes = clave_set & {w.lower() for w in _claves(titulo)}
                if p["link"] not in vistos and comunes:
                    vistos.add(p["link"])
                    out.append({"link": p["link"], "titulo": titulo})
        except (requests.RequestException, ValueError, KeyError):
            continue
        if len(out) >= maximo:
            break
    return out[:maximo]


def enlace_interno(frase):
    """Una nota ya publicada de npclatino.com relacionada con la frase clave (para el enlace interno de Yoast)."""
    for q in (frase, " ".join(frase.split()[:2]), frase.split()[0] if frase else ""):
        if not q:
            continue
        try:
            r = _web.get(f"{SITIO}/wp-json/wp/v2/posts", params={"search": q, "per_page": 1, "_fields": "link,title"},
                             headers=UA, timeout=30)
            if r.status_code == 200 and r.json():
                p = r.json()[0]
                return p["link"], re.sub(r"<[^>]+>|&#\d+;", "", p["title"]["rendered"])
        except (requests.RequestException, ValueError, KeyError):
            pass
    return None, None


def _figura_foto(src, alt):
    alt = (alt or "").replace('"', "&quot;")
    return (f'<figure class="wp-block-image size-large"><img src="{src}" alt="{alt}"/></figure>')


def _figura_video(vid):
    return ('<figure class="wp-block-embed is-type-video is-provider-youtube wp-block-embed-youtube '
            'wp-embed-aspect-16-9 wp-has-aspect-ratio"><div class="wp-block-embed__wrapper">\n'
            f'https://www.youtube.com/watch?v={vid}\n</div></figure>')


def _insertar_recursos(html, foto_src=None, alt="", videos=()):
    """Foto de la noticia después del primer párrafo y el video (si hay) antes del segundo subtítulo."""
    if foto_src:
        i = html.find("</p>")
        i = i + 4 if i >= 0 else 0
        html = html[:i] + _figura_foto(foto_src, alt) + html[i:]
    if videos:
        h2 = [m.start() for m in re.finditer(r"(?i)<h2", html)]
        i = h2[1] if len(h2) > 1 else (h2[0] if h2 else len(html))
        html = html[:i] + _figura_video(videos[0]) + html[i:]
    return html


# Autor: las noticias salen firmadas por «NPC» (usuario 4, término PublishPress 662);
# las de opinión/editorial (nota["tipo"] == "opinion"), por Roque Martinez (usuario 1, término 657).
AUTOR_ID = 4
AUTOR_TERMINO = 662
AUTOR_OPINION_ID = 1
AUTOR_OPINION_TERMINO = 657


def es_opinion(nota):
    return str(nota.get("tipo", "")).lower() in ("opinion", "opinión", "editorial")


def enlaces_externos_nueva_pestana(html_txt):
    """Todo enlace que lleve fuera de npclatino.com abre en pestaña nueva (regla de Roque, 13 dic 2026)."""
    def arreglar(m):
        tag = m.group(0)
        href = re.search(r'href="([^"]+)"', tag)
        if not href:
            return tag
        u = href.group(1)
        if not u.startswith("http") or "npclatino.com" in u:
            return tag
        if "target=" not in tag:
            tag = tag[:-1] + ' target="_blank">'
        if "rel=" not in tag:
            tag = tag[:-1] + ' rel="noopener noreferrer">'
        return tag
    return re.sub(r"<a\s[^>]*>", arreglar, html_txt)


def crear_entrada(nota, media_id=None, foto_src=None):
    """Borrador en WordPress. media_id = foto original de la noticia (destacada, nunca la pieza de Instagram);
    foto_src = su URL para ponerla también dentro del artículo. Solo se citan las fuentes oficiales."""
    if es_opinion(nota):
        cats = [CATEGORIAS["opinion"]]
        autor, termino = AUTOR_OPINION_ID, AUTOR_OPINION_TERMINO
    else:
        cats = [CATEGORIAS["noticias"]] + ([CATEGORIAS["esports"]] if nota.get("es_esports") else [])
        autor, termino = AUTOR_ID, AUTOR_TERMINO
    for slug in nota.get("categorias_extra") or []:  # p. ej. ["entrevista", "escena-latina"]
        try:
            c = _web.get(f"{SITIO}/wp-json/wp/v2/categories", params={"slug": slug, "_fields": "id"},
                         headers=_auth(), timeout=30).json()
            if c and c[0]["id"] not in cats:
                cats.append(c[0]["id"])
        except Exception as e:
            print(f"categoría {slug}: no pude agregarla ({e})")
    fuentes = "".join(f'<li><a href="{f["link"]}" rel="noopener" target="_blank">{f["fuente"]}</a></li>'
                      for f in nota.get("fuentes", []))
    interno = ""
    if "npclatino.com" not in nota["cuerpo_html"]:
        link, titulo = enlace_interno(nota.get("frase_clave", ""))
        interno = f'<p>Te puede interesar: <a href="{link}">{titulo}</a></p>' if link else ""
    cuerpo = _insertar_recursos(nota["cuerpo_html"], foto_src, nota.get("alt_imagen") or nota["titulo"],
                                nota.get("videos") or [])
    cuerpo = cuerpo + interno + (f"<h2>Fuentes oficiales</h2><ul>{fuentes}</ul>" if fuentes else "")
    cuerpo = enlaces_externos_nueva_pestana(cuerpo)
    datos = {"title": nota["titulo"], "slug": nota.get("slug") or None, "content": cuerpo,
             "excerpt": nota["extracto"], "status": ESTADO, "categories": cats,
             "author": autor, "ppma_author": [termino],
             "meta": {"_yoast_wpseo_focuskw": nota.get("frase_clave", ""),
                      "_yoast_wpseo_title": nota.get("titulo_seo", ""),
                      "_yoast_wpseo_metadesc": nota.get("meta_descripcion", "")}}
    if re.match(r"^\d{4}-\d{2}-\d{2}$", str(nota.get("fecha_evento") or "")):
        datos["meta"]["npc_fecha_evento"] = nota["fecha_evento"]
    if media_id:
        datos["featured_media"] = media_id
    r = _web.post(f"{SITIO}/wp-json/wp/v2/posts", json=datos, headers=_auth(), timeout=60)
    r.raise_for_status()
    p = r.json()
    return p["id"], p.get("link"), f"{SITIO}/wp-admin/post.php?post={p['id']}&action=edit"


def clave_evento(nombre):
    """Nombre normalizado para reconocer el mismo evento aunque venga escrito distinto (acentos, mayúsculas,
    paréntesis, «2027», signos): «Paraíso Gaming Fest 2027» = «Paraiso Gaming Fest» = «PARAÍSO GAMING FEST (RD)»."""
    import unicodedata
    t = unicodedata.normalize("NFKD", html.unescape(nombre or "")).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\(.*?\)", " ", t)
    t = re.sub(r"\b(19|20)\d{2}\b", " ", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def _mismo_evento(e, nombre, inicio, fin, enlace):
    """Mismo evento: igual enlace, o igual nombre normalizado con fechas que se tocan (o sin fechas que comparar)."""
    m = e.get("meta") or {}
    if enlace and m.get("npc_ev_enlace") == enlace:
        return True
    if clave_evento(e["title"]["rendered"]) != clave_evento(nombre):
        return False
    i2, f2 = m.get("npc_ev_inicio") or "", m.get("npc_ev_fin") or m.get("npc_ev_inicio") or ""
    if not (i2 and inicio):
        return True
    return not (fin < i2 or f2 < inicio)


_EVENTOS = None


def eventos_existentes(refrescar=False):
    """Todos los eventos de la agenda (una sola lectura por corrida)."""
    global _EVENTOS
    if _EVENTOS is None or refrescar:
        _EVENTOS, p = [], 1
        while True:
            r = _web.get(f"{SITIO}/wp-json/wp/v2/eventos", params={"per_page": 100, "page": p, "status": "publish,draft",
                         "context": "edit", "_fields": "id,title,meta"}, headers=_auth(), timeout=40)
            if r.status_code != 200:
                break
            _EVENTOS += r.json()
            if p >= int(r.headers.get("X-WP-TotalPages", 1)):
                break
            p += 1
    return _EVENTOS


def guardar_eventos(nota, post_id=None):
    """Agenda gamer: crea (o actualiza) los eventos que trae la nota en "agenda".
    Cada evento: {"nombre","inicio":"AAAA-MM-DD","fin","hora","lugar","ambito":"local|internacional","juego","enlace","resumen"}.
    Son datos de calendario con enlace oficial: salen publicados; apuntan a la nota cuando esta se publique."""
    hechos = []
    for ev in nota.get("agenda") or []:
        nombre, inicio = (ev.get("nombre") or "").strip(), (ev.get("inicio") or "").strip()
        if not nombre or not re.match(r"^\d{4}-\d{2}-\d{2}$", inicio) or not ev.get("enlace"):
            continue
        meta = {"npc_ev_inicio": inicio, "npc_ev_fin": ev.get("fin") or inicio, "npc_ev_hora": ev.get("hora", ""),
                "npc_ev_lugar": ev.get("lugar", ""), "npc_ev_ambito": "local" if ev.get("ambito") == "local" else "internacional",
                "npc_ev_juego": ev.get("juego", ""), "npc_ev_enlace": ev["enlace"]}
        if post_id:
            meta["npc_ev_nota"] = int(post_id)
        try:
            fin = ev.get("fin") or inicio
            igual = next((e for e in eventos_existentes() if _mismo_evento(e, nombre, inicio, fin, ev["enlace"])), None)
            if igual:
                # ya existe: no se duplica; solo se completa lo que le falte (no se pisa el enlace ni las fechas)
                viejo = igual.get("meta") or {}
                meta = {k: v for k, v in meta.items() if not viejo.get(k)}
                if post_id and not viejo.get("npc_ev_nota"):
                    meta["npc_ev_nota"] = int(post_id)
                if not meta:
                    continue
            datos = {"meta": meta}
            if not igual:
                datos.update({"title": nombre, "status": "publish", "excerpt": ev.get("resumen", "")})
            url = f"{SITIO}/wp-json/wp/v2/eventos" + (f"/{igual['id']}" if igual else "")
            r = _web.post(url, json=datos, headers=_auth(), timeout=30)
            r.raise_for_status()
            if not igual:
                eventos_existentes().append(r.json())  # para que la misma corrida no lo vuelva a crear
            hechos.append(nombre)
        except Exception as e:  # la agenda nunca frena la nota
            print(f"agenda: no pude guardar «{nombre}» ({e})")
    return hechos


def publicar(post_id):
    """Pasa un borrador a publicado (con la fecha de ahora) y devuelve su enlace."""
    r = _web.post(f"{SITIO}/wp-json/wp/v2/posts/{post_id}", json={"status": "publish", "date": None},
                      headers=_auth(), timeout=60)
    if r.status_code >= 400:  # algunas versiones no aceptan date=None
        r = _web.post(f"{SITIO}/wp-json/wp/v2/posts/{post_id}", json={"status": "publish"}, headers=_auth(), timeout=60)
    r.raise_for_status()
    return r.json().get("link")


def a_papelera(post_id):
    """Manda a la papelera un BORRADOR viejo (nunca toca lo publicado). Devuelve True si lo movió.
    La papelera de WordPress se puede restaurar durante 30 días."""
    r = _web.get(f"{SITIO}/wp-json/wp/v2/posts/{post_id}", params={"context": "edit", "_fields": "id,status"},
                     headers=_auth(), timeout=30)
    if r.status_code == 404:
        return True  # ya no existe
    r.raise_for_status()
    if r.json().get("status") not in ("draft", "pending", "auto-draft"):
        return False
    r = _web.request("DELETE", f"{SITIO}/wp-json/wp/v2/posts/{post_id}", headers=_auth(), timeout=30)
    r.raise_for_status()
    return True

