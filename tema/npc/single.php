<?php
/**
 * Nota individual.
 */
get_header();
while ( have_posts() ) :
	the_post();
	$autor  = npc_autor();
	$juego  = npc_juego();
	$cat    = npc_categoria();
	$url    = get_permalink();
	$titulo = get_the_title();
	npc_marcar( get_the_ID() );
	?>
<main class="wrap nota-main">
	<?php echo npc_ruta(); // phpcs:ignore ?>
	<div class="nota-rejilla">
		<article <?php post_class( 'nota' ); ?>>
			<h1><?php the_title(); ?></h1>
			<?php if ( has_excerpt() ) : ?>
				<p class="bajada"><?php echo esc_html( get_the_excerpt() ); ?></p>
			<?php endif; ?>

			<div class="firma-barra">
				<div class="autor-mini">
					<?php echo npc_avatar_html( $autor ); // phpcs:ignore ?>
					<div>
						<strong><?php if ( $autor['enlace'] ) : ?><a href="<?php echo esc_url( $autor['enlace'] ); ?>"><?php echo esc_html( $autor['nombre'] ); ?></a><?php else : echo esc_html( $autor['nombre'] ); endif; ?></strong>
						<span class="meta">
							<time datetime="<?php echo esc_attr( get_the_date( 'c' ) ); ?>"><?php echo esc_html( get_the_date( 'j M Y' ) ); ?></time>
							<?php if ( get_the_modified_time( 'U' ) - get_the_time( 'U' ) > 3600 ) : ?>
								· Actualizado <?php echo esc_html( get_the_modified_date( 'j M, g:i a' ) ); ?>
							<?php endif; ?>
							· <?php echo esc_html( npc_lectura() ); ?> min de lectura
						</span>
					</div>
				</div>
				<div class="compartir">
					<a class="wa" href="<?php echo esc_url( 'https://wa.me/?text=' . rawurlencode( $titulo . ' ' . $url ) ); ?>" target="_blank" rel="noopener"><?php echo npc_icono( 'wa' ); // phpcs:ignore ?><span>WhatsApp</span></a>
					<a href="<?php echo esc_url( 'https://x.com/intent/post?text=' . rawurlencode( $titulo ) . '&url=' . rawurlencode( $url ) ); ?>" target="_blank" rel="noopener" aria-label="Compartir en X">X</a>
					<button type="button" data-npc-copiar="<?php echo esc_attr( $url ); ?>" aria-label="Copiar enlace"><?php echo npc_icono( 'enlace' ); // phpcs:ignore ?></button>
				</div>
			</div>

			<?php
			// La foto destacada solo se muestra si no está ya dentro del texto.
			$contenido = get_the_content();
			$thumb_id  = get_post_thumbnail_id();
			$en_texto  = false;
			if ( $thumb_id ) {
				$archivo  = wp_basename( (string) get_attached_file( $thumb_id ) );
				$base     = preg_replace( '/(-\d+x\d+)?(-scaled)?\.[a-z0-9]+$/i', '', $archivo );
				$en_texto = $base && false !== stripos( $contenido, $base );
			}
			if ( $thumb_id && ! $en_texto ) :
				$pie = wp_get_attachment_caption( $thumb_id );
				?>
				<figure class="destacada">
					<?php the_post_thumbnail( 'npc-grande', array( 'class' => 'npc-prioridad', 'alt' => esc_attr( $titulo ) ) ); ?>
					<?php if ( $pie ) : ?><figcaption><?php echo esc_html( $pie ); ?></figcaption><?php endif; ?>
				</figure>
			<?php endif; ?>

			<div class="contenido">
				<?php the_content(); ?>
			</div>

			<?php
			$tags = get_the_tags();
			if ( $tags ) :
				?>
				<div class="etiquetas">
					<?php foreach ( $tags as $t ) : ?>
						<a class="pastilla" href="<?php echo esc_url( get_tag_link( $t ) ); ?>"><?php echo esc_html( $t->name ); ?></a>
					<?php endforeach; ?>
				</div>
			<?php endif; ?>

			<div class="autor-caja">
				<?php echo npc_avatar_html( $autor ); // phpcs:ignore ?>
				<div>
					<p style="font-weight:700;font-size:17px"><?php echo esc_html( $autor['nombre'] ); ?></p>
					<p style="margin-top:4px;color:var(--texto-2);line-height:1.5"><?php echo esc_html( $autor['bio'] ? $autor['bio'] : 'Noticias de videojuegos y esports para la comunidad latina. #SoloParaGamers' ); ?></p>
				</div>
			</div>
		</article>

		<aside class="lateral" aria-label="Más de NPC">
			<section class="util" aria-labelledby="t-util">
				<h2 id="t-util" class="disp">Para jugar</h2>
				<?php npc_para_jugar( 3, array( get_the_ID() ) ); ?>
			</section>
			<?php
			$esc = new WP_Query( array( 'posts_per_page' => 4, 'no_found_rows' => true, 'ignore_sticky_posts' => true, 'cat' => npc_cat_id( 'escena-latina' ), 'post__not_in' => array( get_the_ID() ) ) );
			if ( $esc->have_posts() ) :
				?>
				<section class="caja-escena" aria-labelledby="t-esc">
					<h2 id="t-esc" class="disp">Escena latina</h2>
					<ul>
						<?php foreach ( $esc->posts as $p ) : ?>
							<li><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></li>
						<?php endforeach; ?>
					</ul>
				</section>
			<?php endif; ?>
		</aside>
	</div>

	<?php
	// Sigue leyendo: misma etiqueta (juego) o, si no hay, misma categoría.
	$rel_args = array( 'posts_per_page' => 3, 'no_found_rows' => true, 'ignore_sticky_posts' => true, 'post__not_in' => array( get_the_ID() ) );
	if ( $juego ) {
		$rel_args['tag_id'] = $juego->term_id;
	} elseif ( $cat ) {
		$rel_args['cat'] = $cat->term_id;
	}
	$rel = new WP_Query( $rel_args );
	if ( $rel->have_posts() ) :
		?>
		<section class="sigue" aria-labelledby="t-sigue">
			<h2 id="t-sigue" class="disp">Sigue leyendo<?php echo $juego ? ' sobre ' . esc_html( $juego->name ) : ''; ?></h2>
			<div class="cuatro">
				<?php foreach ( $rel->posts as $p ) : ?>
					<article>
						<?php echo npc_imagen( $p ); // phpcs:ignore ?>
						<h3><a href="<?php echo esc_url( get_permalink( $p ) ); ?>"><?php echo esc_html( get_the_title( $p ) ); ?></a></h3>
					</article>
				<?php endforeach; ?>
			</div>
		</section>
	<?php endif; ?>
</main>
	<?php
endwhile;
get_footer();
