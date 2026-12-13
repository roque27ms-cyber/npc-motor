"""Perfiles de equipo de Patria al Mando (Liga Dominicana de Street Fighter 6).

Los datos viven en datos/patria-al-mando.json. Cada vez que ese archivo cambia (se agrega una jornada),
el motor rehace las cuatro notas de perfil en WordPress: tabla, resultados del equipo y números de cada jugador.
La primera vez las crea como borrador; después solo actualiza su contenido (no les cambia el estado)."""
import hashlib
import html
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(RAIZ, "datos", "patria-al-mando.json")
VERSION = 3  # subir si cambia la plantilla, para que se rehagan las notas

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]


def cargar():
    return json.load(open(DATOS, encoding="utf-8"))


def huella(d):
    return hashlib.sha1((json.dumps(d, sort_keys=True) + str(VERSION)).encode()).hexdigest()


def _fecha(iso):
    a, m, d = iso.split("-")
    return f"{int(d)} de {MESES[int(m) - 1]}"


def calcular(d):
    """Puntos por equipo, récord de series y números por jugador."""
    eq = {k: {"pts": 0, "sg": 0, "sp": 0, "series": []} for k in d["equipos"]}
    jug = {}
    equipo_de = {j["nick"]: k for k, e in d["equipos"].items() for j in e["jugadores"]}

    def j(nick):
        return jug.setdefault(nick, {"g": 0, "p": 0, "pts": 0, "pg": 0, "pp": 0, "marcador_completo": True,
                                     "personajes": [], "series": 0})

    for jo in d["jornadas"]:
        for s in jo["series"]:
            pa = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "a")
            pb = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "b")
            for lado, otro, mios, suyos in (("a", "b", pa, pb), ("b", "a", pb, pa)):
                k = s[lado]
                eq[k]["pts"] += mios
                eq[k]["sg" if mios > suyos else "sp"] += 1
                eq[k]["series"].append({"jornada": jo["n"], "fecha": jo["fecha"], "rival": s[otro],
                                        "mios": mios, "suyos": suyos, "encuentros": s["encuentros"], "lado": lado})
            for e in s["encuentros"]:
                for lado, otro in (("a", "b"), ("b", "a")):
                    x = j(e[lado])
                    x["series"] += 1
                    p = e.get("p" + lado)
                    if p and p not in x["personajes"]:
                        x["personajes"].append(p)
                    if e["gana"] == lado:
                        x["g"] += 1
                        x["pts"] += e["pts"]
                    else:
                        x["p"] += 1
                    if e.get("marcador"):
                        m = [int(n) for n in e["marcador"].split("-")]
                        mios, suyos = (m[0], m[1]) if lado == "a" else (m[1], m[0])
                        x["pg"] += mios
                        x["pp"] += suyos
                    else:
                        x["marcador_completo"] = False
    tabla = sorted(eq, key=lambda k: (-eq[k]["pts"], -eq[k]["sg"], d["equipos"][k]["nombre"]))
    return eq, jug, tabla, equipo_de


def _puesto(k, eq, tabla):
    """Mismo puesto para equipos empatados en puntos y series ganadas."""
    clave = lambda t: (eq[t]["pts"], eq[t]["sg"])
    puesto = 1 + sum(1 for t in tabla if clave(t) > clave(k))
    return puesto, sum(1 for t in tabla if clave(t) == clave(k)) > 1


def _n(d, k):
    return d["equipos"][k]["nombre"]


def _encuentro(d, e, lado):
    otro = "b" if lado == "a" else "a"
    yo, rival = e[lado], e[otro]
    pyo, prival = e.get("p" + lado), e.get("p" + otro)
    gano = e["gana"] == lado
    marc = ""
    if e.get("marcador"):
        m = e["marcador"].split("-")
        marc = f" {m[0]}-{m[1]}" if lado == "a" else f" {m[1]}-{m[0]}"
    vs = f"{html.escape(yo)}{f' ({pyo})' if pyo else ''} vs. {html.escape(rival)}{f' ({prival})' if prival else ''}"
    res = f"<strong>{'ganó' if gano else 'perdió'}{marc}</strong>"
    return f"<li>{vs}: {res} · {e['pts']} puntos en juego</li>"


