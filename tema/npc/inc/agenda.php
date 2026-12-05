<?php
/**
 * Agenda gamer: eventos de esports y videojuegos, locales e internacionales.
 * Cada evento es una entrada del tipo «npc_evento» con sus fechas, lugar, ámbito, juego y enlace.
 */

defined( 'ABSPATH' ) || exit;

const NPC_EV_CAMPOS = array(
	'npc_ev_inicio' => 'Fecha de inicio (AAAA-MM-DD)',
	'npc_ev_fin'    => 'Fecha final (AAAA-MM-DD, vacío si es un solo día)',
	'npc_ev_hora'   => 'Hora (texto libre, p. ej. «10:00 a. m. hora RD»)',
	'npc_ev_lugar'  => 'Lugar (ciudad, país o «En línea»)',
	'npc_ev_ambito' => 'Ámbito: local o internacional',
	'npc_ev_juego'  => 'Juego o juegos',
	'npc_ev_enlace' => 'Enlace oficial (inscripción, entradas o anuncio)',
	'npc_ev_nota'   => 'ID de la nota de NPC Latino sobre el evento (opcional)',
);

add_action( 'init', function () {
	register_post_type( 'npc_evento', array(
		'labels'        => array(
			'name'          => 'Agenda gamer',
			'singular_name' => 'Evento',
			'add_new'       => 'Añadir evento',
			'add_new_item'  => 'Añadir evento',
			'edit_item'     => 'Editar evento',
			'all_items'     => 'Todos los eventos',
			'menu_name'     => 'Agenda gamer',
		),
		'public'        => true,
		'has_archive'   => 'agenda',
		'rewrite'       => array( 'slug' => 'agenda', 'with_front' => false ),
		'menu_icon'     => 'dashicons-calendar-alt',
		'menu_position' => 6,
		'supports'      => array( 'title', 'excerpt', 'thumbnail', 'custom-fields' ),
		'show_in_rest'  => true,
		'rest_base'     => 'eventos',
	) );
	foreach ( array_keys( NPC_EV_CAMPOS ) as $k ) {
		register_post_meta( 'npc_evento', $k, array(
			'type'              => 'npc_ev_nota' === $k ? 'integer' : 'string',
			'single'            => true,
			'show_in_rest'      => true,
			'sanitize_callback' => function ( $v ) use ( $k ) {
				return npc_ev_limpiar( $k, $v );
			},
			'auth_callback'     => function () {
				return current_user_can( 'edit_posts' );
			},
		) );
	}
	// Las reglas de enlaces se regeneran una sola vez al estrenar la agenda.
	if ( '1' !== get_option( 'npc_agenda_rutas' ) ) {
		flush_rewrite_rules( false );
		update_option( 'npc_agenda_rutas', '1' );
	}
} );

function npc_ev_limpiar( $k, $v ) {
	$v = is_string( $v ) ? trim( $v ) : $v;
	switch ( $k ) {
		case 'npc_ev_inicio':
		case 'npc_ev_fin':
			return preg_match( '/^\d{4}-\d{2}-\d{2}$/', (string) $v ) ? $v : '';
		case 'npc_ev_ambito':
			return 'local' === $v ? 'local' : 'internacional';
		case 'npc_ev_enlace':
			return esc_url_raw( (string) $v );
		case 'npc_ev_nota':
			return absint( $v );
		default:
			return sanitize_text_field( (string) $v );
	}
}

// Si no hay fecha final se usa la de inicio: así la consulta «lo que no ha terminado» es una sola.
add_action( 'updated_post_meta', 'npc_ev_fin_por_defecto', 10, 4 );
add_action( 'added_post_meta', 'npc_ev_fin_por_defecto', 10, 4 );
function npc_ev_fin_por_defecto( $mid, $post_id, $clave, $valor ) {
	if ( 'npc_ev_inicio' === $clave && 'npc_evento' === get_post_type( $post_id ) && ! get_post_meta( $post_id, 'npc_ev_fin', true ) && $valor ) {
		update_post_meta( $post_id, 'npc_ev_fin', $valor );
	}
}

