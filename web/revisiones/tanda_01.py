# Genera web/revisiones/tanda_01.json (revisiones propuestas por Claude, 5 dic 2026). Se corre a mano, no en la web.
import json, os

P = lambda t: f"<!-- wp:paragraph -->\n<p>{t}</p>\n<!-- /wp:paragraph -->"
H = lambda t: f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{t}</h2>\n<!-- /wp:heading -->'
H3 = lambda t: f'<!-- wp:heading {{"level":3}} -->\n<h3 class="wp-block-heading">{t}</h3>\n<!-- /wp:heading -->'
UL = lambda items: "<!-- wp:list -->\n<ul class=\"wp-block-list\">" + "".join(
    f"<!-- wp:list-item -->\n<li>{i}</li>\n<!-- /wp:list-item -->" for i in items) + "</ul>\n<!-- /wp:list -->"
J = lambda *b: "\n\n".join(b)
FIG = lambda n: f"<!--FIG:{n}-->"          # figura n (1, 2…) de la nota original
L = lambda pref, txt: f'<a href="{{{{LINK:{pref}}}}}">{txt}</a>'   # enlace interno: el motor pone la URL real

rev = []  # aprobadas por Roque el 5 dic 2026 (todas)

# 1) Premios Evo 2026
rev.append({
    "id": 20201, "tipo": "reescribir",
    "cambio": "La nota era una lista pegada en un solo bloque (161 palabras). Se ordena en secciones, se añade contexto (fecha, sede, 20 categorías votadas por la comunidad, Salón de la Fama) y el ángulo de MenaRD nominado a Jugador del Año.",
    "titulo": "Evo Awards 2026: todos los ganadores y MenaRD entre los nominados a Jugador del Año",
    "seo_titulo": "Evo Awards 2026: lista completa de ganadores %%sep%% %%sitename%%",
    "seo_meta": "Todos los ganadores de los Evo Awards 2026: Arslan Ash Jugador del Año, Blaz como promesa y MenaRD entre los nominados. Lista completa por categoría.",
    "seo_frase": "ganadores Evo Awards 2026",
    "cuerpo": J(
        P("La comunidad de juegos de pelea ya tiene a sus premiados. Los <strong>Evo Awards 2026</strong>, la segunda edición de la gala de Evo, se celebraron el <strong>28 de marzo en Los Ángeles</strong> y repartieron <strong>20 premios votados por la comunidad</strong>. El gran ganador de la noche fue <strong>Arslan Ash</strong>, elegido Jugador del Año, en una categoría donde también competía nuestro <strong>MenaRD</strong>."),
        FIG(1),
        H("Los premios principales"),
        UL(["<strong>Jugador del Año:</strong> Arslan Ash. Nominados: Xiao Hai, Blaz, Go1 y MenaRD.",
            "<strong>El próximo en la lista (They’ve Got Next):</strong> Blaz.",
            "<strong>Partido del Año:</strong> Xiao Hai vs. LauYagami (The King of Fighters XV).",
            "<strong>Momento del Año:</strong> el «crashout» de KojiKOG.",
            "<strong>Regreso del Año:</strong> Mister Crimson vs. Blaz en Evo France.",
            "<strong>Comentarista del Año:</strong> Tasty Steve."]),
        H("Juegos, personajes y comunidad"),
        UL(["<strong>Mejor lanzamiento de juego:</strong> Fatal Fury: City of the Wolves.",
            "<strong>Mejor personaje:</strong> Mai Shiranui.",
            "<strong>Mejor combo:</strong> el Sagat de Blaz contra la Mai de Xiao Hai.",
            "<strong>Mejor enfrentamiento:</strong> Punk contra Xiao Hai en la Esports World Cup.",
            "<strong>Mejor local:</strong> River City Rushdown.",
            "<strong>Mejor serie online:</strong> Tampa Never Sleeps.",
            "<strong>Mejor creador de contenido:</strong> Rooflemonger.",
            "<strong>Mejor artista:</strong> Hungry Clicker.",
            "<strong>Mejor momento de comentarios:</strong> Rynge en la Capcom Cup 11.",
            "<strong>Mejor meme:</strong> el «crashout» de KojiKOG.",
            "<strong>Mejor cosplay:</strong> Juri de Sharkparty.",
            "<strong>Mejor controlador personalizado:</strong> Red Boy (Bard Box).",
            "<strong>Mejor producto:</strong> Brook Wingman Converter.",
            "<strong>Mejor vestido:</strong> Ryan Hart."]),
        H("Salón de la Fama de Evo"),
        P("Durante la ceremonia entraron al Salón de la Fama tres nombres históricos de la escena: <strong>Ryan Hart</strong>, <strong>Mike Watson</strong> y <strong>Shinya Onuki</strong>."),
        H("MenaRD, entre los mejores del mundo"),
        P("Que MenaRD aparezca entre los cinco nominados a Jugador del Año confirma dónde está el dominicano: en la élite mundial de Street Fighter 6. Meses después lo demostró otra vez en la cancha, " + L("menard-evo-las-vegas-2026", "celebrando en Evo Las Vegas 2026") + ". Si quieres seguir su carrera, aquí tienes " + L("menard-conquista-topanga-championship-7", "su título en el Topanga Championship 7") + "."),
    ),
})

