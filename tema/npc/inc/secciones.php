<?php
/**
 * Identidad y segmentos de cada sección (categoría).
 * Cada sección tiene su color, su lema y bloques propios en la primera página.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function npc_seccion_config( $slug ) {
	$base = array(
		'color'    => 'var(--noche)',
		'acento'   => 'var(--naranja)',
		'kicker'   => 'Sección',
		'lema'     => '',
		'estilo'   => 'tarjetas',
		'segmentos' => array(),
	);
	$c = array(
		'escena-latina' => array(
			'color'  => '#0B1B3A',
			'acento' => '#FF5400',
			'kicker' => 'RD y Latinoamérica',
			'lema'   => 'Jugadores, equipos y torneos de República Dominicana y Latinoamérica. Lo que pasa en nuestra escena, contado desde aquí.',
			'segmentos' => array(
				array( 'titulo' => 'Compitiendo', 'kicker' => 'Esports de la escena', 'args' => array( 'category__and' => array( 'escena-latina', 'esports' ) ), 'tipo' => 'ranking' ),
				array( 'titulo' => 'Agenda', 'tipo' => 'agenda', 'ambito' => 'local' ),
				array( 'titulo' => 'Por juego', 'tipo' => 'juegos' ),
				array( 'titulo' => 'Entrevistas', 'kicker' => 'Las voces de la escena', 'args' => array( 'category_name' => 'entrevista' ), 'tipo' => 'grandes' ),
			),
		),
		'esports' => array(
			'color'  => '#024B9B',
			'acento' => '#FF5400',
			'kicker' => 'Competencia',
			'lema'   => 'Torneos, fichajes, resultados y la escena competitiva de los juegos que se juegan en serio.',
			'segmentos' => array(
				array( 'titulo' => 'Agenda', 'tipo' => 'agenda' ),
				array( 'titulo' => 'Escena latina', 'kicker' => 'Los nuestros compitiendo', 'args' => array( 'category__and' => array( 'esports', 'escena-latina' ) ), 'tipo' => 'tarjetas' ),
				array( 'titulo' => 'Eventos y torneos', 'kicker' => 'Fechas, brackets y resultados', 'args' => array( 'category_name' => 'eventos' ), 'tipo' => 'ranking' ),
				array( 'titulo' => 'Por juego', 'tipo' => 'juegos' ),
			),
		),
		'noticias' => array(
			'color'  => '#070F22',
			'acento' => '#FF5400',
			'kicker' => 'Lo de hoy',
			'lema'   => 'Todo lo que pasa en videojuegos y esports, al día y con contexto.',
			'segmentos' => array(
				array( 'titulo' => 'Esports', 'kicker' => 'Competencia', 'args' => array( 'category_name' => 'esports' ), 'tipo' => 'ranking', 'enlace' => 'esports' ),
				array( 'titulo' => 'Videojuegos', 'kicker' => 'Lanzamientos y novedades', 'args' => array( 'category_name' => 'videojuegos' ), 'tipo' => 'tarjetas', 'enlace' => 'videojuegos' ),
				array( 'titulo' => 'Escena latina', 'kicker' => 'RD y Latinoamérica', 'args' => array( 'category_name' => 'escena-latina' ), 'tipo' => 'tarjetas', 'enlace' => 'escena-latina' ),
				array( 'titulo' => 'Streamers', 'kicker' => 'Creadores', 'args' => array( 'category_name' => 'streamers' ), 'tipo' => 'ranking', 'enlace' => 'streamers' ),
			),
		),
		'videojuegos' => array(
			'color'  => '#12244A',
			'acento' => '#FFB48A',
			'kicker' => 'Lanzamientos, consolas y novedades',
			'lema'   => 'Lo nuevo de PlayStation, Xbox, Nintendo, PC y móvil: fechas, precios, actualizaciones y qué cambia para ti.',
			'segmentos' => array(
				array( 'titulo' => 'Nintendo', 'args' => array( 'tag' => 'nintendo,nintendo-switch,nintendo-switch-2-2' ), 'tipo' => 'tarjetas' ),
				array( 'titulo' => 'PlayStation', 'args' => array( 'tag' => 'playstation,playstation-5,playstation-plus' ), 'tipo' => 'tarjetas' ),
				array( 'titulo' => 'Xbox', 'args' => array( 'tag' => 'xbox,xbox-game-pass' ), 'tipo' => 'tarjetas' ),
				array( 'titulo' => 'Guías', 'kicker' => 'Paso a paso', 'args' => array( 'category_name' => 'guias' ), 'tipo' => 'ranking', 'enlace' => 'guias' ),
			),
		),
		'guias' => array(
			'color'  => '#0B1B3A',
			'acento' => '#FFB48A',
			'kicker' => 'Paso a paso',
			'lema'   => 'Guías, trucos, códigos y todo lo que necesitas para sacarle más a tus juegos.',
			'segmentos' => array(
				array( 'titulo' => 'Por juego', 'tipo' => 'juegos' ),
			),
			'estilo' => 'guias',
		),
		'entrevista' => array(
			'color'  => '#C24100',
			'acento' => '#0B1B3A',
			'kicker' => 'Las voces de la escena',
			'lema'   => 'Conversaciones con jugadores, organizadores y creadores que mueven los videojuegos y los esports en Latinoamérica.',
			'estilo' => 'grandes',
		),
		'opinion-gamer' => array(
			'color'  => '#FF5400',
			'acento' => '#0B1B3A',
			'kicker' => 'Editorial',
			'lema'   => 'La postura de NPC Latino sobre lo que pasa en la industria y la escena. Firmado por Roque Martinez.',
			'estilo' => 'opinion',
		),
	);
	return array_merge( $base, $c[ $slug ] ?? array() );
}

/** Convierte slugs de categorías en IDs dentro de los argumentos de un segmento. */
function npc_seccion_args( $args ) {
	if ( isset( $args['category__and'] ) ) {
		$args['category__and'] = array_filter( array_map( 'npc_cat_id', $args['category__and'] ) );
	}
	return $args;
}

