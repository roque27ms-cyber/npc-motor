"""Redacta la noticia con la voz de NPC Latino a partir de las fuentes del tema."""
import os
import re
from datetime import datetime

import captar
import wordpress
import ia

SISTEMA = """Eres redactor de NPC Latino (npclatino.com), portal dominicano de noticias de videojuegos y esports.
Sigue la GUÍA DE VOZ de la casa (va al final de estas instrucciones) y además:
- Párrafos cortos (2 a 4 frases). Frases claras, voz activa.
- Subtítulos <h2> en forma de pregunta o de dato concreto (ayudan en Google), por ejemplo «¿Cuándo llega a Switch 2?».
- Das contexto: qué pasó, por qué importa, antecedentes y qué viene después. Si toca a la comunidad
  dominicana o latina (jugadores como MenaRD, torneos, precios, horarios), dilo y destácalo.
- ENLACES EXTERNOS: citas las fuentes con enlace dentro del texto: «según <a href="URL">Medio</a>», al menos 2 veces
  si hay 2 fuentes o más. Solo URLs de la lista FUENTES.
- ENLACES INTERNOS: enlaza de forma natural, dentro de frases, al menos 2 notas de npclatino.com de la lista
  NOTAS DE NPC LATINO (si la lista trae menos, usa las que haya). Texto del enlace descriptivo, nunca «aquí».
  Solo URLs de esa lista: nunca inventes enlaces.
- Cierras con una pregunta a la comunidad. El artículo web NO lleva «link en la bio» ni llamados a Instagram.
- No afirmes cómo se siente la comunidad («está emocionada», «está ansiosa») si las fuentes no lo dicen.

REGLAS DURAS:
- Usa SOLO los datos de las fuentes que se te dan. No inventes cifras, fechas, nombres, citas, causas ni detalles.
  Si las fuentes no explican por qué pasó algo, NO lo supongas: dilo («todavía no se sabe…»).
  El contexto que agregues debe ser conocimiento general verificable (qué es el juego, su saga, su comunidad),
  nunca hechos nuevos sobre la noticia. Si una fuente es un rumor, dilo como rumor.
- Redacción 100 % propia (ver «Notas propias, no copias» en la guía): no copies frases, no sigas el orden ni los
  subtítulos de las fuentes; arranca por lo que más le importa al jugador latino, explica con tus palabras y cierra con
  una breve «lectura de NPC» (opinión marcada como opinión). Lo propio es el ángulo, el orden y la opinión: los DATOS
  salen solo de las fuentes. No agregues datos de memoria (otros juegos, personajes, jugadores, torneos) que no estén
  en las fuentes: si no está en las fuentes, no existe para esta nota. Cita las fuentes en los datos clave, no en cada párrafo.
- Si las fuentes están en inglés o japonés, tradúcelas.
- Entre 450 y 750 palabras en el cuerpo: desarrolla cada subtítulo con 2 o 3 párrafos.

Responde SOLO con un objeto JSON válido, sin texto antes ni después:
{"titulo": "titular para la web, máx. 75 caracteres, con la palabra clave al inicio",
 "slug": "slug-corto-sin-acentos",
 "extracto": "1 o 2 frases para Google (máx. 155 caracteres)",
 "cuerpo_html": "<p>...</p><h2>...</h2><p>...</p>",
 "titular_naranja": "la parte del titular de Instagram que va en naranja: el sujeto y lo que pasó (2 a 5 palabras)",
 "titular_blanco": "el resto del titular de Instagram (3 a 8 palabras); juntos no pasan de 12 palabras",
 "etiqueta": "NOTICIAS o ESPORTS, según la regla de categoría de la guía",
 "caption": "texto para Instagram: gancho de 1 línea, 2 o 3 frases de contexto, pregunta a la comunidad y «Lee la nota completa en npclatino.com (link en la bio)»",
 "hashtags": ["#NPCLatino", "#SoloParaGamers", "... 6 a 10 en total"],
 "es_esports": true solo si la etiqueta es ESPORTS}"""

GUIA = open(os.path.join(os.path.dirname(__file__), "..", "guia_voz.md"), encoding="utf-8").read()
SISTEMA = SISTEMA + "\n\nGUÍA DE VOZ:\n" + GUIA


