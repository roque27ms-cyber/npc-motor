"""Motor de noticias de NPC Latino. Corre en GitHub Actions, gratis.

1. Capta las noticias de las fuentes (fuentes.json).
2. Las agrupa por tema y les da un puntaje viral (con bono NPC para lo dominicano, latino y de pelea/esports).
3. Manda las mejores a la bandeja (hoja de Google). Tú marcas «Sí» en las que van.
4. Con las aprobadas: redacta con la voz de NPC, genera la pieza de Instagram y deja el borrador en WordPress.
Todo queda registrado en la carpeta estado/.
"""
import hashlib
import json
import os
import re
import sys
import traceback
import unicodedata
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(__file__))
import bandeja  # noqa: E402
import liquipedia  # noqa: E402
import captar  # noqa: E402
import comunidad  # noqa: E402
import ia  # noqa: E402
import imagen  # noqa: E402
import instagram  # noqa: E402
import puntaje  # noqa: E402
import redactor  # noqa: E402
import wordpress  # noqa: E402
import patria  # noqa: E402
import wec26  # noqa: E402

UTC = timezone.utc
RD = ZoneInfo("America/Santo_Domingo")
ESTADO = os.path.join(os.path.dirname(__file__), "..", "estado")
MAX_NUEVAS = int(os.environ.get("NPC_MAX_NUEVAS", "8"))     # candidatas nuevas por corrida
UMBRAL = float(os.environ.get("NPC_UMBRAL", "8"))           # puntaje mínimo para ir a la bandeja
MAX_PRODUCIR = int(os.environ.get("NPC_MAX_PRODUCIR", "6"))  # notas aprobadas que se redactan por corrida


def cargar(nombre, defecto):
    p = os.path.join(ESTADO, nombre)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else defecto


def guardar(nombre, datos):
    os.makedirs(os.path.dirname(os.path.join(ESTADO, nombre)), exist_ok=True)
    with open(os.path.join(ESTADO, nombre), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)


def _tokens(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]{4,}", t))


def _parecido(a, b):
    a, b = _tokens(a), _tokens(b)
    return len(a & b) / len(a | b) if a and b else 0


def ya_visto(c, previas, publicados):
    links = {f["link"] for f in c["fuentes"]}
    for p in previas.values():
        if links & set(p.get("links", [])) or _parecido(c["titular"], p["titular"]) >= 0.5:
            return True
    return any(_parecido(c["titular"], t) >= 0.5 for t in publicados)


# La Bandeja es solo de videojuegos y esports: fuera cine, series, anime, cómics, libros, béisbol y política
# (salvo que el tema hable de un juego: «la película de Street Fighter» sí entra).
NO_JUEGOS = re.compile(r"\b(pel[ií]cula|cines?|estreno en cines|netflix|hbo|disney\+|prime video|serie de tv|temporada \d+ de la serie|"
                       r"anime|manga|c[oó]mics?|novela|libro|literatura|b[eé]isbol|baseball|juego de estrellas|"
                       r"grandes ligas|mlb|nba|nfl|f[uú]tbol (?!americano de ea)|elecciones|gobierno|nuevo orden mundial|"
                       r"tarantino|cartoon network|pierre menard|godzilla|voltron|harry potter)\b", re.I)
SI_JUEGOS = re.compile(r"\b(videojuegos?|video ?games?|gaming|gamers?|jugadores? de|consolas?|ps5|playstation|xbox|"
                       r"nintendo|switch|steam|pc game|esports?|e-sports?|torneo de|street fighter|tekken|smash|fortnite|"
                       r"gta|pok[eé]mon|dlc|remake|remaster|game awards|evo\b|capcom|bandai|sega|ubisoft|"
                       r"rockstar|epic games|riot|valorant|league of legends|call of duty|minecraft|roblox)\b", re.I)


def es_de_videojuegos(c):
    """Filtro de la Bandeja: descarta lo que habla de otra cosa (cine, series, cómics, deportes, política)."""
    titular = c.get("titular", "")
    texto = titular + " " + " ".join(f.get("titulo", "") + " " + f.get("resumen", "") for f in c.get("fuentes", []))
    if NO_JUEGOS.search(titular) and not SI_JUEGOS.search(titular):
        return False
    return bool(SI_JUEGOS.search(texto)) or not NO_JUEGOS.search(texto)


FILTRO_TEMA = """Eres el editor de NPC Latino, un medio SOLO de videojuegos y esports. Te paso titulares numerados.
Marca cuáles son noticias de videojuegos o esports (juegos, consolas, estudios, torneos, jugadores profesionales,
eventos y negocios del sector, adaptaciones de juegos a cine o series). NO lo son: cine, series, anime, cómics,
libros, música, deportes tradicionales, política o economía general aunque usen palabras como «juego» o «remake».
Responde SOLO JSON: {"juegos": [números que sí son de videojuegos o esports]}."""


def filtrar_no_juegos(nuevas):
    """Segunda criba con IA: deja en la Bandeja solo temas de videojuegos o esports.
    Si la IA no responde, se queda con la criba por palabras."""
    if not nuevas:
        return nuevas
    lista = "\n".join(f"{i}. {c['titular']}" for i, c in enumerate(nuevas, 1))
    try:
        j, _ = ia.chat_json(FILTRO_TEMA, lista, lambda j: None if isinstance(j.get("juegos"), list) else "falta juegos",
                            max_tokens=800, temperatura=0.0)
    except Exception:
        j = None
    if not j:
        return nuevas
    si = {int(x) for x in j["juegos"] if str(x).isdigit()}
    fuera = [c["titular"] for i, c in enumerate(nuevas, 1) if i not in si]
    if fuera:
        print("Fuera de la Bandeja (no son de videojuegos):", fuera)
    return [c for i, c in enumerate(nuevas, 1) if i in si]