/** Juegos de la lista de Personalizar que tienen notas dentro de una categoría (con su cuenta). */
function npc_juegos_de_categoria( $cat_id, $n = 12 ) {
	$clave = 'npc_juegos3_cat_' . $cat_id . '_' . md5( npc_opcion( 'npc_juegos' ) );
	$v     = get_transient( $clave );
	if ( false !== $v ) {
		return $v;
	}
	$v = array();
	foreach ( array_filter( array_map( 'trim', explode( ',', npc_opcion( 'npc_juegos' ) ) ) ) as $nombre ) {
		$t = get_term_by( 'name', $nombre, 'post_tag' );
		if ( ! $t ) {
			$t = get_term_by( 'slug', sanitize_title( $nombre ), 'post_tag' );
		}
		if ( ! $t || is_wp_error( $t ) ) {
			continue;
		}
		$q = new WP_Query( array( 'cat' => $cat_id, 'tag_id' => $t->term_id, 'posts_per_page' => 1, 'fields' => 'ids' ) );
		if ( $q->found_posts > 0 ) {
			$v[] = array( 'nombre' => $nombre, 'enlace' => get_tag_link( $t ), 'n' => (int) $q->found_posts );
		}
	}
	usort( $v, function ( $a, $b ) {
		return $b['n'] - $a['n'];
	} );
	$v = array_slice( $v, 0, $n );
	set_transient( $clave, $v, 6 * HOUR_IN_SECONDS );
	return $v;
}

