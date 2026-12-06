<?php
/**
 * Tema NPC Latino: configuración y funciones de apoyo.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'NPC_VERSION', '1.2.1' );

require_once get_template_directory() . '/inc/ayudas.php';
require_once get_template_directory() . '/inc/personalizar.php';
require_once get_template_directory() . '/inc/secciones.php';
require_once get_template_directory() . '/inc/agenda.php';
require_once get_template_directory() . '/inc/rendimiento.php';

add_action( 'after_setup_theme', function () {
	load_theme_textdomain( 'npc', get_template_directory() . '/languages' );
	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'automatic-feed-links' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script', 'navigation-widgets' ) );
	add_theme_support( 'custom-logo', array( 'height' => 96, 'width' => 260, 'flex-width' => true, 'flex-height' => true ) );
	add_theme_support( 'align-wide' );
	add_theme_support( 'editor-styles' );

	register_nav_menus( array(
		'primary_menu' => 'Menú principal',
		'pie'          => 'Menú del pie',
	) );

} );

add_action( 'wp_enqueue_scripts', function () {
	wp_enqueue_style( 'npc', get_stylesheet_uri(), array(), NPC_VERSION );
	wp_enqueue_script( 'npc', get_template_directory_uri() . '/assets/npc.js', array(), NPC_VERSION, array( 'strategy' => 'defer', 'in_footer' => true ) );

	// Estilos de bloques: solo en notas y páginas, donde hay contenido de bloques.
	if ( ! is_singular() ) {
		wp_dequeue_style( 'wp-block-library' );
		wp_dequeue_style( 'wp-block-library-theme' );
		wp_dequeue_style( 'global-styles' );
		wp_dequeue_style( 'classic-theme-styles' );
	}
}, 20 );

// Precarga de las fuentes que se ven arriba del todo.
add_action( 'wp_head', function () {
	$base = get_template_directory_uri() . '/assets/fonts/';
	foreach ( array( 'inter-400.woff2', 'inter-700.woff2', 'basement-black.woff2' ) as $f ) {
		printf( '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n", esc_url( $base . $f ) );
	}
}, 1 );

// Limpieza del <head>: nada de emojis ni etiquetas que no aportan.
add_action( 'init', function () {
	remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
	remove_action( 'wp_print_styles', 'print_emoji_styles' );
	remove_action( 'admin_print_scripts', 'print_emoji_detection_script' );
	remove_action( 'admin_print_styles', 'print_emoji_styles' );
	remove_action( 'wp_head', 'wp_generator' );
	remove_action( 'wp_head', 'wlwmanifest_link' );
	remove_action( 'wp_head', 'rsd_link' );
	remove_action( 'wp_head', 'wp_shortlink_wp_head' );
} );
add_filter( 'the_generator', '__return_empty_string' );

// Extracto corto y sin «[…]».
add_filter( 'excerpt_length', function () {
	return 28;
} );
add_filter( 'excerpt_more', function () {
	return '…';
} );

// Las búsquedas y archivos muestran 12 notas por página.
add_action( 'pre_get_posts', function ( $q ) {
	if ( is_admin() || ! $q->is_main_query() ) {
		return;
	}
	if ( $q->is_archive() || $q->is_search() || $q->is_home() ) {
		$q->set( 'posts_per_page', 12 );
	}
	if ( $q->is_search() ) {
		$q->set( 'post_type', 'post' );
	}
} );

// Primera imagen con prioridad alta (la destacada de la nota o de la portada).
add_filter( 'wp_get_attachment_image_attributes', function ( $attr ) {
	static $primera = true;
	if ( $primera && ( is_singular( 'post' ) || is_front_page() ) && ! is_admin() ) {
		if ( isset( $attr['class'] ) && str_contains( $attr['class'], 'npc-prioridad' ) ) {
			$attr['loading']       = 'eager';
			$attr['fetchpriority'] = 'high';
			$primera               = false;
		}
	}
	return $attr;
} );

// Marca el cuerpo según el tipo de vista (útil para el CSS).
add_filter( 'body_class', function ( $c ) {
	if ( is_singular( 'post' ) ) {
		$c[] = 'es-nota';
	}
	return $c;
} );

// Portada, notas, archivos, búsqueda y 404 usan siempre las plantillas de este tema,
// aunque Elementor Pro (Theme Builder) tenga plantillas asignadas del tema anterior.
add_filter( 'template_include', function ( $t ) {
	$dir     = get_template_directory();
	$plantilla = '';
	if ( is_front_page() && ! is_paged() ) {
		$plantilla = 'front-page.php';
	} elseif ( is_singular( 'post' ) ) {
		$plantilla = 'single.php';
	} elseif ( is_search() ) {
		$plantilla = 'search.php';
	} elseif ( is_404() ) {
		$plantilla = '404.php';
	} elseif ( is_post_type_archive( 'npc_evento' ) ) {
		$plantilla = 'archive-npc_evento.php';
	} elseif ( is_category() || is_tag() || is_author() || is_date() ) {
		$plantilla = 'archive.php';
	} elseif ( is_home() ) {
		$plantilla = 'index.php';
	} elseif ( is_page() && 'builder' !== get_post_meta( get_queried_object_id(), '_elementor_edit_mode', true ) ) {
		$plantilla = ( 'page-landing.php' === get_page_template_slug() ) ? 'page-landing.php' : 'page.php';
	}
	if ( $plantilla && file_exists( $dir . '/' . $plantilla ) ) {
		return $dir . '/' . $plantilla;
	}
	return $t;
}, 9999 );

// El tema trae su propia cabecera y pie: se apagan los de Elementor (UAE) del tema anterior.
add_filter( 'hfe_header_enabled', '__return_false', 99 );
add_filter( 'hfe_footer_enabled', '__return_false', 99 );
add_filter( 'hfe_before_footer_enabled', '__return_false', 99 );

// Elementor Pro (Theme Builder) no debe reemplazar la cabecera ni el pie del tema:
// se registran sus ubicaciones y el tema no las imprime.
add_action( 'elementor/theme/register_locations', function ( $manager ) {
	$manager->register_location( 'header' );
	$manager->register_location( 'footer' );
} );

/**
 * Fuera de las páginas hechas con Elementor, no se cargan los estilos ni scripts
 * de los constructores y complementos del tema anterior: la web pesa mucho menos.
 */