def _numeros(t):
    return set(re.sub(r"[.,]", "", n) for n in re.findall(r"\d[\d.,]*\d|\d", t or ""))


def _plano(t):
    import unicodedata
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c)))


TRANSICION = re.compile(r"\b(además|también|sin embargo|por eso|por lo tanto|mientras tanto|por otro lado|primero|después|"
                        r"luego|finalmente|en resumen|así que|aunque|incluso|de hecho|por ejemplo|en cambio|por último|"
                        r"es decir|sobre todo|al mismo tiempo|ahora|por su parte|asimismo|no obstante)\b", re.I)


BLANDAS = ("frases pasan", "transición", "párrafos de más")


def revisar_yoast(j, solo_claves=False):
    """Reglas de Yoast que se pueden comprobar con el texto. Devuelve la lista de fallas (vacía = bien).
    solo_claves=True: solo las que bloquean (frase clave, títulos, metas); la legibilidad queda como aviso."""
    f = revisar_yoast_todo(j)
    return [x for x in f if not x.startswith(BLANDAS) and not any(b in x for b in BLANDAS)] if solo_claves else f


def revisar_yoast_todo(j):
    f = []
    kw = _plano(j.get("frase_clave", "")).strip()
    if not (2 <= len(kw.split()) <= 4):
        return ["la frase clave debe tener de 2 a 4 palabras"]
    html = j["cuerpo_html"]
    texto = _plano(re.sub(r"<[^>]+>", " ", html))
    parrafos = [re.sub(r"<[^>]+>", " ", p) for p in re.findall(r"(?is)<p[^>]*>(.*?)</p>", html)]
    h2 = [_plano(re.sub(r"<[^>]+>", " ", h)) for h in re.findall(r"(?is)<h2[^>]*>(.*?)</h2>", html)]
    ts = j.get("titulo_seo", "")
    md = j.get("meta_descripcion", "")
    if len(ts) > 60 or kw not in _plano(ts)[:len(kw) + 15]:
        f.append("título SEO de máx. 60 caracteres que empiece con la frase clave")
    if not (120 <= len(md) <= 156) or kw not in _plano(md):
        f.append(f"meta descripción de 120 a 155 caracteres con la frase clave (tiene {len(md)})")
    if not parrafos or kw not in _plano(parrafos[0]):
        f.append("la frase clave debe estar en el primer párrafo")
    if not any(kw in h for h in h2):
        f.append("la frase clave debe estar en al menos un subtítulo H2")
    if kw.replace(" ", "-") not in _plano(j.get("slug", "")).replace(" ", "-"):
        f.append("el slug debe contener la frase clave")
    palabras = len(texto.split())
    veces = texto.count(kw)
    dens = 100 * veces / max(palabras, 1)  # como Yoast: apariciones por cada 100 palabras
    if not (0.5 <= dens <= 3.0):
        f.append(f"densidad de la frase clave {dens:.1f} % (debe estar entre 0.5 % y 3 %; hoy aparece {veces} veces)")
    frases = [x for x in re.split(r"(?<=[.!?])\s+", re.sub(r"<[^>]+>", " ", html)) if len(x.split()) > 2]
    largas = sum(1 for x in frases if len(x.split()) > 20)
    if frases and largas / len(frases) > 0.25:
        f.append(f"{largas} de {len(frases)} frases pasan de 20 palabras (máx. 25 %)")
    if frases and sum(1 for x in frases if TRANSICION.search(x)) / len(frases) < 0.3:
        f.append("usa palabras de transición en al menos 3 de cada 10 frases")
    if any(len(p.split()) > 150 for p in parrafos):
        f.append("hay párrafos de más de 150 palabras")
    return f