def perfil(d, k, calc):
    eq, jug, tabla, _ = calc
    e = d["equipos"][k]
    yo = eq[k]
    puesto, empate = _puesto(k, eq, tabla)
    ultima = d["jornadas"][-1]
    nombre = html.escape(e["nombre"])
    h = []
    origen = f", de {e['origen']}," if e.get("origen") else ""
    h.append(f"<p>{nombre}{origen} es uno de los cuatro equipos de {d['liga']}, la {d['subtitulo']}. "
             f"La organizan {d['organizan']}, con el patrocinio de {d['patrocinan']}. "
             f"Su capitán es {html.escape(e['capitan'])}.</p>")
    h.append(f"<p><em>Actualizado tras la jornada {ultima['n']} ({_fecha(ultima['fecha'])}).</em></p>")

    h.append("<h2>Cómo va el equipo</h2>")
    h.append(f"<p>{nombre} está en el <strong>puesto {puesto} de 4{' (empatado)' if empate else ''}</strong> con <strong>{yo['pts']} puntos</strong>. "
             f"Ha ganado {yo['sg']} {'serie' if yo['sg'] == 1 else 'series'} y perdido {yo['sp']}.</p>")
    filas = "".join(
        f"<tr><td>{_puesto(t, eq, tabla)[0]}</td><td>{'<strong>' if t == k else ''}{html.escape(_n(d, t))}{'</strong>' if t == k else ''}</td>"
        f"<td>{eq[t]['sg']}-{eq[t]['sp']}</td><td>{eq[t]['pts']}</td></tr>" for i, t in enumerate(tabla))
    h.append('<figure class="wp-block-table"><table><thead><tr><th>#</th><th>Equipo</th><th>Series (G-P)</th>'
             f'<th>Puntos</th></tr></thead><tbody>{filas}</tbody></table></figure>')

    h.append("<h2>Plantilla</h2><ul>")
    for p in e["jugadores"]:
        nota = f". {html.escape(p['nota'])}" if p.get("nota") else ""
        h.append(f"<li><strong>{html.escape(p['nick'])}</strong>{nota}</li>")
    h.append("</ul>")

    h.append("<h2>Números de cada jugador</h2>")
    filas = []
    for p in e["jugadores"]:
        x = jug.get(p["nick"])
        if not x:
            filas.append(f"<tr><td>{html.escape(p['nick'])}</td><td>—</td><td>0</td><td>—</td><td>0</td></tr>")
            continue
        part = (f"{x['pg']}-{x['pp']}" if x["pg"] + x["pp"] else "—") + ("" if x["marcador_completo"] else "*")
        filas.append(f"<tr><td>{html.escape(p['nick'])}</td><td>{', '.join(x['personajes']) or '—'}</td>"
                     f"<td>{x['g']}-{x['p']}</td><td>{part}</td><td>{x['pts']}</td></tr>")
    h.append('<figure class="wp-block-table"><table><thead><tr><th>Jugador</th><th>Personajes usados</th>'
             '<th>Encuentros (G-P)</th><th>Partidas (G-P)</th><th>Puntos aportados</th></tr></thead>'
             f'<tbody>{"".join(filas)}</tbody></table></figure>')
    if any(jug.get(p["nick"]) and not jug[p["nick"]]["marcador_completo"] for p in e["jugadores"]):
        h.append("<p><small>* No incluye las partidas de un encuentro cuyo marcador exacto no se mostró en la transmisión.</small></p>")
    sin = [p["nick"] for p in e["jugadores"] if p["nick"] not in jug]
    if sin:
        h.append(f"<p>{' y '.join(', '.join(sin).rsplit(', ', 1))} {'no ha jugado' if len(sin) == 1 else 'no han jugado'} todavía.</p>")

    h.append("<h2>Resultados</h2>")
    for s in yo["series"]:
        ga = s["mios"] > s["suyos"]
        h.append(f"<h3>Jornada {s['jornada']}: {nombre} {s['mios']}-{s['suyos']} {html.escape(_n(d, s['rival']))}</h3>")
        h.append(f"<p>{'Victoria' if ga else 'Derrota'}.</p><ul>")
        h.extend(_encuentro(d, en, s["lado"]) for en in s["encuentros"])
        h.append("</ul>")
    links = d.get("articulo_jornada", {})
    if links:
        h.append("<p>" + " ".join(f'<a href="{u}">Crónica de la jornada {n}</a>.' for n, u in links.items()) + "</p>")

    prox = d.get("proxima") or {}
    mias = [s for s in prox.get("series", []) if k in s]
    h.append("<h2>Lo que viene</h2>")
    if mias:
        rivales = [html.escape(_n(d, s[1] if s[0] == k else s[0])) for s in mias]
        cuando = f" ({_fecha(prox['fecha'])})" if prox.get("fecha") else ""
        h.append(f"<p>En la jornada {prox['n']}{cuando}, {nombre} se enfrenta a {' y a '.join(rivales)}.</p>")
    else:
        h.append(f"<p>{nombre} descansa en la jornada {prox.get('n', '')}.</p>" if prox else "<p>Por confirmar.</p>")
    h.append(f"<h2>Formato</h2><p>{d['formato']}</p>")
    h.append('<p>En NPC Latino actualizamos este perfil después de cada jornada. Los mejores momentos están en '
             'nuestro Instagram, <a href="https://www.instagram.com/npclatino/">@npclatino</a>.</p>')

    titulo = f"{e['nombre']} en Patria al Mando: plantilla, resultados y números de cada jugador"
    extracto = (f"Perfil de {e['nombre']} en Patria al Mando, la {d['subtitulo']}: puesto {puesto} con {yo['pts']} puntos "
                f"tras la jornada {ultima['n']}, plantilla y rendimiento de cada jugador.")
    return {"titulo": titulo, "slug": f"patria-al-mando-{k}", "html": "\n".join(h), "extracto": extracto,
            "focus": f"{e['nombre']} Patria al Mando", "metadesc": extracto[:155]}