function npc_es_vista_propia() {
	if ( is_admin() ) {
		return false;
	}
	return ( is_front_page() || is_singular( 'post' ) || is_archive() || is_search() || is_404() || is_home() );
}

function npc_limpiar_recursos() {
	if ( ! npc_es_vista_propia() ) {
		return;
	}
	$patron = '#/wp-content/(plugins/(elementor|elementor-pro|header-footer-elementor|newzin_plugin|the-post-grid|youtube-feed-pro|feeds-for-youtube|redux-framework|contact-form-7|advanced-post-queries)/|themes/newzin|uploads/elementor/)#';
	foreach ( array( wp_styles(), wp_scripts() ) as $cola ) {
		foreach ( (array) $cola->queue as $h ) {
			$src = $cola->registered[ $h ]->src ?? '';
			if ( $src && preg_match( $patron, $src ) ) {
				$cola->dequeue( $h );
			}
		}
	}
	wp_dequeue_style( 'dashicons' );
	if ( is_user_logged_in() ) {
		wp_enqueue_style( 'dashicons' );
	}
}
add_action( 'wp_enqueue_scripts', 'npc_limpiar_recursos', PHP_INT_MAX );
add_action( 'wp_print_styles', 'npc_limpiar_recursos', PHP_INT_MAX );
add_action( 'wp_print_footer_scripts', 'npc_limpiar_recursos', 1 );
