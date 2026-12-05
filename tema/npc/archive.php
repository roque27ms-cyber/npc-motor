<?php
/**
 * Secciones (categorías), juegos (etiquetas), autores y fechas.
 * Cada sección tiene identidad propia: cabecera con su color y lema, destacadas y segmentos.
 */
get_header();
$obj      = get_queried_object();
$pagina   = max( 1, (int) get_query_var( 'paged' ) );
$es_cat   = is_category();
$cfg      = $es_cat ? npc_seccion_config( $obj->slug ) : npc_seccion_config( '' );
$kicker   = $es_cat ? $cfg['kicker'] : ( is_tag() ? 'Juego' : ( is_author() ? 'Autor' : 'Archivo' ) );
$titulo   = ( is_category() || is_tag() ) ? single_term_title( '', false ) : ( is_author() ? get_the_author() : wp_strip_all_tags( get_the_archive_title() ) );
$lema     = $es_cat ? ( $cfg['lema'] ? $cfg['lema'] : wp_strip_all_tags( term_description() ) ) : wp_strip_all_tags( get_the_archive_description() );
$total    = (int) $GLOBALS['wp_query']->found_posts;
$posts    = $GLOBALS['wp_query']->posts;
npc_marcar( wp_list_pluck( $posts, 'ID' ) );
?>
<main>
	<header class="sec-hero" style="--c:<?php echo esc_attr( $cfg['color'] ); ?>;--a:<?php echo esc_attr( $cfg['acento'] ); ?>">
		<div class="wrap">
			<?php echo npc_ruta_archivo(); // phpcs:ignore ?>
			<p class="mono kicker"><?php echo esc_html( $kicker ); ?></p>
			<h1 class="disp"><?php echo esc_html( $titulo ); ?></h1>
			<?php if ( $lema && 1 === $pagina ) : ?><p class="lema"><?php echo esc_html( $lema ); ?></p><?php endif; ?>
			<div class="sec-datos">
				<span class="mono"><?php echo esc_html( number_format_i18n( $total ) ); ?> notas</span>
				<?php
				if ( $es_cat ) {
					$hijas = get_categories( array( 'parent' => $obj->term_id, 'hide_empty' => true ) );
					foreach ( $hijas as $h ) {
						printf( '<a class="sec-chip" href="%s">%s</a>', esc_url( get_category_link( $h ) ), esc_html( $h->name ) );
					}
				}
				?>
			</div>
		</div>
	</header>

	<?php if ( 1 === $pagina && count( $posts ) >= 3 && 'opinion' !== $cfg['estilo'] ) : ?>
		<section class="wrap destacadas" aria-label="Destacadas">
			<div class="rejilla">
				<article class="principal" style="background:<?php echo esc_attr( $cfg['color'] ); ?>">
					<?php echo npc_imagen( $posts[0], 'large', 'prioridad' ); // phpcs:ignore ?>
					<div class="cuerpo-card">
						<?php echo npc_chip( $posts[0] ); // phpcs:ignore ?>
						<h2 class="disp"><a href="<?php echo esc_url( get_permalink( $posts[0] ) ); ?>"><?php echo esc_html( get_the_title( $posts[0] ) ); ?></a></h2>
						<p class="meta"><?php echo esc_html( npc_contexto( $posts[0] ) . ' · ' . wp_date( 'j M Y', get_post_timestamp( $posts[0] ) ) ); ?></p>
					</div>
				</article>
				<div class="laterales">
					<?php foreach ( array_slice( $posts, 1, 3 ) as $p ) : ?>
						<article class="mini">
							<?php echo npc_imagen( $p, 'thumbnail' ); // phpcs:ignore ?>
							<div>
								<span class="meta"><?php echo esc_html( npc_contexto( $p ) ); ?></span>
								<h3><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></h3>
							</div>
						</article>
					<?php endforeach; ?>
				</div>
			</div>
		</section>
		<?php $resto = array_slice( $posts, 4 ); ?>
	<?php else : ?>
		<?php $resto = $posts; ?>
	<?php endif; ?>

	<?php
	// Segmentos propios de la sección (solo en la primera página).
	if ( $es_cat && 1 === $pagina ) {
		foreach ( $cfg['segmentos'] as $seg ) {
			npc_segmento( $seg, $obj );
		}
	}
	?>

	<section class="wrap seg" aria-labelledby="t-todo">
		<div class="cabeza-sec linea">
			<div>
				<p class="mono kicker"><?php echo 1 === $pagina ? 'Lo más reciente' : 'Página ' . esc_html( $pagina ); ?></p>
				<h2 id="t-todo" class="disp sec-t">Todo <?php echo esc_html( $es_cat ? 'de ' . $titulo : 'sobre ' . $titulo ); ?></h2>
			</div>
		</div>
		<?php if ( $resto ) : ?>
			<?php if ( 'guias' === $cfg['estilo'] || 'grandes' === $cfg['estilo'] ) : ?>
				<div class="<?php echo 'grandes' === $cfg['estilo'] ? 'tres' : 'cuatro'; ?>">
					<?php foreach ( $resto as $p ) { npc_tarjeta( $p ); } ?>
				</div>
			<?php elseif ( 'opinion' === $cfg['estilo'] ) : ?>
				<div class="opiniones">
					<?php
					foreach ( $resto as $p ) :
						$a   = npc_autor( $p );
						$exc = has_excerpt( $p ) ? get_the_excerpt( $p ) : wp_trim_words( wp_strip_all_tags( $p->post_content ), 34, '…' );
						?>
						<article class="opinion">
							<div class="autor-mini"><?php echo npc_avatar_html( $a ); // phpcs:ignore ?><div><strong><?php echo esc_html( $a['nombre'] ); ?></strong><span class="meta"><?php echo esc_html( wp_date( 'j M Y', get_post_timestamp( $p ) ) ); ?></span></div></div>
							<h3 class="disp"><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></h3>
							<p><?php echo esc_html( $exc ); ?></p>
						</article>
					<?php endforeach; ?>
				</div>
			<?php else : ?>
				<div class="lista-noticias">
					<?php foreach ( $resto as $p ) { npc_fila( $p, 'h3' ); } ?>
				</div>
			<?php endif; ?>
		<?php elseif ( ! $posts ) : ?>
			<p>Todavía no hay notas aquí.</p>
		<?php endif; ?>
		<nav class="paginacion" aria-label="Páginas">
			<?php echo paginate_links( array( 'mid_size' => 1, 'prev_text' => '← Anteriores', 'next_text' => 'Siguientes →' ) ); // phpcs:ignore ?>
		</nav>
	</section>
</main>
<?php
get_footer();
