<?php
/**
 * Agenda gamer: todos los eventos que no han terminado, agrupados por mes, con filtro Local / Internacional.
 */
get_header();
$evs   = $GLOBALS['wp_query']->posts;
$total = count( $evs );
$loc   = count( array_filter( $evs, function ( $p ) {
	return 'local' === get_post_meta( $p->ID, 'npc_ev_ambito', true );
} ) );
?>
<main>
	<header class="sec-hero" style="--c:var(--noche);--a:var(--naranja)">
		<div class="wrap">
			<nav class="ruta mono" aria-label="Ruta"><a href="<?php echo esc_url( home_url( '/' ) ); ?>">Inicio</a></nav>
			<p class="mono kicker">Fechas que vienen</p>
			<h1 class="disp">Agenda gamer</h1>
			<p class="lema">Torneos, ferias y presentaciones de esports y videojuegos, en RD y en el mundo.</p>
			<div class="sec-datos" role="group" aria-label="Filtrar eventos">
				<span class="mono"><?php echo esc_html( sprintf( _n( '%s evento', '%s eventos', $total, 'npc' ), number_format_i18n( $total ) ) ); ?></span>
				<button type="button" class="sec-chip ag-f activo" data-f="" aria-pressed="true">Todos</button>
				<button type="button" class="sec-chip ag-f" data-f="local" aria-pressed="false">Locales (<?php echo (int) $loc; ?>)</button>
				<button type="button" class="sec-chip ag-f" data-f="internacional" aria-pressed="false">Internacionales (<?php echo (int) ( $total - $loc ); ?>)</button>
			</div>
		</div>
	</header>

	<section class="wrap agenda-pag">
		<?php if ( ! $evs ) : ?>
			<p class="vacio">Pronto publicaremos las próximas fechas. Mientras, mira las <a href="<?php echo esc_url( npc_cat_enlace( 'esports' ) ); ?>">noticias de esports</a>.</p>
		<?php else : ?>
			<?php
			$mes = '';
			foreach ( $evs as $p ) {
				$ts = strtotime( get_post_meta( $p->ID, 'npc_ev_inicio', true ) . ' 12:00:00' );
				$m  = wp_date( 'Y-m', $ts );
				if ( $m !== $mes ) {
					if ( $mes ) {
						echo '</ul></div>';
					}
					$mes = $m;
					printf( '<div class="ag-mes"><h2 class="disp">%s <span class="mono">%s</span></h2><ul class="agenda-lista">', esc_html( ucfirst( wp_date( 'F', $ts ) ) ), esc_html( wp_date( 'Y', $ts ) ) );
				}
				npc_ev_item( $p );
			}
			echo '</ul></div>';
			?>
			<p class="ag-nota mono">Las fechas salen de los anuncios oficiales de cada organizador y pueden cambiar. ¿Organizas un evento en RD? Escríbenos a <a href="mailto:<?php echo esc_attr( npc_opcion( 'npc_correo' ) ); ?>"><?php echo esc_html( npc_opcion( 'npc_correo' ) ); ?></a>.</p>
		<?php endif; ?>
	</section>
</main>
<script>
document.querySelectorAll('.ag-f').forEach(function (b) {
	b.addEventListener('click', function () {
		var f = b.getAttribute('data-f');
		document.querySelectorAll('.ag-f').forEach(function (x) { x.classList.toggle('activo', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
		document.querySelectorAll('.agenda-pag .ev').forEach(function (li) { li.hidden = f && li.getAttribute('data-ambito') !== f; });
		document.querySelectorAll('.ag-mes').forEach(function (m) { m.hidden = !m.querySelector('.ev:not([hidden])'); });
	});
});
</script>
<?php
get_footer();
