<?php
/**
 * Rendimiento: AdSense se carga unos segundos después de la página (o al primer toque/scroll),
 * para que la foto principal y el texto aparezcan antes en celulares. Los anuncios automáticos siguen igual.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Site Kit imprime el script de AdSense con wp_print_script_tag(): se cambia src por data-npc-src.
add_filter( 'wp_script_attributes', function ( $attr ) {
	if ( ! is_admin() && ! empty( $attr['src'] ) && false !== strpos( $attr['src'], 'adsbygoogle.js' ) ) {
		$attr['data-npc-src'] = $attr['src'];
		unset( $attr['src'], $attr['async'] );
		$attr['type'] = 'text/plain';
	}
	return $attr;
} );

// Si algún plugin lo imprime como HTML suelto, se hace lo mismo con un reemplazo en la salida de wp_head.
add_action( 'wp_head', function () {
	if ( ! is_admin() ) {
		ob_start();
	}
}, 0 );
add_action( 'wp_head', function () {
	if ( is_admin() ) {
		return;
	}
	$h = ob_get_clean();
	$h = preg_replace( '#<script([^>]*?)\s(?:async\s+)?([^>]*?)src=(["\'])(https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js[^"\']*)\3([^>]*)>#i', '<script type="text/plain"$1 $2data-npc-src=$3$4$3$5>', $h );
	echo $h; // phpcs:ignore
}, PHP_INT_MAX );

add_action( 'wp_footer', function () {
	?>
<script>
(function(){var hecho=false;function cargar(){if(hecho)return;hecho=true;document.querySelectorAll('script[data-npc-src]').forEach(function(v){var s=document.createElement('script');s.src=v.getAttribute('data-npc-src');s.async=true;s.crossOrigin='anonymous';document.head.appendChild(s);});}
['scroll','touchstart','mousemove','keydown','click'].forEach(function(e){window.addEventListener(e,cargar,{once:true,passive:true});});
window.addEventListener('load',function(){setTimeout(cargar,3500);});})();
</script>
	<?php
}, 99 );
