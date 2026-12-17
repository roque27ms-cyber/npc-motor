# WEC26 · Manual de los agentes de cobertura de RD (Mobile Legends)

Copia operativa del esquema del proyecto de Claude «Esports y videojuegos» (claude/wec26-esquema-cobertura.md).
NPC va con RD: tono de hinchada dominicana, sin faltar a los datos. Todo en español.

## Fuentes (en este orden)
1. IESF.GG, API pública oficial (resultados, calendario, plantillas): 
   `curl -s https://iesf.gg/api/public/event/sub/match/event/optimized/288` (lista) y
   `curl -s https://iesf.gg/api/public/event/sub/match/<id>` (un partido). Horas en UTC; RD = UTC−4.
   RD es el equipo con `team.country == "DO"`. RD vs Turquía (eliminación) = partido 4459. `meta.teamScore` y `meta.teamResult` por equipo.
2. Transmisión oficial: YouTube @iesf_official (VOD del día: «MLBB MEN | GROUP STAGE | WEC26 BANTEN | DAY 3», etc.;
   búscalo con `yt-dlp --flat-playlist --print "%(id)s | %(title)s" "ytsearch10:MLBB MEN WEC26 BANTEN DAY 3"`) y Twitch iesf_mlbb.
   Héroes, MVP y duración se verifican EN PANTALLA (fotogramas con ffmpeg y la herramienta Read). Lo que no se vea claro, no se publica.
3. Programa: https://wec.iesf.org/editions/wec-2026/programme · Ficha de RD: https://wec.iesf.org/es/editions/wec-2026/teams/DOM
4. Liquipedia solo para historial (no para estadísticas del evento).

## Calendario de RD (hora RD)
- Jue 17, 5:00 a. m.: RD vs Turquía (eliminación). Jue 17, 7:00 a. m.: decisivo (ganador RD-TUR vs perdedor MAS-MYA).
- Sáb 19: semifinales 5:00 y 7:00 a. m. Dom 20: tercer lugar 2:00 a. m., gran final 4:00 a. m.

## Herramientas del repo
- Piezas de Instagram: `borradores/wec26_piezas.py`
  - `feed_resultado(rd_pts, rival_pts, rival_cod, ["línea naranja"], ["línea blanca 1", "línea blanca 2"], "RD 2-1 TUR", "TEXTO · SUBTEXTO")` → feed 1080×1350.
    Códigos de bandera: TR, MY, MM, ID, EG, KH, NP (se bajan solos de wec.iesf.org).
  - `feed_fecha([...], [...], "Jueves 17 dic", "7:00 AM", rival="MY")` → previa con fecha protagonista.
  - `historia(pieza, "RÓTULO", "línea 1", "línea 2")` → historia 1080×1920.
- Reels: `python3 borradores/wec26_reel.py CLIP.mp4 "PÍLDORA" "LÍNEA NARANJA" "LÍNEA BLANCA" salida.mp4`
  (formato Patria: video grande al centro; 15–40 s). Para recortar del VOD: `yt-dlp --download-sections "*INICIO-FIN" -f "bv*[height<=1080][ext=mp4]+ba/b[height<=1080]" --merge-output-format mp4 URL`
  o el flujo de GitHub «clip» (modo recortar). Antes de componer, mira 3–4 fotogramas del recorte para confirmar que es la jugada.
- Datos de la web: `datos/wec26.json` → `partidas["<id>"] = {"resumen", "juegos": [{"n", "gana", "duracion", "mvp", "heroes_rd": [...], "heroes_por_jugador": {"junn": [...], ...}}], "video"}` y `lectura`.
  El motor (`motor/wec26.py`) rehace solo el artículo actualizable y los 6 perfiles. No los edites a mano en WordPress.
