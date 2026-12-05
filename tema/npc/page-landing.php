<?php
/**
 * Template Name: Landing NPC (ancho completo)
 * Template Post Type: page
 */
get_header();
while ( have_posts() ) :
	the_post();
	?>
	<main class="landing contenido-landing"><?php the_content(); ?></main>
	<?php
endwhile;
get_footer();
