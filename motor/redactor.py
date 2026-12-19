"""Redacta la noticia con la voz de NPC Latino a partir de las fuentes del tema."""
import json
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
- FUENTES OFICIALES: solo se citan y se enlazan las fuentes OFICIALES (la empresa, la plataforma, el estudio o el
  organizador del torneo) de la lista FUENTES OFICIALES: «según anunció <a href="URL">PlayStation</a>». Al menos 1 enlace
  si la lista trae alguna. NUNCA nombres ni enlaces a otros medios (Vandal, IGN, 3DJuegos, Esports Insider, etc.): sus
  datos se usan, pero no se citan. Si la lista está vacía, no pongas enlaces externos; atribuye los datos a la empresa
  o al organizador («Capcom confirmó…», «según el organizador…») solo si la fuente dice que lo confirmó ella.
- ENLACES INTERNOS: enlaza de forma natural, dentro de frases, 1 o 2 notas de npclatino.com de la lista
  NOTAS DE NPC LATINO, SOLO si tratan del mismo juego, saga, jugador, equipo o torneo. Si ninguna tiene relación
  real, no enlaces ninguna: nunca fuerces una frase para meter un enlace. Texto descriptivo, nunca «aquí».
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
  en las fuentes: si no está en las fuentes, no existe para esta nota.
- Si las fuentes están en inglés o japonés, tradúcelas.
- Entre 300 y 600 palabras en el cuerpo, según lo que den las fuentes. Mejor corta y sólida que larga con relleno:
  cada párrafo debe aportar un dato, contexto útil o qué significa para el jugador. Nada de frases genéricas
  («la escena exige máxima regularidad», «esto demuestra que…») ni de repetir lo ya dicho.