# 2) GTA 6: Jason y Lucía cambian físicamente
rev.append({
    "id": 21893, "tipo": "editar",
    "cambio": "La sección «¿Cuándo sale GTA 6?» seguía hablando del lanzamiento como futuro y de una presentación del 27 de agosto. Se actualiza: GTA 6 salió el 19 de noviembre de 2026 en PS5 y Xbox Series X|S. Se añade enlace a la nota principal de GTA 6.",
    "seo_meta": "En GTA 6, Jason y Lucía cambian su físico según la comida, el ejercicio y el sueño, como CJ en San Andreas. Así funciona en el juego ya disponible.",
    "ops": [{"reemplazar": ["¿Cuándo sale GTA 6?</h2>", "GTA 6 ya está disponible</h2>"]},
            {"reemplazar": ["<p><em>Grand Theft Auto VI</em> tiene previsto su lanzamiento para el <strong>19 de noviembre de 2026</strong> en <strong>PlayStation 5 y Xbox Series X|S</strong>. Rockstar todavía no ha anunciado una versión para PC.</p>",
                            "<p><em>Grand Theft Auto VI</em> salió el <strong>19 de noviembre de 2026</strong> en <strong>PlayStation 5 y Xbox Series X|S</strong>. Por ahora no hay versión para PC anunciada. Todo lo que sabemos del juego, del precio al soundtrack, está en " + L("gta-6-destapa-su-soundtrack", "nuestra nota principal de GTA 6") + ".</p>"]},
            {"quitar_parrafo_con": "presentación extendida para el 27 de agosto"}],
})

# 3) Animal Crossing 3.0
rev.append({
    "id": 12639, "tipo": "reescribir",
    "cambio": "El texto no tenía datos concretos (todo genérico). Se reescribe con lo confirmado por Nintendo: fechas, precios de la Switch 2 Edition y del paquete de mejora, novedades de la 3.0 y de Switch 2.",
    "titulo": "Animal Crossing: New Horizons 3.0 y Switch 2 Edition: fecha, precio y todas las novedades",
    "seo_titulo": "Animal Crossing 3.0 y Switch 2 Edition: fecha, precio y novedades %%sep%% %%sitename%%",
    "seo_meta": "La actualización 3.0 de Animal Crossing: New Horizons es gratis y salió el 14 de enero de 2026. Te contamos qué trae y cuánto cuesta la Switch 2 Edition.",
    "seo_frase": "actualización 3.0 Animal Crossing",
    "cuerpo": J(
        P("Después de años sin contenido nuevo, <em>Animal Crossing: New Horizons</em> volvió con todo: la <strong>actualización 3.0</strong>, gratis para todos, y la <strong>Nintendo Switch 2 Edition</strong>, que aprovecha la nueva consola. Aquí tienes las fechas, los precios y lo que trae cada una."),
        FIG(1),
        H("¿Cuándo salió la actualización 3.0?"),
        P("Nintendo la había anunciado para el 15 de enero de 2026, pero la <strong>3.0 llegó un día antes, el 14 de enero</strong>. La <strong>Switch 2 Edition</strong> salió el <strong>15 de enero de 2026</strong>, en digital y en físico."),
        H("¿Cuánto cuesta?"),
        UL(["<strong>Actualización 3.0:</strong> gratis en Nintendo Switch y Nintendo Switch 2.",
            "<strong>Paquete de mejora a Switch 2 Edition</strong> (si ya tienes el juego): 4.99 dólares.",
            "<strong>Switch 2 Edition completa</strong> (si no lo tienes): 64.99 dólares."]),
        P("Tu isla, tus vecinos y tu progreso se mantienen al pasar a la versión de Switch 2."),
        FIG(2),
        H("Novedades de la actualización 3.0"),
        UL(["<strong>Hotel Resort:</strong> un destino nuevo en el juego.",
            "<strong>Más espacio de almacenamiento</strong> en la casa.",
            "<strong>Vuelve Resetti</strong>.",
            "<strong>Mejoras al fabricar y cocinar</strong>, una de las peticiones más repetidas de la comunidad.",
            "<strong>Colaboraciones</strong> con objetos nuevos."]),
        FIG(3),
        H("Qué cambia en Nintendo Switch 2"),
        UL(["<strong>Resolución 4K</strong> en modo TV.",
            "<strong>Controles con ratón</strong> usando los Joy-Con 2.",
            "<strong>Megáfono</strong> dentro del juego que usa el micrófono de la consola para llamar a tus vecinos.",
            "<strong>Juego en línea de hasta 12 personas</strong>.",
            "Compatibilidad con <strong>CameraPlay</strong>."]),
        FIG(4),
        P("Toda la información oficial está en la <a href=\"https://animalcrossing.nintendo.com/new-horizons/es/update-3-0/\">página de la actualización 3.0 de Nintendo</a>. Si eres más de " + L("nintendo-2", "Nintendo") + ", tenemos todo lo nuevo en nuestra sección."),
    ),
})

