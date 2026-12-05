<?php
/**
 * Páginas. Si la página está hecha con Elementor, se respeta su diseño a todo lo ancho.
 */
get_header();
while ( have_posts() ) :
	the_post();
	$elementor = get_post_meta( get_the_ID(), '_elementor_edit_mode', true ) === 'builder';
	if ( $elementor ) :
		?>
		<main class="pagina-ancho"><?php the_content(); ?></main>
	<?php else : ?>
		<main class="wrap pagina">
			<article class="nota" style="max-width:820px;margin:0 auto">
				<h1 class="disp" style="font-size:clamp(34px,5vw,56px);margin:0 0 20px"><?php the_title(); ?></h1>
				<div class="contenido"><?php the_content(); ?></div>
			</article>
		</main>
		<?php
	endif;
endwhile;
get_footer();
