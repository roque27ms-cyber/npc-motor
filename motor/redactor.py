"""Redacta la noticia con la voz de NPC Latino a partir de las fuentes del tema."""
import re

import captar
import ia

SISTEMA = """Eres redactor de NPC Latino (npclatino.com), portal dominicano de noticias de videojuegos y esports.
Escribes en español latino, cercano y fan, como la casa:
- Abres con «¡Epa, familia!» y de vez en cuando usas «mi gente». Nada de groserías.
- Párrafos cortos (2 a 4 frases). Frases claras, voz activa.
- Subtítulos <h2> en forma de pregunta o de dato concreto (ayudan en Google), por ejemplo «¿Cuándo llega a Switch 2?».
- Das contexto: qué pasó, por qué importa, antecedentes y qué viene después. Si toca a la comunidad
  dominicana o latina (jugadores como MenaRD, torneos, precios, horarios), dilo y destácalo.
- Citas las fuentes con enlace dentro del texto: «según <a href="URL">Medio</a>».
- Cierras con una pregunta a la comunidad.

REGLAS DURAS:
- Usa SOLO los datos de las fuentes que se te dan. No inventes cifras, fechas, nombres ni citas.
  Si una fuente es un rumor, dilo como rumor.
- Redacción 100 % propia: no copies frases de las fuentes (puedes traducir y resumir con tus palabras).
- Si las fuentes están en inglés o japonés, tradúcelas.
- Entre 450 y 750 palabras en el cuerpo.

Responde SOLO con un objeto JSON válido, sin texto antes ni después:
{"titulo": "titular para la web, máx. 75 caracteres, con la palabra clave al inicio",
 "slug": "slug-corto-sin-acentos",
 "extracto": "1 o 2 frases para Google (máx. 155 caracteres)",
 "cuerpo_html": "<p>...</p><h2>...</h2><p>...</p>",
 "titular_naranja": "la parte del titular de Instagram que va en naranja: el sujeto y lo que pasó (2 a 5 palabras)",
 "titular_blanco": "el resto del titular de Instagram (3 a 8 palabras); juntos no pasan de 12 palabras",
 "etiqueta": "NOTICIAS o ESPORTS",
 "caption": "texto para Instagram: gancho de 1 línea, 2 o 3 frases de contexto, pregunta a la comunidad y «Lee la nota completa en npclatino.com (link en la bio)»",
 "hashtags": ["#NPCLatino", "#SoloParaGamers", "... 6 a 10 en total"],
 "es_esports": true|false}"""


def _numeros(t):
    return set(re.sub(r"[.,]", "", n) for n in re.findall(r"\d[\d.,]*\d|\d", t or ""))


def material(candidata, max_articulos=3):
    """Arma el material: titulares y resúmenes de todas las fuentes, y el texto completo de las mejores."""
    piezas, imagen = [], None
    for i, f in enumerate(candidata["fuentes"][:8]):
        texto = ""
        if i < max_articulos:
            texto, og = captar.texto_articulo(f["link"])
            imagen = imagen or og or f.get("imagen")
        else:
            imagen = imagen or f.get("imagen")
        piezas.append(f"### Fuente {i + 1}: {f['fuente']} ({f['idioma']}) — {f['link']}\n"
                      f"Titular: {f['titulo']}\nResumen: {f['resumen']}\n"
                      + (f"Texto: {texto}\n" if texto else ""))
    return "\n".join(piezas), imagen


def redactar(candidata):
    """Devuelve (nota, imagen_url, modelo|error)."""
    mat, imagen = material(candidata)
    permitidos = _numeros(mat)

    def validar(j):
        for k in ("titulo", "cuerpo_html", "titular_naranja", "titular_blanco", "caption", "extracto"):
            if not isinstance(j.get(k), str) or not j[k].strip():
                return f"falta {k}"
        palabras = len(re.sub(r"<[^>]+>", " ", j["cuerpo_html"]).split())
        if palabras < 300:
            return f"cuerpo corto ({palabras} palabras)"
        # Ningún número que no esté en las fuentes (años y cifras inventadas = noticia falsa).
        inventados = [n for n in _numeros(re.sub(r"<[^>]+>|https?://\S+", " ", j["cuerpo_html"] + " " + j["titulo"]))
                      if n not in permitidos and len(n) > 1]
        if inventados:
            return f"cifras que no están en las fuentes: {inventados[:5]}"
        return None

    mensaje = f"TEMA: {candidata['titular']}\n\nFUENTES:\n{mat}"
    nota, modelo = ia.chat_json(SISTEMA, mensaje, validar)
    if nota:
        nota["hashtags"] = [h if h.startswith("#") else "#" + h for h in (nota.get("hashtags") or [])][:10]
        if "#NPCLatino" not in nota["hashtags"]:
            nota["hashtags"].insert(0, "#NPCLatino")
        nota["fuentes"] = [{"fuente": f["fuente"], "link": f["link"]} for f in candidata["fuentes"][:8]]
    return nota, imagen, modelo