# 4) Cronus Zen
rev.append({
    "id": 3552, "tipo": "reescribir",
    "cambio": "Nota de enero 2024 con errores de escritura y redacción en primera persona. Se reescribe como explicación permanente: qué es el Cronus Zen, qué hizo PS5 en 2024 y por qué usarlo puede costarte la cuenta.",
    "titulo": "Cronus Zen en PS5: qué es, por qué Sony lo bloqueó y qué riesgos tiene usarlo",
    "seo_titulo": "Cronus Zen en PS5: qué es y por qué Sony lo bloqueó %%sep%% %%sitename%%",
    "seo_meta": "El Cronus Zen permite trucos como quitar el retroceso. PS5 lo bloqueó con la versión 24.01-08.60.00. Te explicamos qué es y por qué te pueden banear.",
    "seo_frase": "Cronus Zen PS5",
    "cuerpo": J(
        P("En enero de 2024, Sony le cerró la puerta a uno de los aparatos más usados para hacer trampa en consola. La actualización <strong>24.01-08.60.00 de PS5</strong> dejó de reconocer el <strong>Cronus Zen</strong>, y la propia Cronus avisó en su web que el dispositivo ya no conectaba con la consola actualizada."),
        FIG(1),
        H("¿Qué es el Cronus Zen?"),
        P("Es un adaptador que se conecta entre el mando y la consola. La consola cree que está recibiendo un mando oficial, pero el Zen puede modificar lo que envía. Así permite usar <strong>teclado y ratón</strong> en consola, cambiar botones y, sobre todo, cargar <strong>scripts</strong>."),
        H("Por qué se considera trampa"),
        P("Los scripts son el problema. Con ellos el Cronus Zen puede <strong>anular el retroceso de las armas</strong>, disparar más rápido con armas semiautomáticas o ejecutar combos sin fallo. En shooters como Call of Duty o en la Zona Oscura de The Division da una ventaja que los demás jugadores no tienen."),
        H("Qué hizo Sony y qué hicieron otros"),
        UL(["<strong>PS5 (enero 2024):</strong> la versión 24.01-08.60.00 bloqueó la conexión del Cronus Zen.",
            "<strong>Xbox:</strong> a finales de 2023 también se informó de medidas contra este tipo de accesorios no autorizados.",
            "<strong>Activision:</strong> en Call of Duty detecta estos dispositivos y castiga a quien los usa.",
            "<strong>Epic Games:</strong> prohíbe el Cronus Zen, el Cronus Max y el Strike Pack en Fortnite."]),
        H("¿Se puede seguir usando?"),
        P("Tras el bloqueo, Cronus pidió a sus usuarios no actualizar la consola y luego ha ido publicando formas de recuperar la conexión. Pero el riesgo no es técnico, es tu cuenta: los juegos que lo detectan pueden <strong>suspenderte o banearte</strong>, y cada actualización de la consola puede volver a cortarlo."),
        P("La línea es clara: adaptar el mando para jugar mejor o por accesibilidad está bien; usar scripts para ganar con ventaja es hacer trampa. Y la comunidad competitiva, de Call of Duty a los juegos de pelea, cada vez lo tolera menos."),
    ),
})