Responde SOLO con un objeto JSON válido, sin texto antes ni después:
{"titulo": "titular para la web, máx. 75 caracteres, con la palabra clave al inicio",
 "slug": "slug-corto-sin-acentos",
 "extracto": "1 o 2 frases para Google (máx. 155 caracteres)",
 "cuerpo_html": "<p>...</p><h2>...</h2><p>...</p>",
 "titular_naranja": "la parte del titular de Instagram que va en naranja: el sujeto y lo que pasó (2 a 5 palabras)",
 "titular_blanco": "el resto del titular de Instagram (3 a 8 palabras); juntos no pasan de 12 palabras",
 "etiqueta": "NOTICIAS o ESPORTS, según la regla de categoría de la guía",
 "caption": "texto para Instagram de 600 a 1100 caracteres en párrafos cortos separados por línea en blanco: gancho de 1 línea; qué pasó (2-3 frases con nombres, fechas y cifras de las fuentes); contexto y por qué importa al jugador latino (2-3 frases); un detalle concreto más; pregunta a la comunidad; y «Lee la nota completa en npclatino.com (link en la bio)»",
 "hashtags": ["#NPCLatino", "#SoloParaGamers", "... 5 en total como máximo (límite de Instagram)"],
 "es_esports": true solo si la etiqueta es ESPORTS,
 "fecha_evento": "AAAA-MM-DD solo si la nota anuncia algo con fecha concreta y futura para el jugador (lanzamiento, evento en vivo, torneo, actualización, temporada); si no, cadena vacía",
 "agenda": [{"nombre": "nombre oficial del torneo, feria o presentación", "inicio": "AAAA-MM-DD", "fin": "AAAA-MM-DD o vacío", "hora": "texto o vacío", "lugar": "ciudad, país o En línea", "ambito": "local (RD) o internacional", "juego": "juego(s)", "enlace": "URL oficial", "resumen": "una línea"}] (solo eventos con fecha confirmada por fuente oficial; lista vacía si no hay)}"""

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
    # Como Yoast: cada bloque (párrafo, subtítulo, elemento de lista) se divide en frases por separado.
    bloques = re.split(r"(?i)</?(?:p|h[1-6]|li|ul|ol|blockquote|figure|figcaption)[^>]*>", html)
    frases = [x for b in bloques for x in re.split(r"(?<=[.!?])\s+", re.sub(r"<[^>]+>", " ", b).strip())
              if len(x.split()) > 2]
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
- Conserva TODOS los enlaces <a href> tal cual (externos a fuentes oficiales e internos a npclatino.com).
- No nombres medios (Vandal, IGN, 3DJuegos, Esports Insider…): solo empresas, plataformas u organizadores.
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
    """Arma el material: titulares y resúmenes de todas las fuentes, y el texto completo de las mejores.
    Devuelve (texto, imagen, total, oficiales, videos): oficiales = fuentes oficiales que se pueden citar
    (las de la lista y las que enlazan los artículos); videos = ids de YouTube para insertar en la nota.
    La foto se toma primero de una fuente oficial."""
    piezas, total, oficiales, videos = [], 0, [], []
    img_oficial, img_medio = None, None

    def agrega_oficial(nombre, link):
        if link not in {o["link"] for o in oficiales}:
            oficiales.append({"fuente": nombre, "link": link})

    for i, f in enumerate(candidata["fuentes"][:8]):
        f["link"] = captar.enlace_real(f["link"])  # Google News → medio original
        nombre_of = captar.nombre_oficial(f["link"], f.get("fuente", ""))
        if nombre_of:
            agrega_oficial(nombre_of, f["link"])
        vid = captar.id_youtube(f["link"])
        if vid and vid not in videos:
            videos.append(vid)
        texto, og = "", None
        if i < max_articulos:
            a = captar.analizar_articulo(f["link"])
            texto, og = a["texto"], a["og"]
            total += len(texto)
            for o in a["oficiales"]:
                agrega_oficial(o["fuente"], o["link"])
            videos += [v for v in a["videos"] if v not in videos]
        for img in (og, f.get("imagen")):
            if captar.imagen_valida(img):
                if nombre_of and not img_oficial:
                    img_oficial = img
                elif not img_medio:
                    img_medio = img
        marca = (f"OFICIAL ({nombre_of}) — se puede citar y enlazar: {f['link']}" if nombre_of
                 else "medio — usa sus datos, pero NO lo nombres ni lo enlaces")
        piezas.append(f"### Fuente {i + 1} [{marca}] ({f['idioma']})\n"
                      f"Titular: {f['titulo']}\nResumen: {f['resumen']}\n"
                      + (f"Texto: {texto}\n" if texto else ""))
    return "\n".join(piezas), img_oficial or img_medio, total, oficiales[:5], videos[:2]


def _ngramas(t, n=8):
    w = re.findall(r"\w+", _plano(re.sub(r"<[^>]+>", " ", t)))
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def copia(html, material_txt, n=8):
    """Parte del texto que repite secuencias de 8 palabras de las fuentes (0 a 1)."""
    propio = _ngramas(html, n)
    return len(propio & _ngramas(material_txt, n)) / max(len(propio), 1)


def _enlaces(html):
    return re.findall(r'href="([^"]+)"', html or "")


MEDIOS = re.compile(r"\b(Vandal|IGN|3D ?Juegos|Hobby ?Consolas|Vida ?Extra|Xataka|Eurogamer|GameSpot|Polygon|Kotaku|"
                    r"Destructoid|Esports Insider|Esports\.net|Dot Esports|EventHubs|VGC|Video Games Chronicle|LevelUp|"
                    r"Nintenderos|TierraGamer|Tierra Gamer|ElOtroLado|AnaitGames|Atomix|Dekazeta|Game Informer|"
                    r"GamesRadar|Automaton|AUTOMATON|This Week in Videogames|The Game Business|Digital Foundry|"
                    r"Ars Technica|Famitsu|4Gamer|Hobbyconsolas)\b")


def revisar_enlaces(html, fuentes, internas):
    """Enlaces: externos solo a fuentes oficiales, internos a npclatino.com, ninguno inventado y sin nombrar medios."""
    f = []
    links = _enlaces(html)
    ext_ok = {x["link"] for x in fuentes}
    int_ok = {x["link"] for x in internas}
    inventados = [l for l in links if l not in ext_ok and l not in int_ok]
    if inventados:
        f.append(f"enlaces que no están en las listas (no inventes URLs): {inventados[:3]}")
    if ext_ok and not any(l in ext_ok for l in links):
        f.append("falta al menos un enlace a una FUENTE OFICIAL dentro del texto")
    nombrados = sorted(set(MEDIOS.findall(re.sub(r"<[^>]+>", " ", html or ""))))
    if nombrados:
        f.append(f"no nombres medios, solo fuentes oficiales: quita {nombrados[:4]}")
    # Los internos ya vienen filtrados por relación con el tema; no se obligan (el motor pone «Te puede interesar»).
    return f


# ======================= Verificación de hechos (anti-alucinaciones) =======================
COMUNES = set("""npc latino npclatino república dominicana rd latinoamérica latam lectura fuentes oficiales te puede interesar
enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre lunes martes miércoles jueves
viernes sábado domingo pc playstation xbox nintendo switch steam ps5 ps4 series méxico colombia argentina chile perú
estados unidos españa japón youtube twitch instagram tiktok x discord descubre conoce mira aprende revisa gaming gamer gamers este esta estos estas ese esa eso aquí allí además américa latina hispanoamérica centroamérica sudamérica caribe""".split())


def nombres_sin_fuente(html, mat):
    """Nombres propios del texto (palabras con mayúscula que no abren frase) que no aparecen en el material."""
    texto = re.sub(r"<[^>]+>", " ", html)
    base = _plano(mat)
    sueltos = set()
    for frase in re.split(r"(?<=[.!?:¿¡«])\s+|\n", texto):
        palabras = re.findall(r"[A-ZÁÉÍÓÚÑ][\w'’\-]+", frase)
        for w in palabras[1:] if frase.strip().lstrip("¿¡«\"“(—-– ")[:1].isupper() else palabras:
            pw = _plano(w)
            if len(pw) > 2 and pw not in COMUNES and pw not in base:
                sueltos.add(w)
    return sorted(sueltos)


VERIFICADOR = """Eres el verificador de hechos de NPC Latino. Recibes el MATERIAL (las fuentes) y una NOTA escrita a partir de él.
Revisa cada afirmación de hecho de la nota: nombres, cargos, fechas, cifras, resultados, quién dijo qué y relaciones causa-efecto.
Una afirmación está respaldada si el material la dice o la implica claramente. La opinión marcada como de NPC («En nuestra opinión»)
y el contexto general muy conocido (qué es un juego o una saga) no cuentan como dudas.
Responde SOLO JSON: {"dudas": [{"frase": "fragmento exacto de la nota", "motivo": "qué no está en el material o qué lo contradice"}]}
Lista vacía si todo está respaldado. No inventes dudas para parecer riguroso."""


def verificar(nota, mat):
    """Segunda IA que compara la nota con el material. Devuelve la lista de dudas (vacía = todo respaldado)."""
    try:
        import liquipedia
        extra = liquipedia.fichas_de(nota)
    except Exception:
        extra = ""
    if extra:  # fichas de jugadores/equipos de Liquipedia: referencia para nombres, equipos, fechas y títulos
        mat = mat + "\n\n" + extra
    # También las láminas de Instagram: titular de portada, claves y pregunta (doble revisión de datos).
    laminas = " ".join([nota.get("titular_naranja", ""), nota.get("titular_blanco", "")] + list(nota.get("claves") or [])
                       + [nota.get("pregunta", "")])
    texto = re.sub(r"<[^>]+>", " ", nota.get("titulo", "") + "\n" + nota.get("cuerpo_html", "") + "\n" + nota.get("caption", "")
                   + "\nLÁMINAS DE INSTAGRAM: " + laminas)
    msg = f"MATERIAL:\n{mat[:24000]}\n\nNOTA:\n{texto}"
    def ok(j):
        return None if isinstance(j, dict) and isinstance(j.get("dudas"), list) else "falta la lista dudas"
    try:
        j, _ = ia.chat_json(VERIFICADOR, msg, ok, max_tokens=2000, temperatura=0.1)
    except Exception as e:
        return [{"frase": "", "motivo": f"no se pudo verificar ({e.__class__.__name__})"}]
    if not j:
        return [{"frase": "", "motivo": "no se pudo verificar (sin respuesta de la IA)"}]
    return [d for d in j["dudas"] if isinstance(d, dict)][:8]


CORRECTOR = """Eres el corrector de NPC Latino. Recibes una nota (JSON) y una lista de DUDAS: frases que el
verificador no encontró respaldadas en el material. Corrige SOLO esas frases: quítalas, o reescríbelas para que
digan únicamente lo que el material sí dice. No agregues datos nuevos, no cambies nada más, mantén el tono y el HTML.
Si una duda afecta también al caption, a las claves o a la pregunta, corrígela ahí también.
Devuelve el mismo JSON con las mismas claves (titulo, cuerpo_html, caption y, si venían, claves, pregunta,
titular_naranja, titular_blanco)."""

CAMPOS_CORREGIBLES = ("titulo", "cuerpo_html", "caption", "claves", "pregunta", "titular_naranja", "titular_blanco")


def corregir_dudas(nota, mat):
    """Si el chequeo encontró frases sin respaldo, una IA las corrige y se vuelve a verificar.
    Devuelve la nota corregida (o la original si la corrección no sirve) con sus dudas finales."""
    dudas = [d for d in (nota.get("dudas") or []) if d.get("frase")]
    if not dudas:
        return nota
    parte = {k: nota[k] for k in CAMPOS_CORREGIBLES if k in nota}
    palabras = len(re.sub(r"<[^>]+>", " ", nota.get("cuerpo_html", "")).split())
    def ok(j):
        if not isinstance(j, dict) or any(k not in j for k in parte):
            return "faltan claves: devuelve el mismo JSON completo"
        if len(re.sub(r"<[^>]+>", " ", j.get("cuerpo_html", "")).split()) < palabras * 0.7:
            return "recortaste demasiado: corrige solo las frases con dudas"
        return None
    msg = (f"MATERIAL:\n{mat[:20000]}\n\nDUDAS:\n" + "\n".join(f"- «{d['frase']}» → {d.get('motivo', '')}" for d in dudas)
           + "\n\nNOTA (JSON):\n" + json.dumps(parte, ensure_ascii=False))
    try:
        j, _ = ia.chat_json(CORRECTOR, msg, ok, max_tokens=6000, temperatura=0.1)
    except Exception as e:
        print(f"corrector: falló ({e.__class__.__name__})")
        return nota
    if not j:
        return nota
    corregida = {**nota, **{k: j[k] for k in parte}}
    corregida["dudas"] = verificar(corregida, mat)
    corregida["dudas_corregidas"] = len(dudas)
    corregida["nombres_sin_fuente"] = nombres_sin_fuente(corregida["titulo"] + ". " + corregida["cuerpo_html"], mat)
    return corregida


def resumen_verificacion(nota):
    """Texto para la columna Verificación. Nunca empieza con «OK»: la aprobación final la da Claude/el editor."""
    dudas = nota.get("dudas") or []
    sueltos = nota.get("nombres_sin_fuente") or []
    previas = nota.get("dudas_corregidas")
    if not dudas and not sueltos:
        extra = f" (corrigió {previas} frase(s) sin respaldo)" if previas else ""
        return f"Chequeo automático limpio{extra}: todo respaldado por las fuentes (falta revisión del editor)"
    partes = [f"«{d.get('frase','')[:80]}» → {d.get('motivo','')[:120]}" for d in dudas]
    if sueltos:
        partes.append("nombres que no están en las fuentes: " + ", ".join(sueltos[:8]))
    return "DUDAS del chequeo automático: " + " | ".join(partes)


# Restos de conversación con la IA o notas para el editor que no deben salir publicados (5 dic 2026: 6 notas los tenían).
RESTOS = re.compile(r"\byoast\b|frase clave|palabra clave objetivo|keyphrase|meta ?descripci[óo]n|est[áa]s cubriendo|"
                    r"\[(enlace|link|imagen|inserta|a[ñn]ade|agrega)[^\]]*\]|con esta versi[óo]n|esta versi[óo]n tiene|"
                    r"env[íi]ame|oraciones (son )?demasiado largas|sentence length", re.I)
MIN_TEXTO = 700  # caracteres de texto real de las fuentes; con menos, la IA rellenaría inventando


def redactar(candidata):
    """Devuelve (nota, imagen_url, modelo|error)."""
    mat, imagen, total, oficiales, videos = material(candidata)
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
        resto = RESTOS.search(re.sub(r"<[^>]+>", " ", j["cuerpo_html"] + " " + j["extracto"]))
        if resto:
            return (f"el texto trae una nota para el editor («{resto.group(0)}»): escribe solo la noticia, "
                    "sin comentarios sobre Yoast, frases clave, versiones ni enlaces por colocar")
        palabras = len(re.sub(r"<[^>]+>", " ", j["cuerpo_html"]).split())
        if palabras < 300:
            return f"cuerpo corto ({palabras} palabras)"
        # Ningún número que no esté en las fuentes (años y cifras inventadas = noticia falsa).
        enl = revisar_enlaces(j["cuerpo_html"], oficiales, internas)
        if enl:
            return "; ".join(enl)
        largo_ig = len(re.sub(r"#\w+", "", j["caption"]).strip())
        if largo_ig < 500:
            return (f"el caption tiene {largo_ig} caracteres: cuenta más (600 a 1100), con gancho, qué pasó, "
                    "contexto, un detalle más, pregunta y el aviso de la nota completa")
        medios_ig = sorted(set(MEDIOS.findall(j["caption"])))
        if medios_ig:
            return f"el caption no nombra medios, solo fuentes oficiales: quita {medios_ig[:4]}"
        c = copia(j["cuerpo_html"], mat)
        if c > 0.05:
            return (f"el {c:.0%} del texto repite frases de las fuentes: reescribe con tus palabras, "
                    "con otro orden y tu propio ángulo")
        inventados = [n for n in _numeros(re.sub(r"<[^>]+>|https?://\S+", " ", j["cuerpo_html"] + " " + j["titulo"]))
                      if n not in permitidos and len(n) > 1]
        if inventados:
            return f"cifras que no están en las fuentes: {inventados[:5]}"
        return None

    lista_of = "\n".join(f"- {o['fuente']} — {o['link']}" for o in oficiales) or "(ninguna: no pongas enlaces externos)"
    mensaje = (f"TEMA: {candidata['titular']}\n\nFUENTES (material):\n{mat}\n\nFUENTES OFICIALES (las únicas que se citan "
               f"y enlazan):\n{lista_of}\n\nNOTAS DE NPC LATINO (para enlaces internos):\n{lista_int}")
    nota, modelo = ia.chat_json(SISTEMA, mensaje, validar)
    if nota:
        nota["nombres_sin_fuente"] = nombres_sin_fuente(nota["titulo"] + ". " + nota["cuerpo_html"], mat + " " + candidata["titular"])
        nota["dudas"] = verificar(nota, mat)
        nota = corregir_dudas(nota, mat)  # lo que el chequeo marca se corrige antes de crear el borrador
        con_seo, avisos = pase_seo(nota, oficiales, internas, mat)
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
        nota["hashtags"] = [h if h.startswith("#") else "#" + h for h in (nota.get("hashtags") or [])]
        if "#NPCLatino" not in nota["hashtags"]:
            nota["hashtags"].insert(0, "#NPCLatino")
        nota["hashtags"] = nota["hashtags"][:5]  # Instagram permite máximo 5
        nota["fuentes"] = oficiales  # lo único que se cita en la web
        nota["fuentes_material"] = [{"fuente": f["fuente"], "link": f["link"]} for f in candidata["fuentes"][:8]]
        nota["videos"] = videos
    return nota, imagen, modelo


# ---------------- Modo «ficha» (prueba desde el 8 dic 2026) ----------------
# Para que la IA no invente: 1) saca una ficha de hechos y cada hecho trae la frase exacta de la fuente;
# 2) el código comprueba que esa frase está de verdad en la fuente (lo que no está, se borra);
# 3) la nota se escribe SOLO con la ficha, y cada cifra y nombre propio tiene que estar en ella.
FICHA = """Eres documentalista de NPC Latino. Lees el TEXTO DE LA FUENTE de una noticia de videojuegos y sacas sus hechos.
Reglas:
- Solo hechos que el texto dice de forma explícita. Nada de memoria, nada deducido.
- Cada hecho trae "cita": un fragmento COPIADO LETRA POR LETRA del texto (de 4 a 30 palabras, en su idioma original)
  donde se dice ese hecho. Si no puedes copiar la frase exacta, no pongas el hecho.