def _logo(d, k, s=32):
    u = d["equipos"][k].get("logo")
    return (f'<img src="{u}" alt="{html.escape(_n(d, k))}" width="{s}" height="{s}" '
            f'style="display:inline-block;width:{s}px;height:{s}px;border-radius:50%;margin:0 8px 0 0;flex:none" />') if u else ""


def _eq_link(d, k, logo=True):
    e = d["equipos"][k]
    nombre = html.escape(e["nombre"])
    txt = (_logo(d, k) if logo else "") + f"<span>{nombre}</span>"
    est = 'style="display:inline-flex;align-items:center;white-space:nowrap"'
    return f'<a href="{e["perfil"]}" {est}>{txt}</a>' if e.get("perfil") else f"<span {est}>{txt}</span>"


def hub(d, calc):
    """Página de seguimiento rápido de la liga."""
    eq, jug, tabla, equipo_de = calc
    ultima = d["jornadas"][-1]
    h = []
    h.append(f"<p><strong>{d['liga']}</strong> es la {d['subtitulo']}. La organizan {d['organizan']}, "
             f"con el patrocinio de {d['patrocinan']}. Aquí tienes todo para seguirla de un vistazo: tabla, "
             f"resultados, próximos duelos, líderes y los perfiles de cada equipo.</p>")
    h.append(f"<p><em>Actualizado tras la jornada {ultima['n']} ({_fecha(ultima['fecha'])}).</em></p>")
    dv = d.get("donde_ver") or {}
    if dv:
        h.append("<h2>Dónde verla</h2>")
        h.append(f"<p>{dv['horario']} por <strong>{dv['tv']}</strong> y en YouTube por "
                 f"<a href=\"{dv['youtube_url']}\">{html.escape(dv['youtube_nombre'])}</a>, donde también queda la grabación completa.</p>")

    h.append("<h2>Tabla de posiciones</h2>")
    filas = "".join(
        f"<tr><td>{_puesto(t, eq, tabla)[0]}</td><td>{_eq_link(d, t)}</td><td>{eq[t]['sg']}-{eq[t]['sp']}</td>"
        f"<td><strong>{eq[t]['pts']}</strong></td></tr>" for t in tabla)
    h.append('<figure class="wp-block-table"><table><thead><tr><th>#</th><th>Equipo</th><th>Series (G-P)</th>'
             f'<th>Puntos</th></tr></thead><tbody>{filas}</tbody></table></figure>')

    prox = d.get("proxima") or {}
    if prox.get("series"):
        cuando = f" · {_fecha(prox['fecha'])}" if prox.get("fecha") else ""
        h.append(f"<h2>Próxima jornada (jornada {prox['n']}{cuando})</h2><ul>")
        for a, b in prox["series"]:
            h.append(f'<li style="margin-bottom:8px">{_eq_link(d, a)} <strong style="margin:0 8px">vs.</strong> {_eq_link(d, b)}</li>')
        h.append("</ul>")

    # líderes
    h.append("<h2>Líderes de la liga</h2>")
    mvps = [(jo["n"], jo["mvp"]) for jo in d["jornadas"] if jo.get("mvp")]
    if mvps:
        h.append("<h3>MVP de cada jornada</h3><ul>")
        for n, m in mvps:
            h.append(f"<li><strong>Jornada {n}: {html.escape(m['nick'])}</strong> ({html.escape(_n(d, m['equipo']))}). {html.escape(m['motivo'])}</li>")
        h.append("</ul>")
    rk = sorted(((x["pts"], x["g"], nick) for nick, x in jug.items() if x["pts"] > 0), key=lambda r: (-r[0], -r[1], r[2].lower()))
    if rk:
        h.append("<h3>Puntos aportados por jugador</h3>")
        filas = "".join(
            f"<tr><td>{html.escape(nick)}</td><td>{_eq_link(d, equipo_de[nick]) if nick in equipo_de else ''}</td>"
            f"<td>{jug[nick]['g']}-{jug[nick]['p']}</td><td><strong>{pts}</strong></td></tr>" for pts, g, nick in rk[:10])
        h.append('<figure class="wp-block-table"><table><thead><tr><th>Jugador</th><th>Equipo</th><th>Encuentros (G-P)</th>'
                 f'<th>Puntos</th></tr></thead><tbody>{filas}</tbody></table></figure>')
    # curiosidades calculadas
    enc = [e for jo in d["jornadas"] for s in jo["series"] for e in s["encuentros"]]
    partidas = sum(sum(int(x) for x in e["marcador"].split("-")) for e in enc if e.get("marcador"))
    rem = sum(1 for e in enc if e.get("remontada"))
    uso = {}
    for e in enc:
        for l in "ab":
            pj = e.get("p" + l)
            if pj:
                u = uso.setdefault(pj, [0, 0]); u[0 if e["gana"] == l else 1] += 1
    top = max(uso.items(), key=lambda kv: (sum(kv[1]), kv[1][0])) if uso else None
    barr = sum(1 for jo in d["jornadas"] for s in jo["series"]
               if len({e["gana"] for e in s["encuentros"]}) == 1)
    h.append("<h3>Números de la temporada</h3><ul>")
    h.append(f"<li><strong>{len(enc)}</strong> encuentros y <strong>{partidas}</strong> partidas jugadas.</li>")
    if rem:
        h.append(f"<li><strong>{rem}</strong> remontadas: encuentros que ganó quien perdió la primera partida.</li>")
    if uso:
        h.append(f"<li><strong>{len(uso)}</strong> personajes distintos. El más usado: <strong>{html.escape(top[0])}</strong> "
                 f"({sum(top[1])} veces, {top[1][0]}-{top[1][1]}).</li>")
    if barr:
        h.append(f"<li><strong>{barr}</strong> {'barrida' if barr == 1 else 'barridas'} (serie ganada sin ceder un encuentro).</li>")
    h.append("</ul>")

    h.append("<h2>Resultados</h2>")
    links = d.get("articulo_jornada", {})
    for jo in reversed(d["jornadas"]):
        h.append(f"<h3>Jornada {jo['n']} · {_fecha(jo['fecha'])}</h3>")
        for s in jo["series"]:
            pa = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "a")
            pb = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "b")
            h.append(f"<p><strong>{_eq_link(d, s['a'])} {pa}-{pb} {_eq_link(d, s['b'])}</strong></p><ul>")
            for e in s["encuentros"]:
                g = e[e["gana"]]; p_ = e[("b" if e["gana"] == "a" else "a")]
                m = e.get("marcador") or ""
                if m and e["gana"] == "b":
                    m = "-".join(reversed(m.split("-")))
                extra = " · remontada" if e.get("remontada") else ""
                h.append(f"<li>{html.escape(g)} venció a {html.escape(p_)} {m} ({e['pts']} pts){extra}</li>")
            h.append("</ul>")
        extras = []
        if links.get(str(jo["n"])):
            extras.append(f'<a href="{links[str(jo["n"])]}">Crónica de la jornada</a>')
        if jo.get("video"):
            extras.append(f'<a href="{jo["video"]}">Ver la transmisión completa</a>')
        if extras:
            h.append("<p>" + " · ".join(extras) + "</p>")

    h.append("<h2>Los equipos</h2><ul>")
    for k in tabla:
        e = d["equipos"][k]
        origen = f", de {e['origen']}" if e.get("origen") else ""
        h.append(f"<li>{_eq_link(d, k)}{origen}. Capitán: {html.escape(e['capitan'])}. "
                 f"Plantilla: {', '.join(html.escape(j['nick']) for j in e['jugadores'])}.</li>")
    h.append("</ul>")
    h.append(f"<h2>Formato</h2><p>{d['formato']}</p>")
    if d.get("seccion_url"):
        h.append(f'<p>Todas las noticias de la liga están en nuestra sección <a href="{d["seccion_url"]}">Patria al Mando</a>. '
                 'Los mejores momentos, en nuestro Instagram <a href="https://www.instagram.com/npclatino/">@npclatino</a>.</p>')
    titulo = "Patria al Mando: tabla y resultados"
    seo = "Patria al Mando: tabla, resultados y calendario de la Liga Dominicana de Street Fighter 6"
    desc = (f"Sigue Patria al Mando, la {d['subtitulo']}: tabla de posiciones, resultados de cada jornada, "
            "próximos duelos, MVP y dónde verla.")
    return {"titulo": titulo, "seo": seo, "slug": "patria-al-mando", "html": "\n".join(h), "metadesc": desc[:155],
            "focus": "Patria al Mando"}