# 5) Mario Day
rev.append({
    "id": 12956, "tipo": "reescribir",
    "cambio": "La nota tenía dos párrafos que eran instrucciones del redactor (sobre Yoast y «la nota base que estás cubriendo») publicados por error. Se limpian, se quitan las menciones a otros medios y se añade qué es el Mario Day y cuándo vuelve (10 de marzo de 2027).",
    "titulo": "Mario Day: qué es el MAR10 Day y las ofertas de Nintendo en juegos de Mario",
    "seo_titulo": "Mario Day (MAR10 Day): ofertas de Nintendo en juegos de Mario %%sep%% %%sitename%%",
    "seo_meta": "El Mario Day se celebra cada 10 de marzo. Repasamos las ofertas de Nintendo en juegos de Mario para Switch y Switch 2 y cuándo vuelve el MAR10 Day.",
    "seo_frase": "Mario Day ofertas",
    "cuerpo": J(
        P("Cada <strong>10 de marzo</strong> Nintendo celebra el <strong>MAR10 Day</strong>, o Mario Day: la fecha escrita en inglés, «Mar 10», se parece al nombre de Mario. La compañía la aprovecha para anuncios, actividades y, sobre todo, <strong>ofertas en juegos de Mario</strong>."),
        FIG(1),
        H("Ofertas del Mario Day 2026"),
        P("En 2026 las promociones arrancaron el <strong>8 de marzo</strong>. En Estados Unidos hubo ofertas en tiendas físicas del 8 al 15 de marzo, y la eShop y My Nintendo Store mantuvieron descuentos en juegos seleccionados hasta el <strong>15 de marzo</strong>."),
        H3("Juegos a 29.99 dólares"),
        UL(["Mario &amp; Luigi: Brothership", "Paper Mario: The Thousand-Year Door", "Mario vs. Donkey Kong"]),
        H3("Juegos a 39.99 dólares"),
        UL(["Super Mario 3D World + Bowser’s Fury", "Super Mario Odyssey", "Luigi’s Mansion 3", "Super Mario Party Jamboree"]),
        H3("La primera oferta para Nintendo Switch 2"),
        P("<strong>Super Mario Party Jamboree – Nintendo Switch 2 Edition + Jamboree TV</strong> quedó a <strong>59.99 dólares</strong>, el primer juego de Nintendo para Switch 2 en entrar en una promoción del Mario Day. La eShop también rebajó títulos como Super Mario Maker 2."),
        FIG(2),
        H("¿Cuándo es el próximo Mario Day?"),
        P("El próximo MAR10 Day es el <strong>10 de marzo de 2027</strong>. Las ofertas suelen anunciarse unos días antes en las redes de Nintendo, como hizo <a href=\"https://x.com/NintendoES/status/2029559414651224531\">Nintendo España</a> en 2026. Mientras tanto, tienes todo lo nuevo de " + L("nintendo-2", "Nintendo") + " en nuestra sección."),
    ),
})

# 6) Pokopia: Jirachi
rev.append({
    "id": 21209, "tipo": "editar",
    "cambio": "El evento terminó el 8 de julio de 2026 y la nota seguía como si estuviera activo. Se añade aviso arriba y se quita la mención a un canal de YouTube (solo citamos fuentes oficiales).",
    "seo_meta": "Guía del evento Wish Upon a Jirachi de Pokémon Pokopia (23 de junio al 8 de julio de 2026): cómo conseguir a Jirachi, las Notas de Deseo y su hábitat.",
    "ops": [{"agregar_al_inicio": P("<strong>Aviso:</strong> el evento «Wish Upon a Jirachi» terminó el <strong>8 de julio de 2026</strong>. Dejamos la guía completa por si Nintendo lo repite o ya lo jugaste y quieres revisar los objetos y recompensas.")},
            {"quitar_parrafo_con": "El canal de YouTube Poképedia"},
            {"reemplazar": ["que estará activo desde el 23 de junio", "que estuvo activo desde el 23 de junio"]}],
})

# 7) Restos de conversación con la IA publicados por error (esperan aprobación como las demás)
for i, frase in [(22153, "Con esta versión deberías reducir"), (22040, "Con esta versión prácticamente todas las oraciones"),
                 (21908, "[ENLACE EXTERNO:"), (21908, "[ENLACE INTERNO:"), (21786, "Frase clave objetivo:"),
                 (21388, "Esta versión tiene 6 oraciones")]:
    r = next((x for x in rev if x["id"] == i), None)
    if not r:
        r = {"id": i, "tipo": "limpiar",
             "cambio": "Quitar un párrafo que era una nota para el editor (Yoast, frase clave o enlace por colocar) publicado por error.", "ops": []}
        rev.append(r)
    r["ops"].append({"quitar_parrafo_con": frase})

for r in rev:
    r["aprobada"] = True

json.dump(rev, open(os.path.join(os.path.dirname(__file__), "tanda_01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(rev), "revisiones")