// Caja de datos en el editor.
add_action( 'add_meta_boxes', function () {
	add_meta_box( 'npc_ev_datos', 'Datos del evento', function ( $post ) {
		wp_nonce_field( 'npc_ev_guardar', 'npc_ev_nonce' );
		echo '<table class="form-table" role="presentation">';
		foreach ( NPC_EV_CAMPOS as $k => $etiqueta ) {
			$v = get_post_meta( $post->ID, $k, true );
			echo '<tr><th><label for="' . esc_attr( $k ) . '">' . esc_html( $etiqueta ) . '</label></th><td>';
			if ( 'npc_ev_ambito' === $k ) {
				printf( '<select id="%1$s" name="%1$s"><option value="internacional"%2$s>Internacional</option><option value="local"%3$s>Local (RD)</option></select>', esc_attr( $k ), selected( $v, 'internacional', false ), selected( $v, 'local', false ) );
			} else {
				$tipo = in_array( $k, array( 'npc_ev_inicio', 'npc_ev_fin' ), true ) ? 'date' : ( 'npc_ev_enlace' === $k ? 'url' : ( 'npc_ev_nota' === $k ? 'number' : 'text' ) );
				printf( '<input class="regular-text" type="%1$s" id="%2$s" name="%2$s" value="%3$s">', esc_attr( $tipo ), esc_attr( $k ), esc_attr( $v ) );
			}
			echo '</td></tr>';
		}
		echo '</table><p>El extracto (opcional) es la línea corta que se ve en la agenda.</p>';
	}, 'npc_evento', 'normal', 'high' );
} );