- Notas web: `estado/encargos/<id>.json` + `estado/manual/<id>.json` (copia el formato de `wec26rdtur`; `"instagram": false`
  porque Instagram va aparte; `categorias_extra: ["escena-latina"]`; enlaza el artículo
  https://npclatino.com/seleccion-dominicana-mobile-legends-mundial-iesf-wec26/ y los perfiles).
- Instagram: `estado/ig_directo/<id>.json` = {"tipo": "feed"|"historia"|"reel"|"carrusel", "imagen" o "video" o "imagenes": URL(s)
  raw.githubusercontent.com/roque27ms-cyber/npc-motor/main/fotos/... (o reels/...), "caption", "colaboradores": ["fdde.do"],
  "hora": "AAAA-MM-DD HH:MM" (hora RD)}. El motor publica cada 15 min. Para que salga ya, lanza el motor:
  `gh api -X POST repos/roque27ms-cyber/npc-motor/actions/workflows/motor.yml/dispatches -f ref=main`

## Fotos disponibles
- `fotos/wec26/seleccion-escenario-original.jpg`: foto real de la selección (los 5 jugadores) en el escenario del WEC26 en Banten, con la camiseta oficial (foto de la FDDE: dar crédito «Foto: FDDE» en la web y en el caption). Es la destacada del artículo actualizable; sirve para posts de resultado o de cierre. No inventes quién es quién en ella.
- Recortes de cada jugador (ficha oficial): `borradores/wec26_piezas.recorte(clave)`.

## Reglas
- Colaborador: @fdde.do. Jugadores: sin cuentas validadas → no se etiquetan ni se mencionan con @.
- Portadas: la selección completa (alineación). Máximo 5 hashtags: #NPCLatino #MobileLegends #MLBB #EsportsRD #WEC26.
- Captions que cuenten la noticia (600–1100 caracteres), terminan invitando a la web cuando hay nota.
- Doble revisión: marcador contra IESF.GG y pantalla; mira cada imagen con Read antes de programarla.
- Escalonar: resultado de inmediato (feed + historia); crónica web ~1 h después; reels separados ≥ 2 h; no publicar seguido.
- Si RD perdió: reconocimiento y orgullo, sin drama. Si ganó: celebración.
- Commit y push con `git pull --rebase` (hasta 3 intentos). No toques otras partes del motor.
- Al terminar: agrega una línea a «Bitácora» abajo (qué salió, a qué hora) y manda un resumen corto a Roque (SendUserMessage y PushNotification).

## Bitácora
- 16 dic: previa lista (feed + historia mié 6:30 p. m.; «EN VIVO» jue 4:50 a. m.).
- 16 dic, 1:20 a. m.: PUBLICADOS en la web (filtros de Yoast OK): artículo actualizable https://npclatino.com/noticias/esports/2026/seleccion-dominicana-mundial-de-mobile-legends-wec26/ ,
  6 perfiles (…/2026/capitan-junn-, jugador-desz-, jugador-instnct-, jugador-panini-, jugador-ricky-, entrenador-loyal-seleccion-dominicana-mobile-legends/)
  y la previa https://npclatino.com/noticias/esports/2026/rd-vs-turquia-mobile-legends-mundial-iesf/ . Toda nota nueva de la cobertura pasa redactor.revisar_yoast_todo sin fallas antes de subirse.
- 17 dic, 7:15 a. m.: Turquía 2-0 RD (IESF.GG, partido 4459, PLAYED a las 7:14 a. m.): RD eliminada. Salieron feed + historia de resultado («Orgullo dominicano · RD se despide», hora 07:15, motor lanzado). Crónica web wec26cronica4459 a la Bandeja (Yoast OK). datos/wec26.json → partidas["4459"] solo con marcador oficial y video UPW-2dYLktM; héroes/MVP/duración SIN verificar (el directo seguía en vivo y YouTube bloqueó la descarga desde la nube): pendiente para la corrida de las 12:10 p. m. Sin previa del decisivo (RD no juega).
- 17 dic, 8:55 a. m.: revisión post-eliminación. IESF.GG confirma partido 4459 PLAYED, Turquía 2-0 RD (RD fuera; no hubo decisivo para RD). Verificado: feed de resultado publicado (https://www.instagram.com/p/DhDDkXXF6Xg/) e historia publicada (07:15); crónica wec26cronica4459 en la Bandeja desde las 7:31 a. m. (Yoast sin avisos). Nada faltaba; no se publicó nada nuevo. Sigue pendiente para las 12:10 p. m.: héroes/MVP/duración de la 4459.
- 17 dic, 12:25 p. m.: corrida de reels + carrusel del día. RD jugó solo la 4459 (Turquía 2-0, IESF.GG; Malasia 2-0 Turquía en la 4461 → MYA y MAS a semis). REELS: ninguno. YouTube pide «confirmar que no eres un bot» tanto desde la nube como desde el flujo «clip» de GitHub (6 sondas a UPW-2dYLktM fallaron, nada se guardó); Twitch iesf_mlbb no tiene VOD; CutPro sin saldo y el modo automático bloqueó registrar el video. Héroes/MVP/duración de la 4459 siguen SIN verificar (datos/wec26.json sin tocar). CARRUSEL programado: estado/ig_directo/wec26-04-carrusel-dia17.json, 4 láminas fotos/wec26-dia17-1..4.jpg (portada con la alineación, marcador por partida, camino de RD 0-2 MAS / 0-2 TUR = 0-4 en partidas, pregunta), hoy 7:30 p. m., colaborador fdde.do; script borradores/wec26_carrusel_dia.py. Para reels hace falta un clip del VOD subido a mano o cookies de YouTube en el flujo «clip».
- 17 dic, 3:30 p. m.: COBERTURA CERRADA por pedido de Roque («ya no hay que publicar más de la WEC26»). Se quitó de la cola el carrusel de las 7:30 p. m. (estado/ig_directo/wec26-04-carrusel-dia17.json; las láminas quedan en fotos/ por si acaso) y se desactivaron las tareas «WEC26 · Semifinal» (19 dic) y «WEC26 · Cierre del Mundial de RD» (20 dic). No programar nada más de la WEC26.