def todos():
    d = cargar()
    calc = calcular(d)
    return d, {k: perfil(d, k, calc) for k in d["equipos"]}


def sincronizar(estado_cargar, estado_guardar, wp):
    """Llamado por el motor en cada corrida. Solo hace algo si cambiaron los datos."""
    if not wp.disponible():
        return None
    d = cargar()
    reg = estado_cargar("patria_perfiles.json", {"hash": None, "posts": {}})
    h = huella(d)
    if reg.get("hash") == h:
        return None
    calc = calcular(d)
    hechos = []
    for k in d["equipos"]:
        p = perfil(d, k, calc)
        pid = reg["posts"].get(k)
        datos = {"content": p["html"], "excerpt": p["extracto"],
                 "meta": {"_yoast_wpseo_metadesc": p["metadesc"]}}
        if pid:
            r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/posts/{pid}", json=datos, headers=wp._auth(), timeout=60)
        else:
            datos.update({"title": p["titulo"], "slug": p["slug"], "status": "draft",
                          "categories": [wp.CATEGORIAS["noticias"], wp.CATEGORIAS["esports"], 1101, d.get("categoria_id", 1103)],  # Escena Latina + Patria al Mando,
                          "author": wp.AUTOR_ID, "ppma_author": [wp.AUTOR_TERMINO]})
            datos["meta"]["_yoast_wpseo_focuskw"] = p["focus"]
            r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/posts", json=datos, headers=wp._auth(), timeout=60)
        r.raise_for_status()
        reg["posts"][k] = r.json()["id"]
        hechos.append(k)
    hp = hub(d, calc)
    datos = {"title": hp["titulo"], "content": hp["html"],
             "meta": {"_yoast_wpseo_metadesc": hp["metadesc"], "_yoast_wpseo_title": hp["seo"] + " - NPC Latino"}}
    pid = reg.get("hub")
    if pid:
        r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/pages/{pid}", json=datos, headers=wp._auth(), timeout=60)
    else:
        datos.update({"title": hp["titulo"], "slug": hp["slug"], "status": "draft", "author": wp.AUTOR_ID})
        datos["meta"]["_yoast_wpseo_focuskw"] = hp["focus"]
        r = wp._web.post(f"{wp.SITIO}/wp-json/wp/v2/pages", json=datos, headers=wp._auth(), timeout=60)
    r.raise_for_status()
    reg["hub"] = r.json()["id"]
    hechos.append("hub")
    reg["hash"] = h
    estado_guardar("patria_perfiles.json", reg)
    return hechos


if __name__ == "__main__":  # vista previa local: python motor/patria.py
    d, ps = todos()
    os.makedirs("/tmp/patria", exist_ok=True)
    for k, p in ps.items():
        open(f"/tmp/patria/{k}.html", "w").write(f"<h1>{p['titulo']}</h1>\n{p['html']}")
        print(k, "->", f"/tmp/patria/{k}.html")
    hp = hub(d, calcular(d))
    open("/tmp/patria/hub.html", "w").write(f"<h1>{hp['titulo']}</h1>\n{hp['html']}")
    print("hub -> /tmp/patria/hub.html")
