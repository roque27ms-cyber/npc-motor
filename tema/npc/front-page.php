<?php
/**
 * Portada de NPC Latino.
 */
get_header();

// Destacada: la fijada más reciente; si no hay, la última nota.
$fijas = get_option( 'sticky_posts' );
$q     = $fijas ? npc_notas( array( 'post__in' => $fijas, 'posts_per_page' => 1 ) ) : null;
if ( ! $q || ! $q->have_posts() ) {
	$q = npc_notas( array( 'posts_per_page' => 1 ) );
}
$principal = $q->posts ? $q->posts[0] : null;
$laterales = npc_notas( array( 'posts_per_page' => 3, 'cat' => npc_cat_id( 'escena-latina' ) ) );
if ( count( $laterales->posts ) < 3 ) {
	$extra = npc_notas( array( 'posts_per_page' => 3 - count( $laterales->posts ) ) );
	$laterales->posts = array_merge( $laterales->posts, $extra->posts );
}
?>
<main id="inicio">
	<section class="wrap intro">
		<h1 class="mono"><?php echo esc_html( npc_opcion( 'npc_lema_h1' ) ); ?></h1>
		<nav class="por-juego" aria-label="Por juego">
			<span class="mono">Por juego</span>
			<?php
			foreach ( array_filter( array_map( 'trim', explode( ',', npc_opcion( 'npc_juegos' ) ) ) ) as $juego ) {
				printf( '<a class="pastilla" href="%s">%s</a>', esc_url( npc_enlace_juego( $juego ) ), esc_html( $juego ) );
			}
			?>
		</nav>
	</section>

	<?php if ( $principal ) : ?>
	<section class="wrap destacadas" aria-label="Destacadas">
		<div class="rejilla">
			<article class="principal">
				<?php echo npc_imagen( $principal, 'large', 'prioridad' ); // phpcs:ignore ?>
				<div class="cuerpo-card">
					<?php echo npc_chip( $principal ); // phpcs:ignore ?>
					<h2 class="disp"><a href="<?php echo esc_url( get_permalink( $principal ) ); ?>"><?php echo esc_html( get_the_title( $principal ) ); ?></a></h2>
					<p class="meta"><?php echo esc_html( npc_contexto( $principal ) ); ?></p>
				</div>
			</article>
			<div class="laterales">
				<?php foreach ( $laterales->posts as $p ) : ?>
				<article class="mini">
					<?php echo npc_imagen( $p, 'thumbnail' ); // phpcs:ignore ?>
					<div>
						<?php echo npc_chip( $p, true ); // phpcs:ignore ?>
						<h3><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></h3>
					</div>
				</article>
				<?php endforeach; ?>
			</div>
		</div>
	</section>
	<?php endif; ?>

	<?php $ult = npc_notas( array( 'posts_per_page' => 8 ) ); ?>
	<section class="wrap" aria-labelledby="t-noticias" style="padding-bottom:56px">
		<p class="mono kicker" style="color:var(--naranja-texto)">Lo de hoy</p>
		<div class="cabeza-sec linea">
			<h2 id="t-noticias" class="disp sec-t">Últimas noticias</h2>
			<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'noticias' ) ); ?>">Ver todas →</a>
		</div>
		<div class="lista-noticias">
			<?php foreach ( $ult->posts as $p ) { npc_fila( $p ); } ?>
		</div>
		<p style="margin:28px 0 0"><a class="btn-ig" href="<?php echo esc_url( npc_cat_enlace( 'noticias' ) ); ?>">Ver todas las noticias</a></p>
	</section>

	<?php $escena = npc_notas( array( 'posts_per_page' => 4, 'cat' => npc_cat_id( 'escena-latina' ) ) ); ?>
	<?php if ( $escena->have_posts() ) : ?>
	<section class="escena" aria-labelledby="t-escena">
		<div class="wrap">
			<div class="cabeza-sec">
				<div>
					<p class="mono kicker">RD y Latinoamérica</p>
					<h2 id="t-escena" class="disp sec-t">Escena latina</h2>
				</div>
				<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'escena-latina' ) ); ?>">Todo de la escena →</a>
			</div>
			<div class="cuatro">
				<?php foreach ( $escena->posts as $p ) { npc_tarjeta( $p ); } ?>
			</div>
		</div>
	</section>
	<?php endif; ?>

	<section class="wrap dos-col">
		<div class="rejilla">
			<?php $esp = npc_notas( array( 'posts_per_page' => 4, 'cat' => npc_cat_id( 'esports' ) ) ); ?>
			<div>
				<div class="cabeza-sec linea">
					<h2 class="disp sec-t">Esports</h2>
					<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'esports' ) ); ?>">Ver todo →</a>
				</div>
				<ol class="ranking">
					<?php foreach ( $esp->posts as $i => $p ) : ?>
					<li><span class="disp" aria-hidden="true"><?php echo esc_html( sprintf( '%02d', $i + 1 ) ); ?></span><div><h3><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></h3><span class="meta"><?php echo esc_html( npc_contexto( $p ) ); ?></span></div></li>
					<?php endforeach; ?>
				</ol>
			</div>
			<aside class="util" aria-labelledby="t-util">
				<p class="mono kicker">Fechas, horarios y qué cambia</p>
				<h2 id="t-util" class="disp sec-t" style="margin-bottom:18px">Para jugar</h2>
				<?php npc_para_jugar( 4, $GLOBALS['npc_mostradas'] ); ?>
				<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'guias' ) ); ?>">Todas las guías →</a>
			</aside>
		</div>
	</section>

	<?php $vj = npc_notas( array( 'posts_per_page' => 4, 'cat' => npc_cat_id( 'videojuegos' ) ) ); ?>
	<?php if ( $vj->have_posts() ) : ?>
	<section class="escena" aria-labelledby="t-vj" style="border-top-color:var(--azul)">
		<div class="wrap">
			<div class="cabeza-sec">
				<div>
					<p class="mono kicker" style="color:var(--azul)">Lanzamientos, consolas y novedades</p>
					<h2 id="t-vj" class="disp sec-t">Videojuegos</h2>
				</div>
				<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'videojuegos' ) ); ?>">Todo de videojuegos →</a>
			</div>
			<div class="cuatro">
				<?php foreach ( $vj->posts as $p ) { npc_tarjeta( $p ); } ?>
			</div>
		</div>
	</section>
	<?php endif; ?>

	<?php $video = npc_youtube_ultimo( npc_opcion( 'npc_yt_fuente' ) ); ?>
	<section class="video" aria-labelledby="t-video">
		<div class="wrap">
			<div class="cabeza-sec">
				<div>
					<p class="mono kicker">En YouTube</p>
					<h2 id="t-video" class="disp sec-t">Podcasts y video</h2>
				</div>
				<a class="ver" href="<?php echo esc_url( npc_opcion( 'npc_yt_canal' ) ); ?>" target="_blank" rel="noopener">Todos los episodios →</a>
			</div>
			<div class="rejilla">
				<div>
					<?php if ( $video ) : ?>
					<div class="reproductor" data-npc-video="<?php echo esc_attr( $video['id'] ); ?>">
						<span class="mono etiqueta">Último episodio</span>
						<img src="<?php echo esc_url( 'https://i.ytimg.com/vi/' . $video['id'] . '/hqdefault.jpg' ); ?>" alt="" loading="lazy" width="480" height="360">
						<button type="button" class="play" aria-label="Reproducir: <?php echo esc_attr( $video['titulo'] ); ?>"><?php echo npc_icono( 'play' ); // phpcs:ignore ?></button>
					</div>
					<h3><a href="<?php echo esc_url( $video['enlace'] ); ?>" target="_blank" rel="noopener"><?php echo esc_html( $video['titulo'] ); ?></a></h3>
					<?php else : ?>
					<a class="reproductor" href="<?php echo esc_url( npc_opcion( 'npc_yt_canal' ) ); ?>" target="_blank" rel="noopener"><span class="mono etiqueta">Ver en YouTube</span><span class="play" aria-hidden="true"><?php echo npc_icono( 'play' ); // phpcs:ignore ?></span></a>
					<?php endif; ?>
					<p class="mono" style="margin:0;font-size:11px;color:var(--melocoton);font-weight:700">De Tú a Tú Podcast · Subiendo el nivel</p>
				</div>
				<div class="programas">
					<a class="programa" href="<?php echo esc_url( npc_opcion( 'npc_yt_canal' ) ); ?>" target="_blank" rel="noopener">
						<span class="mono">Canal NPC Latino</span>
						<span class="disp">De Tú a Tú Podcast</span>
						<span style="color:var(--suave)">Subiendo el nivel</span>
						<span style="font-weight:600;font-size:14px">Ver episodios →</span>
					</a>
					<a class="programa" href="<?php echo esc_url( npc_opcion( 'npc_podcast2_url' ) ); ?>" target="_blank" rel="noopener">
						<span class="mono">Canal Caribeño Gamer</span>
						<span class="disp">NPC Podcast</span>
						<span style="font-weight:600;font-size:14px">Ver episodios →</span>
					</a>
					<?php $doc = npc_opcion( 'npc_documental' ) ? npc_opcion( 'npc_documental' ) : home_url( '/?s=documental+smash' ); ?>
					<a class="programa naranja" href="<?php echo esc_url( $doc ); ?>">
						<span class="mono">Serie</span>
						<span class="disp" style="font-size:24px">Documental Smash Bros RD</span>
					</a>
				</div>
			</div>
		</div>
	</section>

	<?php $gu = npc_notas( array( 'posts_per_page' => 3, 'cat' => npc_cat_id( 'guias' ) ) ); ?>
	<?php if ( $gu->have_posts() ) : ?>
	<section class="wrap entrevistas" aria-labelledby="t-guias">
		<div class="cabeza-sec linea">
			<div>
				<p class="mono kicker" style="color:var(--azul)">Paso a paso</p>
				<h2 id="t-guias" class="disp sec-t">Guías</h2>
			</div>
			<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'guias' ) ); ?>">Todas las guías →</a>
		</div>
		<div class="tres">
			<?php foreach ( $gu->posts as $p ) { npc_tarjeta( $p ); } ?>
		</div>
	</section>
	<?php endif; ?>

	<?php $ent = npc_notas( array( 'posts_per_page' => 3, 'cat' => npc_cat_id( 'entrevista' ) ) ); ?>
	<?php if ( $ent->have_posts() ) : ?>
	<section class="wrap entrevistas" aria-labelledby="t-entrevistas">
		<div class="cabeza-sec linea">
			<h2 id="t-entrevistas" class="disp sec-t">Entrevistas</h2>
			<a class="ver" href="<?php echo esc_url( npc_cat_enlace( 'entrevista' ) ); ?>">Ver todas →</a>
		</div>
		<div class="tres">
			<?php foreach ( $ent->posts as $p ) { npc_tarjeta( $p ); } ?>
		</div>
	</section>
	<?php endif; ?>
</main>
<?php
get_footer();