/** Pinta un segmento. */
function npc_segmento( $seg, $cat ) {
	if ( 'agenda' === ( $seg['tipo'] ?? '' ) ) {
		if ( ! function_exists( 'npc_eventos' ) || ! npc_eventos( 1, $seg['ambito'] ?? '' ) ) {
			return;
		}
		echo '<section class="seg wrap"><div class="util agenda-seg">';
		npc_agenda_bloque( 6, $seg['ambito'] ?? '', 'h2', 't-agenda-' . sanitize_title( $cat->slug ) );
		echo '</div></section>';
		return;
	}
	if ( 'juegos' === ( $seg['tipo'] ?? '' ) ) {
		$juegos = npc_juegos_de_categoria( $cat->term_id );
		if ( ! $juegos ) {
			return;
		}
		echo '<section class="seg seg-juegos wrap"><div class="cabeza-sec linea"><div><p class="mono kicker">Explora</p><h2 class="disp sec-t">Por juego</h2></div></div><div class="juegos-grid">';
		foreach ( $juegos as $j ) {
			printf( '<a class="juego-chip" href="%s"><span class="disp">%s</span><span class="mono">%s</span></a>', esc_url( $j['enlace'] ), esc_html( $j['nombre'] ), esc_html( sprintf( _n( '%s nota', '%s notas', (int) $j['n'], 'npc' ), number_format_i18n( (int) $j['n'] ) ) ) );
		}
		echo '</div></section>';
		return;
	}
	$args = npc_seccion_args( $seg['args'] ?? array() );
	$n    = ( 'ranking' === $seg['tipo'] ) ? 5 : ( 'grandes' === $seg['tipo'] ? 3 : 4 );
	$q    = npc_notas( array_merge( array( 'posts_per_page' => $n ), $args ) );
	if ( count( $q->posts ) < 2 ) {
		return;
	}
	$enlace = ! empty( $seg['enlace'] ) ? npc_cat_enlace( $seg['enlace'] ) : '';
	echo '<section class="seg wrap">';
	echo '<div class="cabeza-sec linea"><div>';
	if ( ! empty( $seg['kicker'] ) ) {
		printf( '<p class="mono kicker">%s</p>', esc_html( $seg['kicker'] ) );
	}
	printf( '<h2 class="disp sec-t">%s</h2></div>', esc_html( $seg['titulo'] ) );
	if ( $enlace ) {
		printf( '<a class="ver" href="%s">Ver todo →</a>', esc_url( $enlace ) );
	}
	echo '</div>';
	if ( 'ranking' === $seg['tipo'] ) {
		echo '<ol class="ranking dos-cols">';
		foreach ( $q->posts as $i => $p ) {
			printf( '<li><span class="disp" aria-hidden="true">%02d</span><div><h3><a href="%s">%s</a></h3><span class="meta">%s · %s</span></div></li>', $i + 1, esc_url( get_permalink( $p ) ), esc_html( get_the_title( $p ) ), esc_html( npc_contexto( $p ) ), esc_html( wp_date( 'j M', get_post_timestamp( $p ) ) ) );
		}
		echo '</ol>';
	} elseif ( 'grandes' === $seg['tipo'] ) {
		echo '<div class="tres">';
		foreach ( $q->posts as $p ) {
			npc_tarjeta( $p );
		}
		echo '</div>';
	} else {
		echo '<div class="cuatro">';
		foreach ( $q->posts as $p ) {
			npc_tarjeta( $p );
		}
		echo '</div>';
	}
	echo '</section>';
}

/** Ruta de migas en secciones: Inicio / sección madre. */
function npc_ruta_archivo() {
	$h = '<nav class="ruta mono" aria-label="Ruta"><a href="' . esc_url( home_url( '/' ) ) . '">Inicio</a>';
	if ( is_category() ) {
		$o = get_queried_object();
		if ( $o->parent ) {
			$p  = get_category( $o->parent );
			$h .= '<span aria-hidden="true">/</span><a href="' . esc_url( get_category_link( $p ) ) . '">' . esc_html( $p->name ) . '</a>';
		}
	} elseif ( is_tag() ) {
		$h .= '<span aria-hidden="true">/</span><span>Juegos</span>';
	}
	return $h . '</nav>';
}

// Título del navegador en secciones y juegos cuando Yoast no trae plantilla.
add_filter( 'wpseo_title', function ( $t ) {
	if ( ( is_category() || is_tag() ) && ( '' === trim( $t ) || 0 === strpos( trim( $t ), '-' ) ) ) {
		return single_term_title( '', false ) . ' - NPC Latino';
	}
	return $t;
}, 20 );