SEO = """Eres el editor SEO de NPC Latino y trabajas con Yoast SEO. Recibes un artículo ya escrito.
Tu trabajo: elegir la frase clave y ajustar el artículo para que cumpla las reglas de Yoast SIN cambiar los datos,
sin inventar nada y sin perder la voz de la guía (persona del nicho, español latino neutro, sin muletillas fijas ni frases de relleno).
Reglas:
- frase_clave: 2 a 4 palabras, lo que un latino buscaría en Google sobre esta noticia.
- titulo_seo: máx. 60 caracteres y EMPIEZA con la frase clave.
- meta_descripcion: entre 120 y 155 caracteres e incluye la frase clave.
- La frase clave aparece literal en el primer párrafo, en al menos un <h2> y en total entre 3 y 6 veces.
- Frases cortas (máx. 20 palabras), palabras de transición (además, también, por eso, sin embargo, mientras tanto,
  por otro lado, después, finalmente) en al menos 3 de cada 10 frases, voz activa.
- Conserva TODOS los enlaces <a href> tal cual (externos a las fuentes e internos a npclatino.com).
Responde SOLO un JSON: {"frase_clave":"...","titulo_seo":"...","meta_descripcion":"...","cuerpo_html":"<p>...</p>..."}"""


def _slug(t):
    return re.sub(r"[^a-z0-9]+", "-", _plano(t)).strip("-")[:70]


def pase_seo(nota, fuentes=(), internas=(), material_txt=""):
    """Segunda pasada: frase clave, títulos y metas de Yoast. Devuelve (nota, avisos de legibilidad)."""
    def validar(j):
        if not isinstance(j.get("cuerpo_html"), str) or len(re.sub(r"<[^>]+>", " ", j["cuerpo_html"]).split()) < 280:
            return "devuelve el artículo completo en cuerpo_html"
        prueba = {**nota, **j, "slug": _slug(j.get("frase_clave", ""))}
        falla = revisar_yoast(prueba, solo_claves=True) + revisar_enlaces(j["cuerpo_html"], fuentes, internas)
        if material_txt and copia(j["cuerpo_html"], material_txt) > 0.05:
            falla.append("no copies frases de las fuentes")
        return "; ".join(falla) if falla else None

    msg = (f"Titular: {nota['titulo']}\nArtículo:\n{nota['cuerpo_html']}")
    j, modelo = ia.chat_json(SEO, msg, validar, temperatura=0.3)
    if not j:
        return None, modelo
    nota = {**nota, **{k: j[k] for k in ("frase_clave", "titulo_seo", "meta_descripcion", "cuerpo_html")}}
    kw = nota["frase_clave"].strip()
    nota["slug"] = _slug(kw)  # slug corto: solo la frase clave
    nota["alt_imagen"] = f"{kw}: {nota['titulo']}"[:120]
    nota["extracto"] = nota["meta_descripcion"]
    return nota, revisar_yoast(nota)


def material(candidata, max_articulos=3):
    """Arma el material: titulares y resúmenes de todas las fuentes, y el texto completo de las mejores."""
    piezas, imagen, total = [], None, 0
    for i, f in enumerate(candidata["fuentes"][:8]):
        f["link"] = captar.enlace_real(f["link"])  # Google News → medio original (también para citar)
        texto = ""
        if i < max_articulos:
            texto, og = captar.texto_articulo(f["link"])
            total += len(texto)
            for img in (og, f.get("imagen")):
                if not imagen and captar.imagen_valida(img):
                    imagen = img
        elif not imagen and captar.imagen_valida(f.get("imagen")):
            imagen = f.get("imagen")
        piezas.append(f"### Fuente {i + 1}: {f['fuente']} ({f['idioma']}) — {f['link']}\n"
                      f"Titular: {f['titulo']}\nResumen: {f['resumen']}\n"
                      + (f"Texto: {texto}\n" if texto else ""))
    return "\n".join(piezas), imagen, total


def _ngramas(t, n=8):
    w = re.findall(r"\w+", _plano(re.sub(r"<[^>]+>", " ", t)))
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def copia(html, material_txt, n=8):
    """Parte del texto que repite secuencias de 8 palabras de las fuentes (0 a 1)."""
    propio = _ngramas(html, n)
    return len(propio & _ngramas(material_txt, n)) / max(len(propio), 1)


def _enlaces(html):
    return re.findall(r'href="([^"]+)"', html or "")