- Prioriza lo útil para el jugador: qué es, fecha y hora, plataformas, precio, qué cambia, cómo se consigue o se juega,
  quién lo anunció, y el contexto que la propia fuente da (antecedentes, versiones anteriores, cifras).
- "rapida": datos para la ficha rápida que va arriba de la nota (solo los que estén en el texto): juego, fecha,
  plataformas, precio, desarrolladora. Cada uno con su cita exacta.
Responde SOLO JSON:
{"tema": "de qué trata en una línea",
 "hechos": [{"dato": "el hecho en español, en tus palabras", "cita": "fragmento exacto del texto"}],
 "rapida": [{"etiqueta": "Juego|Fecha|Plataformas|Precio|Desarrolladora", "valor": "en español", "cita": "fragmento exacto"}]}"""

SISTEMA_FICHA = SISTEMA.replace(
    "- Das contexto: qué pasó, por qué importa, antecedentes y qué viene después.",
    "- Das contexto SOLO con los hechos de la FICHA: qué pasó, por qué importa, antecedentes que la ficha traiga y qué viene después.") + """

MODO FICHA (manda sobre todo lo anterior):
- Escribes SOLO con la FICHA DE HECHOS. No tienes otra información. Cada nombre propio, fecha, cifra, plataforma
  o precio de tu nota tiene que estar en la ficha. Nada de memoria: ni antecedentes, ni otros juegos, ni fechas de
  lanzamiento, ni personajes que no estén en la ficha. Si un dato útil falta, no lo pongas.
