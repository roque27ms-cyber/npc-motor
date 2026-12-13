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
VERSION = 8  # subir si cambia la plantilla, para que se rehagan las notas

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
    if d.get("hub_url"):
        h.append(f'<p><strong><a href="{d["hub_url"]}">Tabla, resultados y próximos duelos de Patria al Mando</a></strong></p>')
    if d.get("sitio_oficial"):
        h.append(f'<p>Calendario, reglas y clasificación oficial en el sitio de la liga: <a href="{d["sitio_oficial"]}">efightclubrd.com</a>.</p>')
    h.append('<p>En NPC Latino actualizamos este perfil después de cada jornada. Los mejores momentos están en '
             'nuestro Instagram, <a href="https://www.instagram.com/npclatino/">@npclatino</a>.</p>')

    titulo = f"{e['nombre']} en Patria al Mando: plantilla, resultados y números de cada jugador"
    extracto = (f"Perfil de {e['nombre']} en Patria al Mando, la {d['subtitulo']}: puesto {puesto} con {yo['pts']} puntos "
                f"tras la jornada {ultima['n']}, plantilla y rendimiento de cada jugador.")
    return {"titulo": titulo, "slug": f"patria-al-mando-{k}", "html": _externos("\n".join(h)), "extracto": extracto,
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


CSS_HUB = """
<style>
.pam{--nv:#071634;--nv2:#0d2350;--or:#ff6a13;--tx:#0b1020;--mu:#5d6680;--bd:#e3e7f0;font-family:inherit;color:var(--tx)}
.pam *{box-sizing:border-box}
.pam a{text-decoration:none;color:inherit}
.pam img{display:block;max-width:none;margin:0}
.pam-hero{background:linear-gradient(135deg,var(--nv) 0%,var(--nv2) 100%);color:#fff;border-radius:18px;padding:28px 26px;margin:0 0 28px;position:relative;overflow:hidden}
.pam-hero:after{content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;border-radius:50%;background:var(--or);opacity:.18}
.pam-kicker{font-size:13px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--or)}
.pam-h1{font-size:34px;line-height:1.05;font-weight:900;text-transform:uppercase;margin:6px 0 10px;color:#fff}
.pam-hero p{color:#d7def0;margin:0 0 16px;font-size:16px;line-height:1.5;max-width:620px}
.pam-chips{display:flex;flex-wrap:wrap;gap:8px}
.pam-chip{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);border-radius:999px;padding:7px 14px;font-size:14px;font-weight:700;color:#fff}
.pam-chip.or{background:var(--or);border-color:var(--or)}
.pam-sec{margin:0 0 30px}
.pam-h2{display:flex;align-items:center;gap:10px;font-size:22px;font-weight:900;text-transform:uppercase;margin:0 0 14px;color:var(--tx)}
.pam-h2:before{content:"";width:6px;height:24px;border-radius:3px;background:var(--or)}
.pam-tabla{border:1px solid var(--bd);border-radius:14px;overflow:hidden}
.pam-fila{display:flex;align-items:center;gap:14px;padding:12px 16px;border-top:1px solid var(--bd);background:#fff}
.pam-fila:first-child{border-top:0}
.pam-fila.lider{background:#fff6f0}
.pam-pos{width:30px;height:30px;border-radius:8px;background:var(--nv);color:#fff;font-weight:900;display:flex;align-items:center;justify-content:center;flex:none}
.pam-fila.lider .pam-pos{background:var(--or)}
.pam-logo{border-radius:50%;flex:none}
.pam-nom{flex:1;font-weight:800;font-size:17px;min-width:0}
.pam-nom small{display:block;font-weight:600;color:var(--mu);font-size:13px}
.pam-pts{font-size:26px;font-weight:900;color:var(--or);text-align:right;line-height:1}
.pam-pts small{display:block;font-size:11px;color:var(--mu);font-weight:700;letter-spacing:.08em}
.pam-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.pam-grid.c4{grid-template-columns:repeat(4,1fr)}
.pam-grid.c3{grid-template-columns:repeat(3,1fr)}
.pam-vs{border:1px solid var(--bd);border-radius:14px;padding:16px 12px;display:flex;align-items:center;justify-content:space-between;gap:8px;background:#fff}
.pam-vs .eq{display:flex;flex-direction:column;align-items:center;gap:6px;font-weight:800;font-size:14px;text-align:center;flex:1}
.pam-vs .x{font-weight:900;color:var(--or);font-size:18px}
.pam-mvp{display:flex;gap:16px;align-items:center;background:var(--nv);color:#fff;border-radius:16px;padding:18px;margin:0 0 14px}
.pam-mvp .tag{font-size:12px;font-weight:800;letter-spacing:.12em;color:var(--or);text-transform:uppercase}
.pam-mvp .n{font-size:28px;font-weight:900;text-transform:uppercase;line-height:1.1;color:#fff}
.pam-mvp p{margin:6px 0 0;color:#d7def0;font-size:15px;line-height:1.45}
.pam-bar{display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--bd)}
.pam-bar .who{width:150px;font-weight:800;font-size:15px;flex:none;display:flex;align-items:center;gap:8px}
.pam-bar .track{flex:1;height:10px;border-radius:5px;background:#eef1f7;overflow:hidden}
.pam-bar .fill{height:100%;background:var(--or);border-radius:5px}
.pam-bar .v{width:34px;text-align:right;font-weight:900}
.pam-stat{border:1px solid var(--bd);border-radius:14px;padding:16px;background:#fff}
.pam-stat b{display:block;font-size:34px;font-weight:900;color:var(--nv);line-height:1}
.pam-stat span{color:var(--mu);font-size:14px;font-weight:600}
.pam-serie{border:1px solid var(--bd);border-radius:14px;overflow:hidden;margin:0 0 12px;background:#fff}
.pam-marc{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:14px 16px;background:#f6f8fc}
.pam-marc .eq{display:flex;align-items:center;gap:10px;font-weight:800;flex:1;min-width:0}
.pam-marc .eq.der{justify-content:flex-end;text-align:right}
.pam-marc .sc{font-size:24px;font-weight:900;white-space:nowrap}
.pam-marc .sc .w{color:var(--or)}
.pam-enc{list-style:none;margin:0;padding:6px 16px 12px}
.pam-enc li{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-bottom:1px dashed var(--bd);font-size:14px;margin:0}
.pam-enc li:last-child{border-bottom:0}
.pam-enc .r{color:var(--mu);white-space:nowrap}
.pam-badge{background:var(--or);color:#fff;border-radius:6px;padding:1px 7px;font-size:11px;font-weight:800;margin-left:6px}
.pam-links{display:flex;flex-wrap:wrap;gap:10px;margin:4px 0 0}
.pam-btn{display:inline-block;background:var(--nv);color:#fff!important;border-radius:10px;padding:10px 16px;font-weight:800;font-size:14px}
.pam-btn.or{background:var(--or)}
.pam-team{border:1px solid var(--bd);border-radius:14px;padding:16px;text-align:center;background:#fff}
.pam-team img{margin:0 auto 10px!important}
.pam-team .n{font-weight:900;font-size:17px}
.pam-team .c{color:var(--mu);font-size:13px;margin:4px 0 10px}
.pam-team .pl{font-size:13px;line-height:1.5;margin:0 0 12px}
.pam-nota{color:var(--mu);font-size:14px;line-height:1.55}
@media(max-width:760px){.pam-grid.c4{grid-template-columns:repeat(2,1fr)}.pam-grid.c3{grid-template-columns:1fr}}
@media(max-width:560px){.pam-h1{font-size:26px}.pam-bar .who{width:110px;font-size:13px}.pam-marc .sc{font-size:20px}}
</style>
"""


def _externos(txt):
    """Enlaces fuera de npclatino.com: pestaña nueva."""
    import wordpress
    return wordpress.enlaces_externos_nueva_pestana(txt)


def _img(d, k, s):
    u = d["equipos"][k].get("logo")
    return f'<img class="pam-logo" src="{u}" alt="{html.escape(_n(d, k))}" width="{s}" height="{s}" style="width:{s}px;height:{s}px" />' if u else ""


def hub(d, calc):
    """Página de seguimiento rápido de la liga, con diseño propio (tablero de liga)."""
    eq, jug, tabla, equipo_de = calc
    E = html.escape
    ultima = d["jornadas"][-1]
    prox = d.get("proxima") or {}
    dv = d.get("donde_ver") or {}
    h = [CSS_HUB, '<div class="pam">']
    # encabezado
    h.append('<div class="pam-hero"><div class="pam-kicker">Liga Dominicana de Street Fighter 6</div>'
             f'<div class="pam-h1">Temporada 1</div>'
             f'<p>La organizan {E(d["organizan"])}, con el patrocinio de {E(d["patrocinan"])}. '
             'Tabla, resultados, próximos duelos y líderes, actualizados después de cada jornada.</p><div class="pam-chips">'
             f'<span class="pam-chip or">Jornada {ultima["n"]} jugada</span>')
    if prox.get("n"):
        h.append(f'<span class="pam-chip">Próxima: jornada {prox["n"]}' + (f' · {_fecha(prox["fecha"])}' if prox.get("fecha") else "") + "</span>")
    if dv:
        h.append(f'<span class="pam-chip">{E(dv["horario"])} · {E(dv["tv"])}</span>'
                 f'<a class="pam-chip" href="{dv["youtube_url"]}">▶ YouTube {E(dv["youtube_nombre"].split("(")[-1].rstrip(")"))}</a>')
    if d.get("sitio_oficial"):
        h.append(f'<a class="pam-chip" href="{d["sitio_oficial"]}">🌐 Sitio oficial de la liga</a>')
    h.append("</div></div>")

    # tabla
    h.append('<div class="pam-sec"><div class="pam-h2">Tabla de posiciones</div><div class="pam-tabla">')
    for t_ in tabla:
        e = d["equipos"][t_]
        pos, _ = _puesto(t_, eq, tabla)
        lider = " lider" if pos == 1 else ""
        h.append(f'<a class="pam-fila{lider}" href="{e.get("perfil", "#")}"><span class="pam-pos">{pos}</span>{_img(d, t_, 44)}'
                 f'<span class="pam-nom">{E(e["nombre"])}<small>Series {eq[t_]["sg"]}-{eq[t_]["sp"]} · Capitán: {E(e["capitan"])}</small></span>'
                 f'<span class="pam-pts">{eq[t_]["pts"]}<small>PTS</small></span></a>')
    h.append("</div></div>")

    # próxima jornada
    if prox.get("series"):
        cuando = f" · {_fecha(prox['fecha'])}" if prox.get("fecha") else ""
        h.append(f'<div class="pam-sec"><div class="pam-h2">Próxima jornada{cuando}</div><div class="pam-grid c3">')
        for a, b in prox["series"]:
            h.append(f'<div class="pam-vs"><a class="eq" href="{d["equipos"][a].get("perfil", "#")}">{_img(d, a, 56)}{E(_n(d, a))}</a>'
                     f'<span class="x">VS</span><a class="eq" href="{d["equipos"][b].get("perfil", "#")}">{_img(d, b, 56)}{E(_n(d, b))}</a></div>')
        h.append("</div></div>")

    # calendario completo
    cal = [c for c in d.get("calendario", []) if c.get("n") != prox.get("n")]
    if cal:
        h.append('<div class="pam-sec"><div class="pam-h2">Calendario</div><div class="pam-tabla">')
        for c in cal:
            nombre = "Playoffs" if c["n"] == "playoffs" else f'Jornada {c["n"]}'
            if c.get("series"):
                duelos = " · ".join(f'{E(_n(d, a_))} vs. {E(_n(d, b_))}' for a_, b_ in c["series"])
            else:
                duelos = E(c.get("nota", ""))
            h.append(f'<div class="pam-fila"><span class="pam-nom">{nombre}<small>{duelos}</small></span>'
                     f'<span class="pam-pts" style="font-size:15px;color:var(--nv)">{_fecha(c["fecha"])}</span></div>')
        h.append("</div>")
        if d.get("sitio_oficial"):
            h.append(f'<p class="pam-nota" style="margin:10px 0 0">Calendario oficial: <a href="{d["sitio_oficial"]}" style="color:var(--or);font-weight:800">efightclubrd.com</a>. Todas las jornadas, a las 2:00 p. m. (hora de RD).</p>')
        h.append("</div>")

    # líderes
    h.append('<div class="pam-sec"><div class="pam-h2">Líderes</div>')
    for jo in reversed(d["jornadas"]):
        m = jo.get("mvp")
        if m:
            h.append(f'<div class="pam-mvp">{_img(d, m["equipo"], 64)}<div><div class="tag">MVP de la jornada {jo["n"]}</div>'
                     f'<div class="n">{E(m["nick"])}</div><p>{E(m["motivo"])}</p></div></div>')
            break
    rk = sorted(((x["pts"], x["g"], nick) for nick, x in jug.items() if x["pts"] > 0), key=lambda r: (-r[0], -r[1], r[2].lower()))
    if rk:
        top = rk[0][0]
        h.append('<div style="margin:0 0 14px"><div style="font-weight:800;margin:0 0 4px">Puntos aportados por jugador</div>')
        for pts, g, nick in rk[:8]:
            k = equipo_de.get(nick)
            h.append(f'<div class="pam-bar"><span class="who">{_img(d, k, 22) if k else ""}{E(nick)}</span>'
                     f'<span class="track"><span class="fill" style="display:block;width:{int(100 * pts / top)}%"></span></span>'
                     f'<span class="v">{pts}</span></div>')
        h.append("</div>")
    enc = [e for jo in d["jornadas"] for s in jo["series"] for e in s["encuentros"]]
    partidas = sum(sum(int(x) for x in e["marcador"].split("-")) for e in enc if e.get("marcador"))
    rem = sum(1 for e in enc if e.get("remontada"))
    uso = {}
    for e in enc:
        for l in "ab":
            pj = e.get("p" + l)
            if pj:
                u = uso.setdefault(pj, [0, 0]); u[0 if e["gana"] == l else 1] += 1
    topc = max(uso.items(), key=lambda kv: (sum(kv[1]), kv[1][0])) if uso else None
    tiles = [(len(enc), "encuentros"), (partidas, "partidas"), (rem, "remontadas"), (len(uso), "personajes distintos")]
    h.append('<div class="pam-grid c4">' + "".join(f'<div class="pam-stat"><b>{v}</b><span>{l}</span></div>' for v, l in tiles) + "</div>")
    if topc:
        h.append(f'<p class="pam-nota" style="margin:10px 0 0">Personaje más usado: <strong>{E(topc[0])}</strong> '
                 f'({sum(topc[1])} veces, {topc[1][0]}-{topc[1][1]}). Remontada: encuentro que ganó quien perdió la primera partida.</p>')
    h.append("</div>")

    # resultados
    links = d.get("articulo_jornada", {})
    h.append('<div class="pam-sec"><div class="pam-h2">Resultados</div>')
    for jo in reversed(d["jornadas"]):
        h.append(f'<div style="font-weight:800;color:var(--mu);margin:0 0 10px">JORNADA {jo["n"]} · {_fecha(jo["fecha"]).upper()}</div>')
        for s in jo["series"]:
            pa = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "a")
            pb = sum(e["pts"] for e in s["encuentros"] if e["gana"] == "b")
            wa, wb = ("w", "") if pa > pb else ("", "w")
            h.append(f'<div class="pam-serie"><div class="pam-marc"><span class="eq">{_img(d, s["a"], 36)}{E(_n(d, s["a"]))}</span>'
                     f'<span class="sc"><span class="{wa}">{pa}</span> - <span class="{wb}">{pb}</span></span>'
                     f'<span class="eq der">{E(_n(d, s["b"]))}{_img(d, s["b"], 36)}</span></div><ul class="pam-enc">')
            for e in s["encuentros"]:
                g = e[e["gana"]]; p_ = e["b" if e["gana"] == "a" else "a"]
                m = e.get("marcador") or ""
                if m and e["gana"] == "b":
                    m = "-".join(reversed(m.split("-")))
                badge = '<span class="pam-badge">REMONTADA</span>' if e.get("remontada") else ""
                h.append(f'<li><span><strong>{E(g)}</strong> venció a {E(p_)}{badge}</span><span class="r">{m} · {e["pts"]} pts</span></li>')
            h.append("</ul></div>")
        btns = []
        if links.get(str(jo["n"])):
            btns.append(f'<a class="pam-btn" href="{links[str(jo["n"])]}">Leer la crónica</a>')
        if jo.get("video"):
            btns.append(f'<a class="pam-btn or" href="{jo["video"]}">▶ Ver la transmisión</a>')
        if btns:
            h.append('<div class="pam-links">' + "".join(btns) + "</div>")
    h.append("</div>")

    # equipos
    h.append('<div class="pam-sec"><div class="pam-h2">Los equipos</div><div class="pam-grid c4">')
    for k in tabla:
        e = d["equipos"][k]
        origen = f" · {E(e['origen'])}" if e.get("origen") else ""
        h.append(f'<div class="pam-team">{_img(d, k, 72)}<div class="n">{E(e["nombre"])}</div>'
                 f'<div class="c">Capitán: {E(e["capitan"])}{origen}</div>'
                 f'<div class="pl">{", ".join(E(j["nick"]) for j in e["jugadores"])}</div>'
                 f'<a class="pam-btn" href="{e.get("perfil", "#")}">Ver perfil y números</a></div>')
    h.append("</div></div>")

    # formato y cierre
    h.append(f'<div class="pam-sec"><div class="pam-h2">Formato</div><p class="pam-nota">{E(d["formato"])}</p>')
    if d.get("seccion_url"):
        h.append(f'<div class="pam-links"><a class="pam-btn" href="{d["seccion_url"]}">Todas las noticias de Patria al Mando</a>'
                 '<a class="pam-btn or" href="https://www.instagram.com/npclatino/">Momentos en @npclatino</a>'
                 + (f'<a class="pam-btn" href="{d["sitio_oficial"]}">Sitio oficial de la liga</a>' if d.get("sitio_oficial") else "") + '</div>')
    h.append(f'<p class="pam-nota" style="margin-top:14px">Actualizado tras la jornada {ultima["n"]} ({_fecha(ultima["fecha"])}).</p></div>')
    h.append("</div>")
    cuerpo = "<!-- wp:html -->\n" + _externos("\n".join(h)) + "\n<!-- /wp:html -->"
    titulo = "Patria al Mando: tabla y resultados"
    seo = "Patria al Mando: tabla, resultados y calendario de la Liga Dominicana de Street Fighter 6"
    desc = (f"Sigue Patria al Mando, la {d['subtitulo']}: tabla de posiciones, resultados de cada jornada, "
            "próximos duelos, MVP y dónde verla.")
    return {"titulo": titulo, "seo": seo, "slug": "patria-al-mando", "html": cuerpo, "metadesc": desc[:155],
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
        if not pid:  # misma protección contra duplicados para los perfiles
            r0 = wp._web.get(f"{wp.SITIO}/wp-json/wp/v2/posts", params={"slug": p["slug"], "status": "publish,draft,private",
                                                                      "context": "edit", "_fields": "id"}, headers=wp._auth(), timeout=60)
            if r0.ok and r0.json():
                pid = r0.json()[0]["id"]
        datos = {"title": p["titulo"], "content": p["html"], "excerpt": p["extracto"],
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
    if not reg.get("hub"):  # evita duplicados si otra corrida ya la creó y no alcanzó a guardar el estado
        r0 = wp._web.get(f"{wp.SITIO}/wp-json/wp/v2/pages", params={"slug": hp["slug"], "status": "publish,draft,private",
                                                                  "context": "edit", "_fields": "id"}, headers=wp._auth(), timeout=60)
        if r0.ok and r0.json():
            reg["hub"] = r0.json()[0]["id"]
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
