<?php
/**
 * Categorías, etiquetas (juegos), autores y fechas.
 */
get_header();
$obj    = get_queried_object();
$kicker = 'Archivo';
if ( is_category() ) {
	$kicker = 'Sección';
} elseif ( is_tag() ) {
	$kicker = 'Juego';
} elseif ( is_author() ) {
	$kicker = 'Autor';
}
?>
<main class="wrap">
	<header class="archivo-cabeza">
		<p class="mono kicker" style="color:var(--naranja-texto)"><?php echo esc_html( $kicker ); ?></p>
		<h1 class="disp"><?php echo esc_html( is_category() || is_tag() ? single_term_title( '', false ) : ( is_author() ? get_the_author() : wp_strip_all_tags( get_the_archive_title() ) ) ); ?></h1>
		<?php
		$desc = get_the_archive_description();
		if ( $desc ) {
			echo '<div>' . wp_kses_post( $desc ) . '</div>';
		}
		?>
	</header>
	<?php if ( have_posts() ) : ?>
		<div class="lista-noticias">
			<?php
			while ( have_posts() ) {
				the_post();
				npc_fila( null, 'h2' );
			}
			?>
		</div>
		<nav class="paginacion" aria-label="Páginas">
			<?php echo paginate_links( array( 'mid_size' => 1, 'prev_text' => '← Anteriores', 'next_text' => 'Siguientes →' ) ); // phpcs:ignore ?>
		</nav>
	<?php else : ?>
		<p style="padding-bottom:64px">Todavía no hay notas aquí.</p>
	<?php endif; ?>
</main>
<?php
get_footer();
