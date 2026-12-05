<?php
/**
 * Plantilla general (respaldo).
 */
get_header();
?>
<main class="wrap">
	<header class="archivo-cabeza"><h1 class="disp"><?php echo is_home() ? 'Últimas noticias' : esc_html( wp_strip_all_tags( get_the_archive_title() ) ); ?></h1></header>
	<?php if ( have_posts() ) : ?>
		<div class="lista-noticias">
			<?php
			while ( have_posts() ) {
				the_post();
				npc_fila( null, 'h2' );
			}
			?>
		</div>
		<nav class="paginacion" aria-label="Páginas"><?php echo paginate_links(); // phpcs:ignore ?></nav>
	<?php endif; ?>
</main>
<?php
get_footer();