add_action( 'save_post_npc_evento', function ( $id ) {
	if ( ! isset( $_POST['npc_ev_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['npc_ev_nonce'] ) ), 'npc_ev_guardar' ) || ! current_user_can( 'edit_post', $id ) ) {
		return;
	}
	foreach ( array_keys( NPC_EV_CAMPOS ) as $k ) {
		if ( isset( $_POST[ $k ] ) ) {
			update_post_meta( $id, $k, npc_ev_limpiar( $k, wp_unslash( $_POST[ $k ] ) ) ); // phpcs:ignore
		}
	}
} );

// Columnas útiles en la lista del panel.
add_filter( 'manage_npc_evento_posts_columns', function ( $c ) {
	return array_slice( $c, 0, 2, true ) + array( 'npc_fechas' => 'Fechas', 'npc_ambito' => 'Ámbito', 'npc_juego' => 'Juego' ) + $c;
} );
add_action( 'manage_npc_evento_posts_custom_column', function ( $col, $id ) {
	if ( 'npc_fechas' === $col ) {
		echo esc_html( npc_ev_rango( $id ) );
	} elseif ( 'npc_ambito' === $col ) {
		echo esc_html( 'local' === get_post_meta( $id, 'npc_ev_ambito', true ) ? 'Local' : 'Internacional' );
	} elseif ( 'npc_juego' === $col ) {
		echo esc_html( get_post_meta( $id, 'npc_ev_juego', true ) );
	}
}, 10, 2 );

/** Eventos que no han terminado, del más cercano al más lejano. */
function npc_eventos( $n = 6, $ambito = '' ) {
	$mq = array(
		'relation' => 'AND',
		'inicio'   => array( 'key' => 'npc_ev_inicio', 'compare' => 'EXISTS' ),
		array( 'key' => 'npc_ev_fin', 'value' => wp_date( 'Y-m-d' ), 'compare' => '>=', 'type' => 'DATE' ),
	);
	if ( $ambito ) {
		$mq[] = array( 'key' => 'npc_ev_ambito', 'value' => $ambito );
	}
	$q = new WP_Query( array(
		'post_type'      => 'npc_evento',
		'post_status'    => 'publish',
		'posts_per_page' => $n,
		'no_found_rows'  => true,
		'meta_query'     => $mq, // phpcs:ignore
		'orderby'        => array( 'inicio' => 'ASC' ),
	) );
	return $q->posts;
}

function npc_ev_rango( $id ) {
	$i = get_post_meta( $id, 'npc_ev_inicio', true );
	$f = get_post_meta( $id, 'npc_ev_fin', true );
	if ( ! $i ) {
		return '';
	}
	$ti = strtotime( $i . ' 12:00:00' );
	$tf = $f ? strtotime( $f . ' 12:00:00' ) : $ti;
	if ( wp_date( 'Y-m-d', $ti ) === wp_date( 'Y-m-d', $tf ) ) {
		return wp_date( 'j', $ti ) . ' ' . npc_mes( $ti ) . ' ' . wp_date( 'Y', $ti );
	}
	if ( wp_date( 'Y-m', $ti ) === wp_date( 'Y-m', $tf ) ) {
		return wp_date( 'j', $ti ) . '–' . wp_date( 'j', $tf ) . ' ' . npc_mes( $ti ) . ' ' . wp_date( 'Y', $ti );
	}
	return wp_date( 'j', $ti ) . ' ' . npc_mes( $ti ) . ' – ' . wp_date( 'j', $tf ) . ' ' . npc_mes( $tf ) . ' ' . wp_date( 'Y', $tf );
}

/** Adónde lleva un evento: la nota de NPC si existe; si no, el enlace oficial. */
function npc_ev_destino( $id ) {
	$nota = (int) get_post_meta( $id, 'npc_ev_nota', true );
	if ( $nota && 'publish' === get_post_status( $nota ) ) {
		return array( get_permalink( $nota ), false );
	}
	$e = get_post_meta( $id, 'npc_ev_enlace', true );
	return $e ? array( $e, true ) : array( get_permalink( $id ), false );
}

/** Una fila de la agenda. */
function npc_ev_item( $p, $compacto = false ) {
	$id     = $p->ID;
	$ti     = strtotime( get_post_meta( $id, 'npc_ev_inicio', true ) . ' 12:00:00' );
	$local  = 'local' === get_post_meta( $id, 'npc_ev_ambito', true );
	$juego  = get_post_meta( $id, 'npc_ev_juego', true );
	$lugar  = get_post_meta( $id, 'npc_ev_lugar', true );
	$hora   = get_post_meta( $id, 'npc_ev_hora', true );
	list( $url, $externo ) = npc_ev_destino( $id );
	$hoy    = wp_date( 'Y-m-d' );
	$en_vivo = get_post_meta( $id, 'npc_ev_inicio', true ) <= $hoy;
	$meta   = array_filter( array( $juego, $lugar, $compacto ? '' : $hora ) );
	printf(
		'<li class="ev%1$s" data-ambito="%2$s"><div class="fecha%3$s"><div class="mono">%4$s</div><div class="disp">%5$s</div></div><div><span class="ev-amb mono">%6$s%7$s</span><h3><a href="%8$s"%9$s>%10$s</a></h3><span class="meta">%11$s</span>%12$s</div></li>',
		$local ? ' ev-local' : '',
		$local ? 'local' : 'internacional',
		$local ? ' fecha-local' : '',
		esc_html( npc_mes( $ti ) ),
		esc_html( wp_date( 'j', $ti ) ),
		$local ? 'Local · RD' : 'Internacional',
		$en_vivo ? ' · <b>En curso</b>' : '',
		esc_url( $url ),
		$externo ? ' target="_blank" rel="noopener nofollow"' : '',
		esc_html( get_the_title( $p ) ),
		esc_html( implode( ' · ', array_merge( array( npc_ev_rango( $id ) ), $meta ) ) ),
		( ! $compacto && has_excerpt( $p ) ) ? '<p>' . esc_html( get_the_excerpt( $p ) ) . '</p>' : ''
	);
}

/** Bloque «Agenda gamer» para la portada, el lateral y las secciones. Devuelve false si no hay eventos. */
function npc_agenda_bloque( $n = 5, $ambito = '', $etiqueta_titulo = 'h2', $id_titulo = 't-util' ) {
	$evs = npc_eventos( $n, $ambito );
	if ( ! $evs ) {
		return false;
	}
	printf( '<p class="mono kicker">%s</p>', 'local' === $ambito ? 'Lo que viene en RD' : 'Lo que viene, aquí y afuera' );
	printf( '<%1$s id="%2$s" class="disp">Agenda gamer</%1$s>', $etiqueta_titulo, esc_attr( $id_titulo ) ); // phpcs:ignore
	echo '<ul class="agenda-lista">';
	foreach ( $evs as $p ) {
		npc_ev_item( $p, true );
	}
	echo '</ul>';
	printf( '<a class="ver" href="%s">Ver la agenda completa →</a>', esc_url( get_post_type_archive_link( 'npc_evento' ) ) );
	return true;
}

// La agenda muestra todo lo que no ha terminado, en orden de fecha, sin paginar.
add_action( 'pre_get_posts', function ( $q ) {
	if ( ! is_admin() && $q->is_main_query() && $q->is_post_type_archive( 'npc_evento' ) ) {
		$q->set( 'posts_per_page', 200 );
		$q->set( 'meta_query', array(
			'relation' => 'AND',
			'inicio'   => array( 'key' => 'npc_ev_inicio', 'compare' => 'EXISTS' ),
			array( 'key' => 'npc_ev_fin', 'value' => wp_date( 'Y-m-d' ), 'compare' => '>=', 'type' => 'DATE' ),
		) );
		$q->set( 'orderby', array( 'inicio' => 'ASC' ) );
	}
}, 20 );

// La ficha de un evento lleva directo a la nota o al enlace oficial.
add_action( 'template_redirect', function () {
	if ( is_singular( 'npc_evento' ) ) {
		list( $url ) = npc_ev_destino( get_queried_object_id() );
		if ( $url && get_permalink() !== $url ) {
			wp_redirect( $url, 302 ); // phpcs:ignore
			exit;
		}
	}
} );

add_filter( 'wpseo_title', function ( $t ) {
	return is_post_type_archive( 'npc_evento' ) ? 'Agenda gamer: próximos eventos de esports y videojuegos - NPC Latino' : $t;
}, 30 );
add_filter( 'wpseo_metadesc', function ( $d ) {
	return is_post_type_archive( 'npc_evento' ) ? 'Torneos, ferias y presentaciones de videojuegos y esports en República Dominicana y el mundo, con fechas y enlaces oficiales.' : $d;
}, 30 );
