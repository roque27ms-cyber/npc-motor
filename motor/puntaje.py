"""Agrupa las noticias por tema (aunque vengan en español, inglés o japonés) y les da un puntaje viral."""
import re
import unicodedata
from datetime import datetime, timezone

import ia

UTC = timezone.utc
PESO_TIPO = {"primaria": 3.0, "medio": 2.0, "google": 1.5, "japon": 1.0}
UMBRAL_EMB = 0.78

# Bono NPC: lo que solo NPC Latino puede contar pesa más.
BONOS = [
    (12, "RD", r"menard|dominican|rep[uú]blica dominicana|\brd\b|santo domingo|santiago de los caballeros|"
               r"efight club|caribe[nñ]o|quisqueya"),
    (6, "Latino", r"latinoam[eé]rica|latam|latino|m[eé]xico|puerto rico|colombia|argentina|chile|per[uú]|"
                  r"venezuela|costa rica|panam[aá]|en espa[nñ]ol"),
    (6, "Pelea/esports", r"street fighter|\bsf6\b|tekken|smash|\bevo\b|capcom cup|fighting game|"
                         r"juegos? de pelea|torneo|tournament|esports?|campe[oó]n|champion|"
                         r"red bull|topanga|\bufa\b|combo breaker|ceo 20"),
    (3, "Franquicia grande", r"gta|grand theft auto|pok[eé]mon|nintendo|switch 2|playstation|ps5|xbox|"
                             r"fortnite|mario|zelda|call of duty|minecraft|valorant|league of legends"),
]


def _norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return set(w for w in re.findall(r"[a-z0-9]{3,}", t))


def _jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def agrupar(noticias):
    """Lista de grupos (cada uno una lista de noticias del mismo tema)."""
    textos = [n["titulo"] + ". " + n["resumen"][:200] for n in noticias]
    vec = ia.embeddings(textos)
    grupos, centros = [], []
    for i, n in enumerate(noticias):
        mejor, sim = None, 0.0
        for g, c in enumerate(centros):
            if vec:
                s = sum(x * y for x, y in zip(vec[i], c))
            else:
                s = max(_jaccard(_norm(n["titulo"]), _norm(m["titulo"])) for m in grupos[g])
                s = s + 0.28 if s >= 0.5 else s  # equivale al umbral de embeddings
            if s > sim:
                mejor, sim = g, s
        if mejor is not None and sim >= UMBRAL_EMB:
            grupos[mejor].append(n)
            if vec:
                k = len(grupos[mejor])
                c = [(a * (k - 1) + b) / k for a, b in zip(centros[mejor], vec[i])]
                nrm = sum(x * x for x in c) ** 0.5 or 1.0
                centros[mejor] = [x / nrm for x in c]
        else:
            grupos.append([n])
            centros.append(vec[i] if vec else None)
    return grupos


def _horas(fecha, ahora):
    try:
        return (ahora - datetime.fromisoformat(fecha)).total_seconds() / 3600
    except (TypeError, ValueError):
        return 24.0


def _titular(grupo):
    """El titular más útil para la bandeja: primero en español, primero de fuente oficial."""
    orden = {"primaria": 0, "medio": 1, "google": 2, "japon": 3}
    return sorted(grupo, key=lambda n: (n["idioma"] != "es", orden.get(n["tipo"], 9), len(n["titulo"])))[0]


def puntuar(grupo, ahora=None):
    ahora = ahora or datetime.now(UTC)
    por_fuente = {}
    for n in grupo:
        por_fuente.setdefault(n["fuente"], n)
    fuentes = list(por_fuente.values())
    cobertura = sum(PESO_TIPO.get(n["tipo"], 1.0) for n in fuentes)
    recientes = [n for n in fuentes if _horas(n["fecha"], ahora) <= 6]
    velocidad = 1.5 * len(recientes)
    puntos = min(cobertura, 30) + velocidad
    motivos = [f"{len(fuentes)} fuente{'s' if len(fuentes) != 1 else ''}"]
    if recientes:
        motivos.append(f"{len(recientes)} en las últimas 6 h")
    if any(n["tipo"] == "primaria" for n in fuentes):
        puntos += 3
        motivos.append("fuente oficial")
    primero = min(grupo, key=lambda n: n["fecha"])
    if primero["tipo"] == "japon" and any(n["tipo"] != "japon" for n in grupo):
        puntos += 3
        motivos.append("Japón se adelantó")
    texto = " ".join(n["titulo"] + " " + n["resumen"] for n in grupo).lower()
    for valor, nombre, patron in BONOS:
        if re.search(patron, texto):
            puntos += valor
            motivos.append(f"bono {nombre}")
    ultima = min(_horas(n["fecha"], ahora) for n in grupo)
    frescura = max(0.4, 1 - max(ultima, 0) / 48)
    puntos = round(puntos * frescura, 1)
    principal = _titular(grupo)
    return {
        "puntaje": puntos,
        "titular": principal["titulo"],
        "motivo": " · ".join(motivos),
        "fuentes": [{"fuente": n["fuente"], "titulo": n["titulo"], "link": n["link"], "tipo": n["tipo"],
                     "idioma": n["idioma"], "fecha": n["fecha"], "resumen": n["resumen"], "imagen": n["imagen"]}
                    for n in sorted(fuentes, key=lambda n: (n["tipo"] != "primaria", n["idioma"] != "es"))],
        "solo_japon": all(n["tipo"] == "japon" for n in grupo),
        "ultima_hora": round(ultima, 1),
    }