def nuevas_candidatas(ahora, salud_log):
    noticias, salud = captar.captar()
    salud_log["fuentes_ok"] = sum(1 for s in salud if s["ok"])
    salud_log["fuentes_caidas"] = [s for s in salud if not s["ok"]]
    salud_log["noticias"] = len(noticias)
    grupos = puntaje.agrupar(noticias)
    cands = sorted((puntaje.puntuar(g, ahora) for g in grupos), key=lambda c: -c["puntaje"])
    salud_log["temas"] = len(cands)
    previas = cargar("candidatas.json", {})
    publicados = wordpress.titulos_recientes()
    nuevas = []
    for c in cands:
        if len(nuevas) >= MAX_NUEVAS or c["puntaje"] < UMBRAL:
            break
        if c["solo_japon"] or ya_visto(c, previas, publicados) or not es_de_videojuegos(c):
            continue
        c["id"] = hashlib.sha1(c["fuentes"][0]["link"].encode()).hexdigest()[:10]
        c["creada"] = ahora.isoformat(timespec="minutes")
        c["links"] = [f["link"] for f in c["fuentes"]]
        nuevas.append(c)
    for c in nuevas:  # se anotan todas (también las que la criba saque), para no volver a evaluarlas
        previas[c["id"]] = c
    nuevas = filtrar_no_juegos(nuevas)
    # el top completo de esta corrida, para revisar cómo puntúa el motor
    guardar("ultimo_top.json", [{k: c[k] for k in ("puntaje", "titular", "motivo")} for c in cands[:40]])
    limite = (ahora - timedelta(days=14)).isoformat()
    previas = {k: v for k, v in previas.items() if v["creada"] >= limite}
    guardar("candidatas.json", previas)
    return nuevas, salud


def fila(c):
    foto = next((f["imagen"] for f in c["fuentes"] if captar.imagen_valida(f.get("imagen"))), "")
    return [c["id"], datetime.fromisoformat(c["creada"]).astimezone(RD).strftime("%Y-%m-%d %H:%M"),
            c["puntaje"], c["titular"], c["motivo"], len(c["fuentes"]), c["fuentes"][0]["link"],
            "", "", "", "", "", foto, "", "", "", "", "", "", ""]


# ---------------- cola de Instagram: el cupo del día crece con las noticias que encontramos ----------------
# Base: 10 al día en 3 bloques (3 mañana, 4 tarde, 3 noche). Si hay más noticias actuales de las que caben antes
# de que cumplan 2 días, se abren horarios extra (hasta MAX_IG_DIA al día) en lugar de dejarlas envejecer.
HORAS_IG = os.environ.get("NPC_HORAS_IG", "08:00,09:00,10:00,12:30,13:30,15:00,16:30,19:30,20:30,21:30").split(",")
HORAS_IG_EXTRA = os.environ.get("NPC_HORAS_IG_EXTRA", "11:00,14:15,18:00,22:30,07:30,11:45,17:30,18:45,22:00,10:30,"
                                "14:45,23:00").split(",")
MAX_IG_DIA = int(os.environ.get("NPC_MAX_IG_DIA", "20"))  # tope diario (la API de Instagram permite 50)


def _horarios(extra):
    hs = HORAS_IG + (HORAS_IG_EXTRA[:max(0, MAX_IG_DIA - len(HORAS_IG))] if extra else [])
    return sorted(set(hs), key=lambda h: tuple(map(int, h.split(":"))))


def _buscar_hora(ocupadas, desde, horas, antes_de=None):
    dia = desde.date()
    for _ in range(30):
        for h in horas:
            hh, mm = map(int, h.split(":"))
            t = datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=RD)
            if antes_de and t > antes_de:
                return None
            clave = t.strftime("%Y-%m-%d %H:%M")
            if t >= desde and clave not in ocupadas:
                return clave
        dia += timedelta(days=1)
    return None


def hora_instagram(ocupadas, desde, antes_de=None):
    """Primer horario libre a partir de `desde` (hora RD). ocupadas: set de 'AAAA-MM-DD HH:MM'.
    Con `antes_de` (cuando la noticia deja de ser actual): si el plan base ya no tiene hueco a tiempo, abre un
    horario extra; si ni así cabe, devuelve None (la noticia se queda solo en la web)."""
    if not antes_de:
        return _buscar_hora(ocupadas, desde, _horarios(False))
    return (_buscar_hora(ocupadas, desde, _horarios(False), antes_de)
            or _buscar_hora(ocupadas, desde, _horarios(True), antes_de))


GENERICAS = re.compile(r"(i\.ytimg\.com|img\.youtube\.com|/vi/[^/]+/(maxres|hq|sd|mq)default|stream|banner|keyart|key_art|"
                       r"key-visual|thumbnail|thumb_|_web_|playoffs?to|schedule|bracket|poster|header)", re.I)


def foto_generica(url):
    """True si la foto parece un banner de transmisión, una miniatura de video o arte genérico del torneo."""
    return bool(GENERICAS.search(url or ""))


REVISOR_PIEZA = """Eres el segundo revisor de NPC Latino, un medio de videojuegos y esports. Recibes la NOTA (titular,
claves y datos) y las LÁMINAS de Instagram ya armadas (la primera es la portada). Revisa con ojo de editor:
1. La foto de la portada muestra al protagonista de la noticia: si la noticia es de un equipo, el equipo completo
   o su logo; si es de un jugador, a ese jugador (sin que pueda confundirse con otra persona); si es de un juego,
   su arte. NO sirve: banner de transmisión, miniatura de video, arte genérico del torneo, una sola persona cuando
   la noticia es de un equipo, una persona que no es la de la noticia, o una foto que no dice nada del tema.
2. Encuadre: cabezas o caras cortadas por el borde o tapadas por el titular, el logo o la etiqueta; texto de la
   foto original que choca con el titular; foto pixelada, borrosa o estirada.
3. Que lo escrito en las láminas diga lo mismo que la nota (nombres, cifras, fechas) y se lea bien.
Responde SOLO JSON: {"ok": true|false, "problemas": ["problema concreto y corto", ...]}.
ok=true solo si no hay ningún problema. No inventes problemas para parecer riguroso."""


def revisar_pieza(nota, laminas):
    """Segunda revisión (IA con visión) de la pieza armada. Devuelve la lista de problemas ([] = pasa).
    Si no se pudo revisar, devuelve un problema: sin revisión no sale a Instagram."""
    datos = {k: nota.get(k) for k in ("titulo", "titular_naranja", "titular_blanco", "claves", "pregunta", "etiqueta")}
    texto = "NOTA:\n" + json.dumps(datos, ensure_ascii=False) + "\n\nLÁMINAS: " + str(len(laminas))

    def ok(j):
        return None if isinstance(j, dict) and isinstance(j.get("ok"), bool) and isinstance(j.get("problemas", []), list) \
            else "falta ok/problemas"
    try:
        j, modelo = ia.ver_imagenes(REVISOR_PIEZA, texto, laminas[:3], ok)
    except Exception as e:
        j, modelo = None, str(e)[:120]
    if not j:
        return [f"no se pudo hacer la revisión automática ({modelo[:80]})"]
    if j["ok"]:
        return []
    return [str(p)[:160] for p in j.get("problemas", []) if p][:4] or ["el revisor la rechazó sin decir por qué"]


def portada_aprobada_por_editor(f):
    """El editor puede dar por buena una portada que el revisor automático rechazó: «portada OK» en la columna Editor."""
    return "portada ok" in (f.get("editor") or "").lower()


