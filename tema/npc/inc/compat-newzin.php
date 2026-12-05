<?php
/**
 * Compatibilidad con el plugin «Newzin Theme Addons» mientras sigan existiendo
 * páginas de Elementor hechas con sus widgets. Ese plugin llama funciones que
 * definía el tema anterior; aquí se dan versiones simples para que no falle.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

if ( ! function_exists( 'newzin_option' ) ) {
	function newzin_option( $opcion, $def_value = '' ) {
		return $def_value;
	}
}

if ( ! function_exists( 'newzin_unique_id' ) ) {
	function newzin_unique_id( $prefix = '' ) {
		return wp_unique_id( $prefix );
	}
}

if ( ! function_exists( 'newzin_get_post_view' ) ) {
	function newzin_get_post_view( $slug = '' ) {
		$n = (int) get_post_meta( get_the_ID(), 'post_views_count', true );
		return $slug ? sprintf( _n( '%s vista', '%s vistas', $n, 'npc' ), number_format_i18n( $n ) ) : (string) $n;
	}
}

if ( ! function_exists( 'newzin_get_primary_category_id' ) ) {
	function newzin_get_primary_category_id( $post_id = 0 ) {
		$c = npc_categoria( $post_id ? $post_id : get_the_ID() );
		return $c ? (int) $c->term_id : 0;
	}
}

if ( ! function_exists( 'newzin_pagination' ) ) {
	function newzin_pagination( $pages = '', $range = 2 ) {
		echo '<nav class="paginacion">' . paginate_links() . '</nav>'; // phpcs:ignore
	}
}

// El tema ya trae sus botones para compartir: se quita la caja del plugin.
add_action( 'wp', function () {
	remove_action( 'wp_enqueue_scripts', 'newzin_share_box_single' );
	remove_action( 'wp_head', 'newzin_share_box_single' );
} );
