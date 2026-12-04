# Auditoría general de NPC Latino (30 nov 2026)

Resumen de la auditoría hecha con Claude. La lee el agente editor antes de elegir noticias y sirve de base para el trabajo de diseño y experiencia de usuario de npclatino.com.

## Las 5 prioridades
1. Seguridad y velocidad de la web: actualizar los 18 plugins, quitar los que sobran y aligerar la portada (250 archivos al cargar).
2. Ritmo diario: 10 publicaciones al día con el motor y la Mesa NPC, sin huecos como el de octubre (42 días sin publicar).
3. Identidad de nicho: más esports, juegos de pelea y escena latina; menos noticia genérica que publican cien medios.
4. SEO de estructura: 705 notas huérfanas (sin enlaces internos), cero contenido pilar y categorías duplicadas.
5. Redes ordenadas: recuperar la página de Facebook, confirmar TikTok y X, e Instagram automático.

## Lo que importa para elegir noticias (agente editor)
- La web promete esports y escena de RD, pero publica sobre todo noticia general (Noticias 523, Videojuegos 359, Esports 156).
- La mayoría de lo publicado es lo mismo que cubren IGN o Vandal (GTA 6, Pokémon GO, Fortnite). Lo propio (MenaRD, Noah The Prodigy, torneos y escena latina) es una parte pequeña.
- Regla: cada día, al menos 3 de las 10 publicaciones deben ser de la escena latina o de esports. Una vez por semana, una entrevista u opinión (Roque).
- Lo que trae gente desde Google son las guías y lo útil (port de Smash 64 para Android 144 clics; guías de Indiana Jones 160+; Blue Prince 37). Las noticias generales casi no reciben clics.
- Por eso: priorizar noticias propias y de nicho, y las que permiten un ángulo útil (fechas, horarios, cómo jugar, qué cambia para el jugador). Evitar la noticia genérica que ya publicaron cien medios, salvo anuncios oficiales grandes.
- Contenido pilar pendiente: Street Fighter 6, Smash, Tekken 8, esports en RD y MenaRD. Las notas de esos temas deben enlazar entre sí.

## Web: SEO y estructura
- Yoast: 591 bien, 221 OK, 0 por mejorar, 346 sin analizar.
- 705 de 1,166 notas sin enlaces internos. Cero cornerstone.
- Categorías: «Industria de videojuegos» y «Xbox» vacías; «La industria» duplica el tema; 81 notas sin categoría.
- Portada sin H1; la descripción habla solo de esports en RD.
- Site Kit instalado sin conectar; MonsterInsights duplica la función.
- Search Console (3 meses): 764 clics, 35,100 impresiones, CTR 2.2 %, posición media 10.1. 723 páginas indexadas, 1,780 fuera (691 rastreadas sin indexar, 620 con redirección, 283 404, 149 noindex, 18 duplicadas, 15 canónica alternativa).
- Analytics (28 días): 885 visitantes, −60 %; 78 % directo, 81 % computadora, 34 % Singapur y 15 % China (bots). Poco público latino real.

## Web: velocidad, técnica y seguridad
- Portada: 250 archivos (120 scripts, ~90 estilos, 24 imágenes), ~408 KB, TTFB 1.2 s, LCP 3.6 s (meta ≤ 2.5 s).
- Externos: Google Tag Manager, AdSense, Google Fonts, Gravatar, widget de cstmapp.
- Peso: Elementor + Elementor Pro + Ultimate Addons + tema Newzin con Redux + The Post Grid + Classic Editor.
- 48 plugins, 18 con actualización pendiente (Wordfence, Elementor, Yoast, Contact Form 7, Duplicator).
- Riesgos: WP File Manager activo (quitar), Duplicator activo (activar solo al usarlo), plugins sin actualizar.
- Recomendación: copia de seguridad, actualizar plugins, quitar WP File Manager, EmbedPress, Ad Inserter, MonsterInsights y Show IDs, caché y CDN con Cloudflare, anuncios después del contenido.

## Redes
- Instagram @npclatino: 11,300 seguidores, 2,788 publicaciones. 10 posts al día en 3 bloques; Reels del documental y torneos.
- Facebook NPC Latino: 48 seguidores, correo npclatinord@gmail.com; recuperar acceso.
- TikTok @npclatino: 52 seguidores, nombre «Bautista»; confirmar si es de NPC.
- X @npclatino: confirmar acceso.
- YouTube caribeñogamer: 14,000 suscriptores; definir si es de NPC o aliado.

## Plan de acción
Primera semana: copia y actualizar plugins; quitar plugins sobrantes; conectar Site Kit; Instagram profesional; recuperar Facebook; confirmar TikTok, X y caribeñogamer; agentes editor y verificador; 10 publicaciones diarias.
Primer mes: Instagram automático; página «link en la bio»; ordenar categorías; caché y CDN de Cloudflare (LCP < 2.5 s); analizar las 346 notas sin SEO; analista semanal con Instagram y Search Console.
Tres meses: 5 guías pilar; enlazar las 705 huérfanas; una entrevista u opinión semanal; Reels y TikTok de torneos; replicar en Facebook y X.