def armar_pieza(f, nota=None):
    """Arma las láminas (sin subirlas). Devuelve (laminas, plantilla, error)."""
    nota = nota or cargar(f"notas/{f['id']}.json", {})
    propia = f.get("foto", "") if "npclatino.com/wp-content/uploads/" in f.get("foto", "") else ""
    foto = propia or nota.get("foto") or f.get("foto")
    if not nota or not foto:
        return None, None, "Sin foto para la pieza de Instagram"
    if not propia and foto_generica(foto) and not es_serie(f):  # las series usan cuadros de nuestro propio video
        return None, None, "Foto por revisar: parece banner o miniatura; pon en «Foto» al protagonista (equipo, jugador o logo)"
    turno = cargar("plantilla_turno.json", {"i": 0})
    plantilla = nota.get("plantilla") if nota.get("plantilla") in imagen.PLANTILLAS else \
        imagen.ROTACION[turno["i"] % len(imagen.ROTACION)]
    if es_serie(f):
        plantilla = "impacto"
    try:
        foto_img = imagen.bajar_foto(foto)
        if (plantilla == "impacto" or plantilla in imagen.NUEVAS) and len([c for c in nota.get("claves", []) if c.strip()]) >= 3:
            return imagen.carrusel(foto_img, nota, plantilla), "carrusel", None
        return [imagen.pieza_con(plantilla, foto_img, nota)], plantilla, None
    except Exception as e:
        return None, None, f"Sin pieza de Instagram ({e.__class__.__name__})"


def vista_previa(f):
    """Al crear el borrador: arma la pieza (sin subirla), la deja en estado/piezas para que el editor la vea en la Mesa
    junto al artículo y le pasa la revisión automática. Devuelve el texto para la columna Imagen."""
    if sin_instagram(f):
        return "No va a Instagram"
    laminas, _, error = armar_pieza(f)
    if error:
        return error
    os.makedirs(os.path.join(ESTADO, "piezas"), exist_ok=True)
    for k, lam in enumerate(laminas, 1):
        open(os.path.join(ESTADO, "piezas", f"{f['id']}{'' if k == 1 else f'-{k}'}.png"), "wb").write(lam)
    problemas = revisar_pieza(cargar(f"notas/{f['id']}.json", {}), laminas)
    return "Se hace al aprobar (portada revisada)" if not problemas else "Portada por revisar: " + "; ".join(problemas)


def pieza_instagram(f):
    """Arma la pieza de Instagram (plantilla 1080×1350) de una nota aprobada. Devuelve su URL o un error."""
    nota = cargar(f"notas/{f['id']}.json", {})
    # Doble revisión: la pieza armada pasa por el revisor automático (portada y láminas) antes de subirse.
    laminas, _, error = armar_pieza(f, nota)
    if error:
        return None, error
    problemas = [] if portada_aprobada_por_editor(f) else revisar_pieza(nota, laminas)
    if problemas:
        os.makedirs(os.path.join(ESTADO, "piezas"), exist_ok=True)
        for k, lam in enumerate(laminas, 1):
            open(os.path.join(ESTADO, "piezas", f"{f['id']}{'' if k == 1 else f'-{k}'}.png"), "wb").write(lam)
        return None, "Portada por revisar: " + "; ".join(problemas)
    if not nota.get("plantilla"):  # las plantillas se turnan (clásica → impacto → post)
        turno = cargar("plantilla_turno.json", {"i": 0})
        guardar("plantilla_turno.json", {"i": turno["i"] + 1})
    png = laminas[0]
    laminas = laminas if len(laminas) > 1 else []
    print(f"{f['id']}: pieza de Instagram revisada ({'carrusel' if laminas else 'una lámina'})")
    if laminas:  # el carrusel se sube ya en JPEG para que Instagram lo pueda descargar al publicar
        import io
        from PIL import Image
        urls = []
        for k, lam in enumerate(laminas, 1):
            os.makedirs(os.path.join(ESTADO, "piezas"), exist_ok=True)
            open(os.path.join(ESTADO, "piezas", f"{f['id']}{'' if k == 1 else f'-{k}'}.png"), "wb").write(lam)
            buf = io.BytesIO()
            Image.open(io.BytesIO(lam)).convert("RGB").save(buf, "JPEG", quality=92)
            try:
                _, src = wordpress.subir_imagen(buf.getvalue(), f"{f['id']}-ig-{k}.jpg", nota.get("titulo", ""), tipo="image/jpeg")
            except Exception as e:
                return None, f"No pude subir el carrusel ({e.__class__.__name__})"
            urls.append(src)
        guardar(f"carruseles/{f['id']}.json", {"urls": urls})
        revisadas = cargar("piezas_revisadas.json", {})
        revisadas[f["id"]] = "|".join(urls)
        guardar("piezas_revisadas.json", revisadas)
        return urls[0], None
    os.makedirs(os.path.join(ESTADO, "piezas"), exist_ok=True)
    open(os.path.join(ESTADO, "piezas", f"{f['id']}.png"), "wb").write(png)
    try:
        _, src = wordpress.subir_imagen(png, f"{f['id']}-instagram.png", nota.get("alt_imagen") or nota.get("titulo", ""))
        if src:
            viejo = os.path.join(ESTADO, "carruseles", f"{f['id']}.json")
            if os.path.exists(viejo):  # un carrusel anterior no debe salir en lugar de esta pieza
                os.remove(viejo)
            revisadas = cargar("piezas_revisadas.json", {})
            revisadas[f["id"]] = src
            guardar("piezas_revisadas.json", revisadas)
            return src, None
    except Exception:
        pass
    repo = os.environ.get("GITHUB_REPOSITORY", "roque27ms-cyber/npc-motor")
    return f"https://github.com/{repo}/blob/main/estado/piezas/{f['id']}.png", None


def es_serie(f):
    """Entrevistas del canal (documental, De Tú a Tú): en Instagram van intercaladas, máximo una al día."""
    return str(f.get("id", "")).startswith(("docsmash", "dtat")) or "entrevista del canal" in str(f.get("motivo", "")).lower()


def hora_instagram_serie(ocupadas, dias_serie, desde):
    """Primer horario libre en un día que todavía no tenga pieza de la serie (no la deja corrida)."""
    d = desde
    for _ in range(60):
        h = hora_instagram(ocupadas, d)
        if not h:
            return None
        if h[:10] not in dias_serie:
            return h
        dia = datetime.strptime(h[:10], "%Y-%m-%d") + timedelta(days=1)
        d = datetime(dia.year, dia.month, dia.day, 0, 0, tzinfo=RD)
    return None