- Lo propio es la redacción, el orden, el ángulo para el jugador latino y la «Lectura de NPC» (opinión marcada).
- Entre 300 y 500 palabras. No pongas la ficha rápida en el cuerpo: el sistema la agrega solo.
- PROHIBIDO el relleno que afirma algo sin estar en la ficha (el editor descarta la nota): «hito histórico», «cifra
  histórica», «récord», «sin precedentes», «cita obligatoria», «de los más esperados», «muy popular», «todo un éxito»,
  «cambiar las reglas del juego», «para alegría de la comunidad», «los fans están ansiosos/emocionados», «la comunidad
  respondió», «cientos de horas», «excelente opción», «experiencia envolvente», «base sólida». Si la ficha no lo dice,
  no lo digas. La opinión va SOLO en la «Lectura de NPC» y marcada como opinión, sin datos nuevos.
- Siempre incluye "claves" (exactamente 3 frases cortas con hechos de la ficha) y "pregunta" (una pregunta a la comunidad).
- "fecha_evento" solo si esa fecha exacta está en la ficha; si no, cadena vacía.
- SEO (Yoast) en la misma respuesta, agrega al JSON: "frase_clave" (2 a 4 palabras que un latino buscaría en Google),
  "titulo_seo" (máx. 60 caracteres, EMPIEZA con la frase clave) y "meta_descripcion" (120 a 155 caracteres, con la
  frase clave). La frase clave va en el primer párrafo, en al menos un <h2> y de 3 a 6 veces en el cuerpo."""


def _cita_en(cita, texto_plano):
    c = _plano(cita).strip()
    return len(c.split()) >= 3 and c in texto_plano


def ficha_de_hechos(texto):
    """Devuelve (ficha, modelo|error). Solo quedan los hechos cuya cita está de verdad en el texto."""
    plano = re.sub(r"\s+", " ", _plano(texto))

    def ok(j):
        if not isinstance(j, dict) or not isinstance(j.get("hechos"), list):
            return "falta la lista hechos"
        buenos = [h for h in j["hechos"] if isinstance(h, dict) and _cita_en(str(h.get("cita", "")), plano)]
        if len(buenos) < 4:
            return (f"solo {len(buenos)} hechos tienen una cita copiada letra por letra del texto; "
                    "copia los fragmentos exactos (mismas palabras, mismo idioma)")
        return None
    j, modelo = ia.chat_json(FICHA, "TEXTO DE LA FUENTE:\n" + texto[:16000], ok, max_tokens=3000, temperatura=0.1)
    if not j:
        return None, modelo
    j["hechos"] = [h for h in j["hechos"] if _cita_en(str(h.get("cita", "")), plano)]
    j["rapida"] = [r for r in j.get("rapida") or [] if isinstance(r, dict) and r.get("valor")
                   and _cita_en(str(r.get("cita", "")), plano)]
    return j, modelo


def _fuente_principal(candidata):
    """Una sola noticia: la fuente oficial si la hay; si no, la primera que traiga texto suficiente."""
    fuentes = candidata["fuentes"][:6]
    orden = sorted(fuentes, key=lambda f: 0 if captar.nombre_oficial(captar.enlace_real(f["link"]), f.get("fuente", "")) else 1)
    for f in orden:
        link = captar.enlace_real(f["link"])
        a = captar.analizar_articulo(link, maximo=12000)
        if len(a["texto"]) >= MIN_TEXTO:
            return f, link, a
    return None, None, None


# 19 dic 2026: de 10 notas del motor descartadas por el editor, 8 fueron por relleno que afirma sin fuente.
RELLENO = re.compile(r"hito hist[óo]ric|cifra hist[óo]ric|\br[ée]cords?\b|sin precedentes|cita obligatoria|"
                     r"(de )?los m[áa]s esperad|muy popular|todo un [ée]xito|[ée]xito rotundo|reglas del juego|"
                     r"para alegr[íi]a de|ansios[oa]s|emocionad[oa]s|la comunidad (respondi[óo]|celebr|recibi[óo]|espera)|"
                     r"cientos de horas|excelente opci[óo]n|envolvente|base s[óo]lida|imperdible|un antes y un despu[ée]s|"
                     r"pulir cada detalle|narrativa rica|paso importante|m[áa]s llamativ", re.I)


def relleno_sin_fuente(texto, base):
    """Frases de relleno que no están respaldadas por la ficha (si la fuente dice «récord», sí vale)."""
    base_p = _plano(base)
    return sorted({m.group(0).lower() for m in RELLENO.finditer(texto) if _plano(m.group(0)) not in base_p})


def redactar_con_ficha(candidata):
    """Igual que redactar(), pero escribe desde la ficha de hechos verificada. Devuelve (nota, imagen, modelo|error)."""
    if ia.gemini_agotado():  # los modelos de respaldo escriben corto o sin JSON: mejor esperar a que vuelva la cuota
        return None, None, "cuota de Gemini agotada: se reintenta sola cuando se reinicie (4:00 a. m.)"
    f, link, a = _fuente_principal(candidata)
    if not f:
        return None, None, "ninguna fuente trae texto suficiente para escribir sin inventar"
    oficiales = []
    nombre_of = captar.nombre_oficial(link, f.get("fuente", ""))
    if nombre_of:
        oficiales.append({"fuente": nombre_of, "link": link})
    for o in a["oficiales"]:
        if o["link"] not in {x["link"] for x in oficiales}:
            oficiales.append(o)
    oficiales = oficiales[:5]
    imagen = a["og"] if captar.imagen_valida(a["og"]) else next(
        (x.get("imagen") for x in candidata["fuentes"] if captar.imagen_valida(x.get("imagen"))), None)
    ficha, modelo = ficha_de_hechos(a["texto"])
    if not ficha:
        return None, imagen, f"no se pudo armar la ficha de hechos ({modelo})"
    if len(ficha.get("hechos") or []) < 4:  # 19 dic: con 1-3 hechos la IA rellena (Pokémon Champions, Palworld)
        return None, imagen, f"la fuente trae pocos hechos ({len(ficha.get('hechos') or [])}): mejor que la escriba el editor"
    nombres_tema = [w for w in re.findall(r"\b[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ':-]{3,}", candidata["titular"])
                    if _plano(w) not in COMUNES]
    if nombres_tema and not any(_plano(w) in _plano(a["texto"]) for w in nombres_tema):
        return None, imagen, f"el texto de la fuente no habla del tema ({', '.join(nombres_tema[:3])}): otra página"
    hechos_txt = "\n".join(f"- {h['dato']}  [fuente: «{h['cita']}»]" for h in ficha["hechos"])
    base = hechos_txt + "\n" + candidata["titular"] + "\n" + " ".join(r["valor"] for r in ficha["rapida"])
    permitidos = _numeros(base) | {str(datetime.now().year), str(datetime.now().year + 1)}
    internas = wordpress.relacionadas(candidata["titular"] + " " + f["titulo"])
    lista_int = "\n".join(f"- {x['titulo']} — {x['link']}" for x in internas) or "(ninguna)"

    def validar(j):
        for k in ("titulo", "cuerpo_html", "titular_naranja", "titular_blanco", "caption", "extracto"):
            if not isinstance(j.get(k), str) or not j[k].strip():
                return f"falta {k}"
        cuerpo = re.sub(r"<[^>]+>|https?://\S+", " ", j["cuerpo_html"])
        palabras = len(cuerpo.split())
        if palabras < 250:
            return f"cuerpo corto ({palabras} palabras): desarrolla más los hechos de la ficha, sin agregar datos"
        enl = revisar_enlaces(j["cuerpo_html"], oficiales, internas)
        if enl:
            return "; ".join(enl)
        todo = cuerpo + " " + j["titulo"] + " " + j["caption"] + " " + j["titular_naranja"] + " " + j["titular_blanco"]
        inventados = [n for n in _numeros(todo) if n not in permitidos and len(n) > 1]
        if inventados:
            return f"cifras que no están en la ficha: {inventados[:5]}; quítalas"
        sueltos = [w for w in nombres_sin_fuente(j["titulo"] + ". " + j["cuerpo_html"] + ". " + j["caption"], base)
                   if _plano(w) not in ("npc", "latino", "npclatino")]
        if sueltos:
            return f"nombres que no están en la ficha: {sueltos[:6]}; quítalos o usa solo los de la ficha"
        claves = [c for c in (j.get("claves") or []) if isinstance(c, str) and c.strip()]
        if len(claves) < 3:
            return "faltan \"claves\": exactamente 3 frases cortas con hechos de la ficha"
        if not str(j.get("pregunta") or "").strip():
            return "falta \"pregunta\": una pregunta corta a la comunidad"
        rell = relleno_sin_fuente(todo + " " + " ".join(claves), base)
        if rell:
            return f"quita el relleno que afirma sin fuente: {rell[:6]}"
        fe = str(j.get("fecha_evento") or "")
        if re.match(r"^\d{4}-\d{2}-\d{2}$", fe) and fe[:4] not in base:
            j["fecha_evento"] = ""  # fecha que no sale de la ficha (Witcher 4: 2028-01-01 inventada)
        c = copia(j["cuerpo_html"], a["texto"])
        if c > 0.05:
            return f"el {c:.0%} del texto repite frases de la fuente: reescribe con tus palabras"
        if MEDIOS.search(j["caption"] + " " + cuerpo):
            return "no nombres otros medios"
        largo_ig = len(re.sub(r"#\w+", "", j["caption"]).strip())
        if largo_ig < 500:
            return f"el caption tiene {largo_ig} caracteres: cuenta más (600 a 1100) solo con hechos de la ficha"
        return None

    lista_of = "\n".join(f"- {o['fuente']} — {o['link']}" for o in oficiales) or "(ninguna: no pongas enlaces externos)"
    mensaje = (f"TEMA: {candidata['titular']}\n\nFICHA DE HECHOS (lo único que sabes):\n{hechos_txt}\n\nFUENTES OFICIALES "
               f"(las únicas que se citan y enlazan):\n{lista_of}\n\nNOTAS DE NPC LATINO (enlaces internos):\n{lista_int}")
    nota, modelo = ia.chat_json(SISTEMA_FICHA, mensaje, validar)
    if not nota:
        return None, imagen, modelo
    # Ahorro de cuota: la verificación la hacen el código (cifras y nombres contra la ficha) y Claude; el pase de
    # SEO solo corre si a la nota le falta algo de Yoast.
    nota["dudas"] = []
    if nota.get("frase_clave"):
        nota["slug"] = _slug(nota["frase_clave"])
    if revisar_yoast({**nota, "slug": nota.get("slug", "")}, solo_claves=True):
        con_seo, avisos = pase_seo(nota, oficiales, internas, a["texto"])
        if not con_seo:
            return None, imagen, f"SEO de Yoast sin cumplir: {avisos}"
        nota = con_seo
    else:
        nota["alt_imagen"] = f"{nota['frase_clave'].strip()}: {nota['titulo']}"[:120]
        avisos = revisar_yoast(nota)
    final = re.sub(r"</?(h\d|p|li|ul)[^>]*>", ". ", nota["cuerpo_html"])  # cada bloque empieza frase nueva
    final = re.sub(r"<[^>]+>|https?://\S+", " ", final + ". " + nota["titulo"] + ". " + nota.get("meta_descripcion", ""))
    extra = [n for n in _numeros(final) if n not in permitidos and len(n) > 1]
    extra_n = [w for w in nombres_sin_fuente(final, base) if _plano(w) not in ("npc", "latino", "npclatino")]
    if extra or extra_n:  # el pase de SEO no puede meter datos nuevos
        return None, imagen, f"el pase de SEO agregó datos sin ficha: {(extra + extra_n)[:6]}"
    if ficha["rapida"]:  # ficha rápida arriba de la nota (datos con cita comprobada)
        filas = "".join(f"<li><strong>{r['etiqueta']}:</strong> {r['valor']}</li>" for r in ficha["rapida"][:5])
        nota["cuerpo_html"] = f'<ul class="npc-ficha-rapida">{filas}</ul>' + nota["cuerpo_html"]
    nota["copia_pct"] = round(100 * copia(nota["cuerpo_html"], a["texto"]), 1)
    nota["avisos_yoast"] = avisos
    nota["etiqueta"] = "ESPORTS" if str(nota.get("etiqueta", "")).strip().upper() == "ESPORTS" else "NOTICIAS"
    nota["es_esports"] = nota["etiqueta"] == "ESPORTS"
    nota["cuerpo_html"] = re.sub(r"[^.!?¡>]*link en la bio[^<]*", "", nota["cuerpo_html"], flags=re.I)
    nota["extracto"] = nota.get("meta_descripcion") or nota["extracto"]
    nota["hashtags"] = [h if h.startswith("#") else "#" + h for h in (nota.get("hashtags") or [])]
    if "#NPCLatino" not in nota["hashtags"]:
        nota["hashtags"].insert(0, "#NPCLatino")
    nota["hashtags"] = nota["hashtags"][:5]
    nota["fuentes"] = oficiales
    nota["fuentes_material"] = [{"fuente": f.get("fuente", ""), "link": link}]
    nota["videos"] = a["videos"][:2]
    nota["modo"] = "ficha"
    nota["ficha"] = ficha
    nota["material_texto"] = a["texto"][:12000]
    return nota, imagen, modelo
