<?php
/**
 * Resultados de búsqueda.
 */
get_header();
global $wp_query;
?>
<main class="wrap">
	<header class="archivo-cabeza">
		<p class="mono kicker" style="color:var(--naranja-texto)">Búsqueda</p>
		<h1 class="disp"><?php echo esc_html( get_search_query() ); ?></h1>
		<p><?php echo esc_html( sprintf( _n( '%s resultado', '%s resultados', (int) $wp_query->found_posts, 'npc' ), number_format_i18n( (int) $wp_query->found_posts ) ) ); ?></p>
		<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" style="display:flex;gap:10px;max-width:640px">
			<label class="sr" for="npc-s2">Buscar de nuevo</label>
			<input id="npc-s2" type="search" name="s" value="<?php echo esc_attr( get_search_query() ); ?>" style="flex:1;min-height:46px;border-radius:10px;border:1.5px solid var(--noche);padding:0 14px;font:inherit">
			<button type="submit" class="btn-ig" style="border:none;cursor:pointer;font:inherit;font-weight:700">Buscar</button>
		</form>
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
		<p style="padding-bottom:64px">No encontramos notas con esa búsqueda. Prueba con el nombre del juego o del jugador.</p>
	<?php endif; ?>
</main>
<?php
get_footer();