def sin_instagram(f):
    """True si la nota se queda solo en la web: lo pide su JSON ("instagram": false) o la noticia ya tiene
    más de 2 días (en Instagram solo va lo actual; las series del canal son atemporales y siempre van)."""
    return cargar(f"notas/{f['id']}.json", {}).get("instagram") is False or noticia_vieja(f)


def vence(f, dias=2):
    """Momento en que la noticia deja de ser actual para Instagram (None: series del canal o sin fecha)."""
    if es_serie(f):
        return None
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{1,2}):(\d{2})", str(f.get("fecha", "")))
    if not m:
        return None
    entro = datetime.strptime(f"{m.group(1)} {int(m.group(2)):02d}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=RD)
    return entro + timedelta(days=dias)


def noticia_vieja(f, dias=2):
    """Más de `dias` días desde que entró la noticia (columna Fecha). Las series del canal no envejecen."""
    if es_serie(f):
        return False
    m = re.match(r"(\d{4}-\d{2}-\d{2}) (\d{1,2}):(\d{2})", str(f.get("fecha", "")))
    if not m:
        return False
    entro = datetime.strptime(f"{m.group(1)} {int(m.group(2)):02d}:{m.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=RD)
    return datetime.now(RD) - entro > timedelta(days=dias)


ESPERA_APROBACION = timedelta(hours=float(os.environ.get("NPC_ESPERA_APROBACION_H", "2")))


def publicar_directo(ahora):
    """Encargos directos de Roque para Instagram (historias y posts del feed fuera de la Bandeja), en
    estado/ig_directo/<id>.json: {"tipo": "historia"|"feed"|"reel", "imagen": url (o "video" para reel), "caption": "...", "colaboradores": [],
    "hora": "AAAA-MM-DD HH:MM"}. Al publicarse se guarda "publicado"."""
    carpeta = os.path.join(ESTADO, "ig_directo")
    if not os.path.isdir(carpeta) or not instagram.disponible():
        return 0
    ya = ahora.astimezone(RD).strftime("%Y-%m-%d %H:%M")
    n = 0
    for nombre in sorted(os.listdir(carpeta)):
        if not nombre.endswith(".json"):
            continue
        ruta = f"ig_directo/{nombre}"
        e = cargar(ruta, {})
        if e.get("publicado") or e.get("error") or e.get("hora", "") > ya:
            continue
        # Candado anti-duplicados (20 dic 2026: un reel salió dos veces): si ya hay en IG un post con el mismo caption, no se repite.
        if e.get("caption") and e.get("tipo") != "historia":
            try:
                rec = instagram._req("get", f"{instagram.IG_ID}/media", fields="caption,permalink", limit=15).get("data", [])
                igual = next((m for m in rec if (m.get("caption") or "").strip()[:200] == e["caption"].strip()[:200]), None)
            except Exception:
                igual = None
            if igual:
                e["publicado"] = igual.get("permalink") or igual.get("id")
                print(f"{nombre}: ya estaba en Instagram, no se repite ({e['publicado']})")
                guardar(ruta, e)
                continue
        try:
            if e.get("tipo") == "historia":
                e["publicado"] = instagram.publicar_historia(e["imagen"])
            elif e.get("tipo") == "carrusel":
                e["publicado"] = instagram.publicar_carrusel(e["imagenes"], e.get("caption", ""), e.get("colaboradores"))
            elif e.get("tipo") == "reel":
                e["publicado"] = instagram.publicar_reel(e["video"], e.get("caption", ""), e.get("colaboradores"),
                                                         e.get("portada_ms"), e.get("portada"))
            else:
                e["publicado"] = instagram.publicar(e["imagen"], e.get("caption", ""), e.get("colaboradores"))
            print(f"{nombre}: Instagram directo ({e.get('tipo')}) {e['publicado']}")
            n += 1
        except Exception as ex:
            e["error"] = str(ex)[:300]
            print(f"{nombre}: Instagram directo falló: {ex}")
        guardar(ruta, e)
    return n


def aprobar_solas(filas, ahora):
    """Pedido de Roque (10 dic 2026): lo que Claude verificó (OK) y él no rechazó en 2 horas se aprueba solo.
    Si lo descarta o lo cambia en la Mesa, deja de cumplir las condiciones y no sale."""
    vistos = cargar("ok_vistos.json", {})
    n = 0
    for f in filas:
        listo = (f["verificacion"].startswith("OK") and f["estado"].startswith("Borrador")
                 and f["producir"].lower().startswith("s") and not f["aprobada"].strip())
        if not listo:
            vistos.pop(f["id"], None)
            continue
        if f["id"] not in vistos:
            vistos[f["id"]] = ahora.isoformat()
            continue
        if ahora - datetime.fromisoformat(vistos[f["id"]]) >= ESPERA_APROBACION:
            bandeja.actualizar(f["id"], {"¿Publicar?": "Sí"})
            f["aprobada"] = "Sí"
            vistos.pop(f["id"], None)
            print(f"{f['id']}: aprobada sola (verificada y sin rechazo en {ESPERA_APROBACION})")
            n += 1
    guardar("ok_vistos.json", vistos)
    return n


def publicar_aprobadas(filas, ahora):
    """Publica en la web lo que se aprobó en la Mesa y le asigna su hora de Instagram (más importante primero)."""
    ocupadas = {f["ig_hora"] for f in filas if f.get("ig_hora")}
    pendientes = [f for f in filas if f.get("aprobada", "").lower().startswith("s") and not f.get("web", "").startswith("http")]
    pendientes.sort(key=lambda f: -float(f.get("puntaje") or 0))
    hechas = 0
    for f in pendientes:
        m = re.search(r"post=(\d+)", f.get("articulo", ""))
        if not m:
            bandeja.actualizar(f["id"], {"Estado": "Aprobada, pero no encuentro el borrador en WordPress"})
            continue
        try:
            link = wordpress.publicar(int(m.group(1)))
        except Exception as e:
            bandeja.actualizar(f["id"], {"Estado": f"Error al publicar en la web: {str(e)[:150]}"})
            continue
        # Una nota con "instagram": false (p. ej. las páginas pilar) se queda solo en la web.
        if sin_instagram(f):
            bandeja.actualizar(f["id"], {"Web": link, "Imagen": "No va a Instagram",
                                         "Instagram (estado)": "No va", "Estado": "Publicada en la web"})
            print(f"{f['id']}: publicada {link} · sin Instagram")
            hechas += 1
            continue
        # Solo lo aprobado para la web tiene versión de Instagram: la pieza se arma ahora.
        img, error = (f["imagen"], None) if f.get("imagen", "").startswith("http") else pieza_instagram(f)
        if not img:
            bandeja.actualizar(f["id"], {"Web": link, "Imagen": error, "Instagram (estado)": "Por revisar",
                                         "Estado": "Publicada en la web"})
            print(f"{f['id']}: publicada {link} · {error}")
            hechas += 1
            continue
        f["imagen"] = img
        desde = (ahora + timedelta(minutes=20)).astimezone(RD)
        if es_serie(f):
            dias_serie = {x["ig_hora"][:10] for x in filas if x.get("ig_hora") and es_serie(x)}
            hora = hora_instagram_serie(ocupadas, dias_serie, desde)
            f["ig_hora"] = hora or ""
        else:
            hora = hora_instagram(ocupadas, desde, vence(f))
            if not hora:  # ni con horarios extra llega a tiempo: se queda solo en la web
                bandeja.actualizar(f["id"], {"Web": link, "Imagen": img, "Instagram (hora)": "",
                                             "Instagram (estado)": "No va (más de 2 días)", "Estado": "Publicada en la web"})
                print(f"{f['id']}: publicada {link} · sin hueco en Instagram antes de 2 días")
                hechas += 1
                continue
        ocupadas.add(hora)
        bandeja.actualizar(f["id"], {"Web": link, "Imagen": img, "Instagram (hora)": hora,
                                     "Instagram (estado)": "Programada", "Estado": "Publicada en la web"})
        print(f"{f['id']}: publicada {link} · Instagram {hora}")
        hechas += 1
    return hechas


def _url_publica(img):
    """La pieza en una URL que Instagram pueda descargar (WordPress o el repo en crudo)."""
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/blob/(.+)", img or "")
    return f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}" if m else (img or "")


def _jpg_publico(f):
    """Instagram solo acepta JPEG: convierte la pieza y la sube a la biblioteca de WordPress."""
    import io
    from PIL import Image
    url = _url_publica(f.get("imagen"))
    local = os.path.join(ESTADO, "piezas", f"{f['id']}.png")
    if url.lower().endswith((".jpg", ".jpeg")):
        return url
    if url.startswith("http"):  # con cabecera de navegador: el hosting rechaza (406) las descargas automáticas
        foto = imagen.bajar_foto(url)
    elif os.path.exists(local):  # la pieza recién hecha en esta corrida todavía no está subida al repo
        foto = Image.open(local)
    else:
        raise RuntimeError("la nota no tiene pieza de Instagram")
    buf = io.BytesIO()
    foto.convert("RGB").save(buf, "JPEG", quality=92)
    _, src = wordpress.subir_imagen(buf.getvalue(), f"{f['id']}-instagram.jpg", f.get("tema", "NPC Latino"),
                                    tipo="image/jpeg")
    return src


def _max_hashtags(texto, maximo=5):
    """Instagram permite máximo 5 hashtags: se quedan los primeros 5."""
    vistos = 0

    def corta(m):
        nonlocal vistos
        vistos += 1
        return m.group(0) if vistos <= maximo else ""
    texto = re.sub(r"(?<!\w)#\w+", corta, texto)
    return re.sub(r"[ \t]{2,}", " ", texto).strip()


COLAB_FIJOS = {"docsmash": ["efight.clubrd"], "dtat": ["chuchoman21", "mccrooss"]}


def colaboradores(id_, nota):
    """Colaboradores de Instagram: los fijos de la serie + los que traiga la nota (invitados). Máx. 3."""
    fijos = next((v for k, v in COLAB_FIJOS.items() if id_.startswith(k)), [])
    todos = []
    for u in fijos + list(nota.get("colaboradores", [])):
        u = u.strip().lstrip("@").lower()
        if u and u not in todos:
            todos.append(u)
    return todos[:3], fijos


VERSION_VISTAS = 3  # sube este número para rehacer las vistas previas pendientes (cambio de plantilla)


def refrescar_vistas(filas, tope=6):
    """Rehace la vista previa (y su revisión) de las notas que esperan en la Mesa cuando se cambió la plantilla
    o cuando el revisor no pudo revisarlas (cuota de la IA). Pocas por corrida para no gastar la cuota."""
    hechas = cargar("vistas_version.json", {})
    n = 0
    for f in filas:
        if n >= tope:
            break
        img = f.get("imagen") or ""
        if img.startswith("http") or (f.get("ig_estado") or "").strip():  # lo programado lo rehace rehacer_piezas
            continue
        if not (f.get("articulo") or "").startswith("http") or not f["estado"].startswith(("Borrador", "Publicada")):
            continue
        vieja = hechas.get(f["id"], 0) < VERSION_VISTAS and img.startswith(("Se hace al aprobar", "Portada por revisar"))
        sin_revision = "no se pudo hacer la revisión" in img
        if not (vieja or sin_revision):
            continue
        texto = vista_previa(f)
        hechas[f["id"]] = VERSION_VISTAS
        bandeja.actualizar(f["id"], {"Imagen": texto})
        print(f"{f['id']}: vista previa rehecha ({texto[:60]})")
        n += 1
    guardar("vistas_version.json", hechas)
    return n


def rehacer_piezas(filas):
    """Si el editor borra la Imagen de una fila ya programada, la pieza se vuelve a armar (p. ej. tras corregir el foco)."""
    n = 0
    for f in filas:
        # La API de la Bandeja solo trae «imagen» si el Apps Script la expone; sin ese dato no se rehace nada
        # (antes se rehacían todas las piezas en cada corrida y se llenaba la biblioteca de medios).
        if not f.get("_trae_imagen"):
            continue
        if f.get("ig_estado") == "Programada" and not f.get("imagen", "").strip() and f.get("web", "").startswith("http") \
                and not sin_instagram(f):
            img, error = pieza_instagram(f)
            cambios = {"Imagen": img or error}
            if not img:  # no pasó la doble revisión (o no se pudo armar): no sale hasta que se corrija
                cambios["Instagram (estado)"] = "Por revisar"
            bandeja.actualizar(f["id"], cambios)
            print(f"{f['id']}: pieza de Instagram rehecha · {img or error}")
            n += 1
    return n


def publicar_instagram(filas, ahora):
    """Sale a Instagram lo que tiene su hora cumplida. Una por corrida, para no publicar seguidas."""
    if not instagram.disponible():
        return 0
    ya = ahora.astimezone(RD).strftime("%Y-%m-%d %H:%M")
    # Lo que se quedó viejo en la cola (más de 2 días, salvo las series) ya no sale: queda solo en la web.
    for f in filas:
        if f.get("ig_estado") == "Programada" and noticia_vieja(f):
            bandeja.actualizar(f["id"], {"Instagram (estado)": "No va (más de 2 días)", "Instagram (hora)": ""})
            f["ig_estado"] = "No va (más de 2 días)"
    listas = [f for f in filas if f.get("ig_estado") == "Programada" and f.get("ig_hora")
              and f["ig_hora"] <= ya and f.get("web", "").startswith("http") and not sin_instagram(f)
              and f.get("imagen", "").startswith("http")]
    listas.sort(key=lambda f: f["ig_hora"])
    # Colchón: Instagram nunca se queda parado. Si no hay noticias listas y lleva más de 3 horas sin publicar
    # (de 9:00 a. m. a 9:30 p. m.), se adelanta el siguiente carrusel de las series (contenido propio atemporal).
    if not listas and "09:00" <= ya[11:] <= "21:30":
        ultima = max((f.get("ig_hora") or "" for f in filas if f.get("ig_estado") == "Publicada"), default="")
        hace = (ahora.astimezone(RD) - datetime.strptime(ultima, "%Y-%m-%d %H:%M").replace(tzinfo=RD)) if ultima else None
        if hace is None or hace > timedelta(hours=3):
            serie = sorted([f for f in filas if f.get("ig_estado") == "Programada" and es_serie(f)
                            and f.get("imagen", "").startswith("http") and f.get("web", "").startswith("http")],
                           key=lambda f: f.get("ig_hora") or "")
            if serie:
                f = serie[0]
                print(f"{f['id']}: colchón de Instagram, se adelanta (estaba para {f.get('ig_hora')})")
                bandeja.actualizar(f["id"], {"Instagram (hora)": ya})
                f["ig_hora"] = ya
                listas = [f]
    # Doble revisión: justo antes de salir, la pieza subida (todas sus láminas) pasa por el revisor automático.
    # Lo que no pase queda «Por revisar» y no sale; se toma la siguiente de la cola.
    revisadas = cargar("piezas_revisadas.json", {})
    elegida = None
    for f in listas[:4]:
        car = cargar(f"carruseles/{f['id']}.json", {})
        urls = car.get("urls") or [f["imagen"]]
        clave = "|".join(urls)
        if revisadas.get(f["id"]) == clave or portada_aprobada_por_editor(f):
            elegida = f
            break
        try:
            import io
            laminas = []
            for u in urls[:3]:  # bajar_foto usa navegador y reintenta por images.weserv.nl si la web lo bloquea
                buf = io.BytesIO()
                imagen.bajar_foto(_url_publica(u)).convert("RGB").save(buf, "JPEG", quality=88)
                laminas.append(buf.getvalue())
            problemas = revisar_pieza(cargar(f"notas/{f['id']}.json", {}), laminas)
        except Exception as e:
            problemas = [f"no se pudo revisar la pieza ({e.__class__.__name__})"]
        if problemas:
            bandeja.actualizar(f["id"], {"Instagram (estado)": "Por revisar",
                                         "Estado": ("Publicada en la web · IG por revisar: " + "; ".join(problemas))[:300]})
            print(f"{f['id']}: no pasó la revisión de la pieza · {problemas}")
            continue
        revisadas[f["id"]] = clave
        guardar("piezas_revisadas.json", revisadas)
        elegida = f
        break
    for f in [elegida] if elegida else []:
        texto = f.get("texto_ig", "").strip()
        if not texto:
            n = cargar(f"notas/{f['id']}.json", {})
            texto = (n.get("caption", "").strip() + "\n\n" + " ".join(n.get("hashtags", []))).strip()
        texto = _max_hashtags(texto)
        try:
            car = cargar(f"carruseles/{f['id']}.json", {})
            colab, fijos = colaboradores(f["id"], cargar(f"notas/{f['id']}.json", {}))
            intentos = [colab] + ([fijos] if fijos != colab else []) + ([[]] if colab else [])
            for i, cb in enumerate(intentos):
                try:
                    if car.get("urls"):
                        link = instagram.publicar_carrusel(car["urls"], texto, cb)
                    else:
                        link = instagram.publicar(_jpg_publico(f), texto, cb)
                    break
                except Exception as e:
                    if i == len(intentos) - 1:
                        raise
                    print(f"{f['id']}: colaboradores {cb} rechazados ({str(e)[:120]}); reintento")
            bandeja.actualizar(f["id"], {"Instagram (estado)": "Publicada"})
            print(f"{f['id']}: Instagram {link}")
            return 1
        except Exception as e:
            bandeja.actualizar(f["id"], {"Instagram (estado)": f"Error: {str(e)[:180]}"})
            print(f"{f['id']}: error Instagram {e}")
    return 0


def _foto_original(url):
    """La foto de la noticia en JPEG (máx. 1600 px de ancho) para la imagen destacada de la web."""
    import io
    foto = imagen.bajar_foto(url).convert("RGB")
    if foto.width > 1600:
        foto = foto.resize((1600, round(foto.height * 1600 / foto.width)))
    buf = io.BytesIO()
    foto.save(buf, "JPEG", quality=88)
    return buf.getvalue(), "image/jpeg"


def nota_manual(c):
    """Texto escrito por el editor (Claude) en estado/manual/<id>.json. Si existe, se usa en vez de la IA.
    Devuelve (nota, foto_url, modelo) o None si no hay texto manual para esa fila."""
    n = cargar(f"manual/{c['id']}.json", None)
    if not n:
        return None
    kw = n["frase_clave"].strip()
    # En las series la frase clave se repite (p. ej. «Smash Bros RD»): la URL sale del titular para que no choque.
    n["slug"] = n.get("slug") or (redactor._slug(f"{kw} {n.get('titular_naranja', '')}") if es_serie(c) else redactor._slug(kw))
    n["alt_imagen"] = n.get("alt_imagen") or f"{kw}: {n['titulo']}"[:120]
    n["extracto"] = n.get("meta_descripcion") or n.get("extracto", "")
    n["etiqueta"] = "ESPORTS" if str(n.get("etiqueta", "")).strip().upper() == "ESPORTS" else "NOTICIAS"
    n["es_esports"] = n["etiqueta"] == "ESPORTS"
    n["hashtags"] = [h if h.startswith("#") else "#" + h for h in (n.get("hashtags") or [])]
    if "#NPCLatino" not in n["hashtags"]:
        n["hashtags"].insert(0, "#NPCLatino")
    n["hashtags"] = n["hashtags"][:5]  # Instagram permite máximo 5
    n.setdefault("fuentes", [])
    # Liquipedia: resultados, estadísticas, perfiles y eventos (se cita y enlaza como fuente de datos).
    vistos = {f.get("link") for f in n["fuentes"]}
    for f in liquipedia.fuentes_de(n):
        if f["link"] not in vistos:
            n["fuentes"].append(f)
            vistos.add(f["link"])
    n.setdefault("fuentes_material", [{"fuente": f["fuente"], "link": f["link"]} for f in c["fuentes"][:8]])
    n.setdefault("videos", [])
    n["avisos_yoast"] = redactor.revisar_yoast(n)
    foto = n.pop("foto", None) or next((f["imagen"] for f in c["fuentes"] if captar.imagen_valida(f.get("imagen"))), None)
    return n, foto, "claude (texto del editor)"


def producir(c):
    """Redacta, genera la imagen y deja el borrador. Devuelve los campos para la bandeja."""
    # Sin nota del editor (Claude), el motor escribe en modo ficha: solo hechos con cita comprobada en la fuente.
    nota, foto_url, modelo = nota_manual(c) or redactor.redactar_con_ficha(c)
    if not nota:
        return {"Estado": f"No se redactó: {modelo}"[:300]}
    guardar(f"notas/{c['id']}.json", {**nota, "modelo": modelo, "foto": foto_url})
    media_id = None
    # La pieza de Instagram NO se hace aquí: se hace solo cuando la nota se aprueba para la web (publicar_aprobadas).
    texto_ig = nota["caption"].strip() + "\n\n" + " ".join(nota["hashtags"])
    campos = {"Imagen": "Se hace al aprobar" if foto_url else "Sin foto en las fuentes",
              "Texto para Instagram": texto_ig, "Categoría": nota["etiqueta"]}
    if not wordpress.disponible():
        campos["Estado"] = "Redactada (falta clave de WordPress)"
        return campos
    try:
        foto_src = None
        # La foto original de la noticia: destacada y dentro del artículo. Si la primera no baja, se prueban
        # las de las otras fuentes, para que ningún borrador quede sin imagen.
        candidatas = [foto_url] if foto_url else []
        candidatas += [f["imagen"] for f in c.get("fuentes", []) if captar.imagen_valida(f.get("imagen"))
                       and f["imagen"] not in candidatas]
        for cand in candidatas[:4]:
            try:
                jpg, tipo = _foto_original(cand)
                media_id, foto_src = wordpress.subir_imagen(jpg, f"{nota.get('slug') or c['id']}.jpg",
                                                            nota.get("alt_imagen") or nota["titulo"], tipo=tipo)
                if cand != foto_url:  # la pieza de Instagram usará la que sí bajó
                    guardar(f"notas/{c['id']}.json", {**nota, "modelo": modelo, "foto": cand})
                    campos["Imagen"] = "Se hace al aprobar"
                break
            except Exception as e:
                print(f"{c['id']}: no pude subir la foto {cand[:80]} ({e})")
        if not media_id:
            campos["Imagen"] = "Sin foto: hay que ponerle una"
        if media_id:  # vista previa de la pieza + revisión automática de la portada (se ve en la Mesa al aprobar)
            try:
                campos["Imagen"] = vista_previa({"id": c["id"], "motivo": c.get("motivo", ""), "foto": ""})
            except Exception as e:
                campos["Imagen"] = f"Portada por revisar: no se pudo armar la vista previa ({e.__class__.__name__})"
        pid, link, editar = wordpress.crear_entrada(nota, media_id, foto_src)
        campos["Artículo (WordPress)"] = editar
        agenda = wordpress.guardar_eventos(nota, pid)
        if agenda:
            print(f"{c['id']}: agenda gamer ← {', '.join(agenda)}")
        campos["Estado"] = "Borrador listo: revisar y publicar" if wordpress.ESTADO == "draft" else "Publicada"
        if "dudas" in nota or "nombres_sin_fuente" in nota:  # notas de la IA: resultado del chequeo de hechos
            # 18 dic 2026: va en Estado, no en Verificación. El editor (Claude) solo toma las filas con Verificación
            # vacía; con este texto ahí, los borradores se quedaban parados en la Mesa (15 y 18 dic).
            campos["Estado"] += " · " + redactor.resumen_verificacion(nota)
        if nota.get("avisos_yoast"):
            campos["Estado"] += " · Yoast (legibilidad): " + "; ".join(nota["avisos_yoast"])
    except Exception as e:
        campos["Estado"] = f"Error en WordPress: {str(e)[:200]}"
    return campos


def toca_captar(ahora):
    ultima = cargar("ultima_captura.json", {}).get("t")
    if os.environ.get("NPC_FORZAR_CAPTURA") or not ultima:
        return True
    return ahora - datetime.fromisoformat(ultima) >= timedelta(minutes=50)


def producir_fila(f, previas, salud):
    c = previas.get(f["id"])
    if not c:
        bandeja.actualizar(f["id"], {"Estado": "No encuentro sus fuentes (más de 14 días)"})
        return
    viejo = re.search(r"post=(\d+)", f.get("articulo", ""))  # borrador anterior de esta fila (si se rehace)
    bandeja.actualizar(f["id"], {"Estado": "Redactando…"})
    t0 = datetime.now(UTC)
    try:
        campos = producir(c)
    except Exception as e:
        traceback.print_exc()
        campos = {"Estado": f"Error: {str(e)[:200]}"}
        salud["errores"].append(f"{f['id']}: {e}")
    print(f"{f['id']}: {campos.get('Estado')} ({(datetime.now(UTC) - t0).seconds // 60} min)")
    bandeja.actualizar(f["id"], campos)
    nuevo = re.search(r"post=(\d+)", campos.get("Artículo (WordPress)", ""))
    if viejo and nuevo and viejo.group(1) != nuevo.group(1):
        a_papelera([int(viejo.group(1))], salud)


def a_papelera(ids, salud):
    """Borradores viejos a la papelera de WordPress (solo borradores; lo publicado no se toca)."""
    for pid in ids:
        try:
            print(f"post {pid}: {'a la papelera' if wordpress.a_papelera(pid) else 'no es borrador, se deja'}")
        except Exception as e:
            salud["errores"].append(f"papelera {pid}: {e}")


def vaciar_papelera_pendiente(salud):
    """estado/papelera.json: lista de ids de borradores viejos que hay que mandar a la papelera (una sola vez)."""
    ids = cargar("papelera.json", [])
    if ids and wordpress.disponible():
        a_papelera(ids, salud)
        guardar("papelera.json", [])


def cargar_encargos(ahora, salud):
    """Temas que pide el editor (Claude) sin esperar a que el captador los encuentre:
    estado/encargos/<id>.json con {titular, motivo, fuentes:[{fuente, link, imagen?}]} y su texto en estado/manual/<id>.json.
    Entran a la Bandeja ya marcados para producir; salen como borrador y Roque decide si se publican."""
    carpeta = os.path.join(ESTADO, "encargos")
    if not os.path.isdir(carpeta):
        return
    previas = cargar("candidatas.json", {})
    nuevas = []
    for nombre in sorted(os.listdir(carpeta)):
        if not nombre.endswith(".json"):
            continue
        e = cargar(f"encargos/{nombre}", {})
        id_ = nombre[:-5]
        if e.get("en_bandeja") or id_ in previas or not e.get("fuentes"):
            continue
        c = {"id": id_, "creada": ahora.isoformat(timespec="minutes"), "puntaje": e.get("puntaje", 99),
             "titular": e["titular"], "motivo": e.get("motivo", "Encargo del editor"), "fuentes": e["fuentes"],
             "links": [f["link"] for f in e["fuentes"]], "solo_japon": False}
        previas[id_] = c
        f = fila(c)
        f[7] = "Sí"
        nuevas.append(f)
        e["en_bandeja"] = ahora.isoformat(timespec="minutes")
        guardar(f"encargos/{nombre}", e)
    if nuevas:
        bandeja.agregar(nuevas)
        guardar("candidatas.json", previas)
        salud["encargos"] = len(nuevas)


def agenda_startgg(ahora, salud):
    """Una vez al día: los torneos próximos de eFight Club RD en start.gg entran a la agenda de la web."""
    import startgg
    if not startgg.disponible() or not wordpress.disponible():
        return
    ultima = cargar("startgg.json", {}).get("t")
    if ultima and ahora - datetime.fromisoformat(ultima) < timedelta(hours=24):
        return
    try:
        evs = wordpress._web.get(f"{wordpress.SITIO}/wp-json/wp/v2/eventos", params={"per_page": 100, "status": "publish,draft",
                                 "context": "edit", "_fields": "meta"}, headers=wordpress._auth(), timeout=40).json()
        ya = [(e.get("meta") or {}).get("npc_ev_enlace", "") for e in evs]
        nuevos = startgg.sincronizar(wordpress, ya)
        if nuevos:
            print("agenda (start.gg):", ", ".join(nuevos))
        salud["startgg"] = len(nuevos)
        guardar("startgg.json", {"t": ahora.isoformat(), "nuevos": nuevos})
    except Exception as e:
        salud["errores"].append(f"start.gg: {str(e)[:150]}")


def main():
    ahora = datetime.now(UTC)
    salud = {"corrida": ahora.astimezone(RD).strftime("%Y-%m-%d %H:%M"), "errores": []}
    if not bandeja.disponible():
        print("Sin bandeja configurada")
        return
    if toca_captar(ahora):
        nuevas, salud_fuentes = nuevas_candidatas(ahora, salud)
        salud["nuevas"] = len(nuevas)
        for c in nuevas:
            print(f"{c['puntaje']:>5}  {c['titular']}  [{c['motivo']}]")
        try:
            if nuevas:
                salud["agregadas"] = bandeja.agregar([fila(c) for c in reversed(nuevas)])
            caidas = [[s["fuente"], s["tipo"], s["error"], salud["corrida"]] for s in salud_fuentes if not s["ok"]]
            bandeja.salud(caidas)
        except Exception as e:
            salud["errores"].append(f"bandeja: {e}")
        guardar("ultima_captura.json", {"t": ahora.isoformat()})
    try:
        cargar_encargos(ahora, salud)
    except Exception as e:
        salud["errores"].append(f"encargos: {e}")
    agenda_startgg(ahora, salud)
    filas = bandeja.leer()
    vaciar_papelera_pendiente(salud)
    if instagram.disponible():
        try:
            c = instagram.cuenta()
            salud["instagram"] = f"@{c.get('username')} ({c.get('media_count')} posts, {instagram.limite()}/50 hoy)"
        except Exception as e:
            salud["errores"].append(f"instagram: {e}")
    print("Instagram:", salud.get("instagram", "sin token"))
    # 1) lo aprobado en la Mesa sale a la web y entra a la cola de Instagram
    try:
        publicar_directo(ahora)
    except Exception as e:
        salud["errores"].append(f"instagram directo: {e}")
    try:  # perfiles de equipo de Patria al Mando: se rehacen solo si cambió datos/patria-al-mando.json
        hechos = patria.sincronizar(cargar, guardar, wordpress)
        if hechos:
            salud["patria"] = hechos
    except Exception as e:
        salud["errores"].append(f"patria: {e}")
    try:  # RD en el Mundial de la IESF (WEC26): artículo actualizable y perfiles; resultados de la API de IESF.GG
        hechos = wec26.sincronizar(cargar, guardar, wordpress)
        if hechos:
            salud["wec26"] = hechos
    except Exception as e:
        salud["errores"].append(f"wec26: {str(e)[:200]}")
    try:
        aprobar_solas(filas, ahora)
    except Exception as e:
        salud["errores"].append(f"aprobación automática: {e}")
    salud["publicadas_web"] = publicar_aprobadas(filas, ahora)
    # 2) lo que ya tiene su hora sale a Instagram (antes, se rehacen las piezas que el editor pidió rehacer)
    try:
        if refrescar_vistas(filas):
            filas = bandeja.leer()
    except Exception as e:
        salud["errores"].append(f"vistas: {e}")
    try:
        if rehacer_piezas(filas):
            filas = bandeja.leer()
        salud["publicadas_ig"] = publicar_instagram(bandeja.leer() if salud["publicadas_web"] else filas, ahora)
    except Exception as e:
        salud["errores"].append(f"instagram: {e}")
    # 3) lo que se mandó a producir se redacta (varias a la vez)
    previas = cargar("candidatas.json", {})
    if not ia.gemini_agotado():  # volvió la cuota: las que fallaron por ella se vuelven a intentar
        for f in filas:
            if f["producir"].lower().startswith("s") and f["estado"].startswith("No se redactó") \
                    and re.search(r"HTTP 429|cuota de Gemini", f["estado"]):
                bandeja.actualizar(f["id"], {"Estado": ""})
                f["estado"] = ""
    pedidas = [f for f in filas if f["producir"].lower().startswith("s") and not f["estado"]][:MAX_PRODUCIR]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(lambda f: producir_fila(f, previas, salud), pedidas))
    salud["producidas"] = len(pedidas)
    # 4) community manager: comentarios de Instagram (no rompe el resto si falla)
    try:
        salud["comunidad"] = comunidad.correr(ahora)
    except Exception as e:
        salud["errores"].append(f"comunidad: {e}")
    guardar("salud.json", salud)


if __name__ == "__main__":
    main()