def revisar_enlaces(html, fuentes, internas):
    """Enlaces obligatorios: externos (fuentes) e internos (npclatino.com), y ninguno inventado."""
    f = []
    links = _enlaces(html)
    ext_ok = {x["link"] for x in fuentes}
    int_ok = {x["link"] for x in internas}
    inventados = [l for l in links if l not in ext_ok and l not in int_ok]
    if inventados:
        f.append(f"enlaces que no están en las listas (no inventes URLs): {inventados[:3]}")
    if not any(l in ext_ok for l in links):
        f.append("falta al menos un enlace externo a la fuente dentro del texto")
    minimo = min(2, len(internas))
    if sum(1 for l in set(links) if l in int_ok) < minimo:
        f.append(f"faltan enlaces internos: pon al menos {minimo} a notas de la lista NOTAS DE NPC LATINO")
    return f


MIN_TEXTO = 700  # caracteres de texto real de las fuentes; con menos, la IA rellenaría inventando


def redactar(candidata):
    """Devuelve (nota, imagen_url, modelo|error)."""
    mat, imagen, total = material(candidata)
    if total < MIN_TEXTO:
        return None, imagen, ("las fuentes no traen texto suficiente para escribir sin inventar "
                              f"({total} caracteres); elige otra noticia o pega el enlace del medio original")
    internas = wordpress.relacionadas(candidata["titular"] + " " + " ".join(f["titulo"] for f in candidata["fuentes"][:3]))
    lista_int = "\n".join(f"- {x['titulo']} — {x['link']}" for x in internas) or "(ninguna)"
    permitidos = _numeros(mat + " " + candidata["titular"]) | {str(datetime.now().year), str(datetime.now().year + 1)}

    def validar(j):
        for k in ("titulo", "cuerpo_html", "titular_naranja", "titular_blanco", "caption", "extracto"):
            if not isinstance(j.get(k), str) or not j[k].strip():
                return f"falta {k}"
        palabras = len(re.sub(r"<[^>]+>", " ", j["cuerpo_html"]).split())
        if palabras < 300:
            return f"cuerpo corto ({palabras} palabras)"
        # Ningún número que no esté en las fuentes (años y cifras inventadas = noticia falsa).
        enl = revisar_enlaces(j["cuerpo_html"], candidata["fuentes"], internas)
        if enl:
            return "; ".join(enl)
        c = copia(j["cuerpo_html"], mat)
        if c > 0.05:
            return (f"el {c:.0%} del texto repite frases de las fuentes: reescribe con tus palabras, "
                    "con otro orden y tu propio ángulo")
        inventados = [n for n in _numeros(re.sub(r"<[^>]+>|https?://\S+", " ", j["cuerpo_html"] + " " + j["titulo"]))
                      if n not in permitidos and len(n) > 1]
        if inventados:
            return f"cifras que no están en las fuentes: {inventados[:5]}"
        return None

    mensaje = f"TEMA: {candidata['titular']}\n\nFUENTES:\n{mat}\n\nNOTAS DE NPC LATINO (para enlaces internos):\n{lista_int}"
    nota, modelo = ia.chat_json(SISTEMA, mensaje, validar)
    if nota:
        con_seo, avisos = pase_seo(nota, candidata["fuentes"], internas, mat)
        if con_seo:
            con_seo["copia_pct"] = round(100 * copia(con_seo["cuerpo_html"], mat), 1)
        if not con_seo:
            return None, imagen, f"SEO de Yoast sin cumplir: {avisos}"
        nota = con_seo
        nota["avisos_yoast"] = avisos
        nota["etiqueta"] = "ESPORTS" if str(nota.get("etiqueta", "")).strip().upper() == "ESPORTS" else "NOTICIAS"
        nota["es_esports"] = nota["etiqueta"] == "ESPORTS"
        nota["cuerpo_html"] = re.sub(r"[^.!?¡>]*link en la bio[^<]*", "", nota["cuerpo_html"], flags=re.I)
        nota["extracto"] = nota.get("meta_descripcion") or nota["extracto"]
        nota["hashtags"] = [h if h.startswith("#") else "#" + h for h in (nota.get("hashtags") or [])][:10]
        if "#NPCLatino" not in nota["hashtags"]:
            nota["hashtags"].insert(0, "#NPCLatino")
        nota["fuentes"] = [{"fuente": f["fuente"], "link": f["link"]} for f in candidata["fuentes"][:8]]
    return nota, imagen, modelo
