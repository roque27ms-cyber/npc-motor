"""Redacta la noticia con la voz de NPC Latino a partir de las fuentes del tema."""
import os
import re
from datetime import datetime

import captar
import ia

SISTEMA = """Eres redactor de NPC Latino (npclatino.com), portal dominicano de noticias de videojuegos y esports.
Sigue la GUÍA DE VOZ de la casa (va al final de estas instrucciones) y además:
- Párrafos cortos (2 a 4 frases). Frases claras, voz activa.
- Subtítulos <h2> en forma de pregunta o de dato concreto (ayudan en Google), por ejemplo «¿Cuándo llega a Switch 2?».
- Das contexto: qué pasó, por qué importa, antecedentes y qué viene después. Si toca a la comunidad
  dominicana o latina (jugadores como MenaRD, torneos, precios, horarios), dilo y destácalo.
- Citas las fuentes con enlace dentro del texto: «según <a href="URL">Medio</a>».
- Cierras con una pregunta a la comunidad. El artículo web NO lleva «link en la bio» ni llamados a Instagram.
- No afirmes cómo se siente la comunidad («está emocionada», «está ansiosa») si las fuentes no lo dicen.

REGLAS DURAS:
- Usa SOLO los datos de las fuentes que se te dan. No inventes cifras, fechas, nombres, citas, causas ni detalles.
  Si las fuentes no explican por qué pasó algo, NO lo supongas: dilo («todavía no se sabe…»).
  El contexto que agregues debe ser conocimiento general verificable (qué es el juego, su saga, su comunidad),
  nunca hechos nuevos sobre la noticia. Si una fuente es un rumor, dilo como rumor.
- Redacción 100 % propia: no copies frases de las fuentes (puedes traducir y resumir con tus palabras).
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


MIN_TEXTO = 700  # caracteres de texto real de las fuentes; con menos, la IA rellenaría inventando


def redactar(candidata):
    """Devuelve (nota, imagen_url, modelo|error)."""
    mat, imagen, total = material(candidata)
    if total < MIN_TEXTO:
        return None, imagen, ("las fuentes no traen texto suficiente para escribir sin inventar "
                              f"({total} caracteres); elige otra noticia o pega el enlace del medio original")
    permitidos = _numeros(mat + " " + candidata["titular"]) | {str(datetime.now().year), str(datetime.now().year + 1)}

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
        nota["etiqueta"] = "ESPORTS" if str(nota.get("etiqueta", "")).strip().upper() == "ESPORTS" else "NOTICIAS"
        nota["es_esports"] = nota["etiqueta"] == "ESPORTS"
        nota["cuerpo_html"] = re.sub(r"[^.!?¡>]*link en la bio[^<]*", "", nota["cuerpo_html"], flags=re.I)
        nota["hashtags"] = [h if h.startswith("#") else "#" + h for h in (nota.get("hashtags") or [])][:10]
        if "#NPCLatino" not in nota["hashtags"]:
            nota["hashtags"].insert(0, "#NPCLatino")
        nota["fuentes"] = [{"fuente": f["fuente"], "link": f["link"]} for f in candidata["fuentes"][:8]]
    return nota, imagen, modelo
