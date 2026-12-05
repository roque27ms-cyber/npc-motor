<?php
/**
 * Funciones de apoyo para las plantillas.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** IDs de notas ya mostradas en la portada, para no repetirlas. */
$GLOBALS['npc_mostradas'] = array();

function npc_marcar( $ids ) {
	foreach ( (array) $ids as $id ) {
		$GLOBALS['npc_mostradas'][] = (int) $id;
	}
}

/** Consulta de notas publicadas, sin repetir las que ya salieron. */
function npc_notas( $args = array() ) {
	$base = array(
		'post_type'           => 'post',
		'post_status'         => 'publish',
		'posts_per_page'      => 4,
		'ignore_sticky_posts' => true,
		'no_found_rows'       => true,
		'post__not_in'        => $GLOBALS['npc_mostradas'],
	);
	$q = new WP_Query( array_merge( $base, $args ) );
	npc_marcar( wp_list_pluck( $q->posts, 'ID' ) );
	return $q;
}

/** Categoría principal (la de Yoast si está marcada; si no, la más específica). */
function npc_categoria( $post = null ) {
	$post = get_post( $post );
	if ( ! $post ) {
		return null;
	}
	$prim = (int) get_post_meta( $post->ID, '_yoast_wpseo_primary_category', true );
	if ( $prim ) {
		$t = get_term( $prim, 'category' );
		if ( $t && ! is_wp_error( $t ) ) {
			return $t;
		}
	}
	$cats = get_the_category( $post->ID );
	if ( ! $cats ) {
		return null;
	}
	// Orden de preferencia: lo propio de NPC primero; «Noticias» al final.
	$orden = array( 'escena-latina', 'entrevista', 'opinion-gamer', 'guias', 'esports', 'eventos', 'videojuegos', 'streamers' );
	usort( $cats, function ( $a, $b ) use ( $orden ) {
		$pa = array_search( $a->slug, $orden, true );
		$pb = array_search( $b->slug, $orden, true );
		$pa = ( false === $pa ) ? ( 'noticias' === $a->slug ? 99 : 50 ) : $pa;
		$pb = ( false === $pb ) ? ( 'noticias' === $b->slug ? 99 : 50 ) : $pb;
		return $pa - $pb;
	} );
	return $cats[0];
}

/** Juego de la nota: su primera etiqueta. */
function npc_juego( $post = null ) {
	$tags = get_the_tags( get_post( $post ) );
	return ( $tags && ! is_wp_error( $tags ) ) ? $tags[0] : null;
}

/** Texto corto para la línea de metadatos: juego o categoría. */
function npc_contexto( $post = null ) {
	$j = npc_juego( $post );
	if ( $j ) {
		return $j->name;
	}
	$c = npc_categoria( $post );
	return $c ? $c->name : '';
}

/** Imagen destacada o un recuadro vacío del mismo tamaño. */
function npc_imagen( $post = null, $size = 'medium_large', $clase = '', $enlace = true ) {
	$post  = get_post( $post );
	$html  = '';
	$clase = trim( 'foto ' . $clase );
	if ( has_post_thumbnail( $post ) ) {
		$img_clase = ( false !== strpos( $clase, 'prioridad' ) ) ? 'npc-prioridad' : '';
		$html      = get_the_post_thumbnail( $post, $size, array( 'class' => $img_clase, 'alt' => esc_attr( get_the_title( $post ) ) ) );
	} else {
		$clase .= ' foto-vacia';
		$html   = '<span aria-hidden="true">NPC</span>';
	}
	if ( $enlace ) {
		return sprintf( '<a class="%s" href="%s" tabindex="-1" aria-hidden="true">%s</a>', esc_attr( $clase ), esc_url( get_permalink( $post ) ), $html );
	}
	return sprintf( '<div class="%s">%s</div>', esc_attr( $clase ), $html );
}

/** Chip de categoría enlazado. */
function npc_chip( $post = null, $azul = false ) {
	$c = npc_categoria( $post );
	if ( ! $c ) {
		return '';
	}
	return sprintf( '<a class="chip%s" href="%s">%s</a>', $azul ? ' chip-azul' : '', esc_url( get_category_link( $c ) ), esc_html( $c->name ) );
}

/** Datos del autor (usa PublishPress Authors si está activo). */
function npc_autor( $post = null ) {
	$post = get_post( $post );
	$d    = array( 'nombre' => '', 'enlace' => '', 'bio' => '', 'avatar' => '' );
	$autores = array();
	if ( function_exists( 'publishpress_authors_get_post_authors' ) ) {
		$autores = publishpress_authors_get_post_authors( $post->ID );
	} elseif ( function_exists( 'get_multiple_authors' ) ) {
		$autores = get_multiple_authors( $post->ID );
	}
	if ( $autores ) {
		if ( ! empty( $autores ) ) {
			$a           = $autores[0];
			$d['nombre'] = $a->display_name;
			$d['enlace'] = $a->link;
			$d['bio']    = $a->description;
			$d['avatar'] = method_exists( $a, 'get_avatar_url' ) ? $a->get_avatar_url( 96 ) : '';
			if ( is_array( $d['avatar'] ) ) {
				$d['avatar'] = $d['avatar']['url'] ?? '';
			}
		}
	}
	if ( ! $d['nombre'] ) {
		$uid         = (int) $post->post_author;
		$d['nombre'] = get_the_author_meta( 'display_name', $uid );
		$d['enlace'] = get_author_posts_url( $uid );
		$d['bio']    = get_the_author_meta( 'description', $uid );
		$d['avatar'] = get_avatar_url( $uid, array( 'size' => 96, 'default' => '404' ) );
	}
	return $d;
}

function npc_iniciales( $nombre ) {
	$partes = preg_split( '/\s+/', trim( (string) $nombre ) );
	$ini    = '';
	foreach ( array_slice( $partes, 0, 2 ) as $p ) {
		$ini .= mb_substr( $p, 0, 1 );
	}
	return mb_strtoupper( $ini ? $ini : 'N' );
}

/** Avatar con iniciales de respaldo. */
function npc_avatar_html( $autor ) {
	$ini = esc_html( npc_iniciales( $autor['nombre'] ) );
	if ( $autor['avatar'] ) {
		return sprintf(
			'<span class="avatar" aria-hidden="true">%s<img src="%s" alt="" width="64" height="64" loading="lazy" onerror="this.remove()"></span>',
			$ini,
			esc_url( $autor['avatar'] )
		);
	}
	return '<span class="avatar" aria-hidden="true">' . $ini . '</span>';
}

/** Minutos de lectura. */
function npc_lectura( $post = null ) {
	$texto = wp_strip_all_tags( get_post_field( 'post_content', get_post( $post ) ) );
	$n     = count( preg_split( '/\s+/u', $texto, -1, PREG_SPLIT_NO_EMPTY ) );
	return max( 1, (int) round( $n / 220 ) );
}

/** Mes corto en español para las fechas de «Para jugar». */
function npc_mes( $ts ) {
	$m = array( 'Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic' );
	return $m[ (int) wp_date( 'n', $ts ) - 1 ];
}

/** Enlace de un juego (etiqueta por nombre o slug; si no existe, la búsqueda). */
function npc_enlace_juego( $nombre ) {
	$t = get_term_by( 'name', $nombre, 'post_tag' );
	if ( ! $t ) {
		$t = get_term_by( 'slug', sanitize_title( $nombre ), 'post_tag' );
	}
	if ( $t && ! is_wp_error( $t ) ) {
		return get_tag_link( $t );
	}
	return home_url( '/?s=' . rawurlencode( $nombre ) );
}

/** Último video de un canal o lista de YouTube (por su RSS), con caché de 3 horas. */
function npc_youtube_ultimo( $fuente ) {
	$fuente = trim( (string) $fuente );
	if ( ! $fuente ) {
		return null;
	}
	$clave = 'npc_yt_' . md5( $fuente );
	$v     = get_transient( $clave );
	if ( false !== $v ) {
		return $v ? $v : null;
	}
	$param = ( 0 === strpos( $fuente, 'PL' ) ) ? 'playlist_id' : 'channel_id';
	$res   = wp_remote_get( 'https://www.youtube.com/feeds/videos.xml?' . $param . '=' . rawurlencode( $fuente ), array( 'timeout' => 6 ) );
	$v     = array();
	if ( ! is_wp_error( $res ) && 200 === wp_remote_retrieve_response_code( $res ) ) {
		$xml = @simplexml_load_string( wp_remote_retrieve_body( $res ) );
		if ( $xml && isset( $xml->entry[0] ) ) {
			$e   = $xml->entry[0];
			$yt  = $e->children( 'http://www.youtube.com/xml/schemas/2015' );
			$v   = array(
				'id'     => (string) $yt->videoId,
				'titulo' => (string) $e->title,
				'enlace' => 'https://www.youtube.com/watch?v=' . (string) $yt->videoId,
			);
		}
	}
	set_transient( $clave, $v, $v ? 3 * HOUR_IN_SECONDS : 30 * MINUTE_IN_SECONDS );
	return $v ? $v : null;
}

/** Ruta de migas: Inicio / Categoría / Juego. */
function npc_ruta( $post = null ) {
	$c = npc_categoria( $post );
	$j = npc_juego( $post );
	$h = '<nav class="ruta mono" aria-label="Ruta"><a href="' . esc_url( home_url( '/' ) ) . '">Inicio</a>';
	if ( $c ) {
		$h .= '<span aria-hidden="true">/</span><a href="' . esc_url( get_category_link( $c ) ) . '">' . esc_html( $c->name ) . '</a>';
	}
	if ( $j ) {
		$h .= '<span aria-hidden="true">/</span><a class="actual" href="' . esc_url( get_tag_link( $j ) ) . '">' . esc_html( $j->name ) . '</a>';
	}
	return $h . '</nav>';
}

/** Id de una categoría por su slug (0 si no existe). */
function npc_cat_id( $slug ) {
	$t = get_category_by_slug( $slug );
	return $t ? (int) $t->term_id : 0;
}

/** Enlace de una categoría por su slug. */
function npc_cat_enlace( $slug ) {
	$id = npc_cat_id( $slug );
	return $id ? get_category_link( $id ) : home_url( '/' );
}

/** Íconos SVG simples. */
function npc_icono( $nombre ) {
	$i = array(
		'buscar' => '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>',
		'menu'   => '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
		'play'   => '<svg width="34" height="34" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>',
		'wa'     => '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a9 9 0 0 1-13.4 7.9L3 21l1.2-4.5A9 9 0 1 1 21 12z"/></svg>',
		'enlace' => '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1"/><path d="M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1"/></svg>',
	);
	return $i[ $nombre ] ?? '';
}

/** Fila de noticia (lista de «Últimas noticias», archivos y búsqueda). */
function npc_fila( $post = null, $etiqueta = 'h3' ) {
	$post  = get_post( $post );
	$autor = npc_autor( $post );
	$exc   = has_excerpt( $post ) ? get_the_excerpt( $post ) : wp_trim_words( wp_strip_all_tags( $post->post_content ), 26, '…' );
	?>
	<article class="fila">
		<?php echo npc_imagen( $post ); // phpcs:ignore ?>
		<div class="texto">
			<<?php echo $etiqueta; // phpcs:ignore ?>><a href="<?php the_permalink( $post ); ?>"><?php echo esc_html( get_the_title( $post ) ); ?></a></<?php echo $etiqueta; // phpcs:ignore ?>>
			<p><strong><?php echo esc_html( wp_date( 'j M', get_post_timestamp( $post ) ) ); ?></strong> · <?php echo esc_html( $exc ); ?></p>
			<p class="firma mono"><?php echo esc_html( trim( npc_contexto( $post ) . ' · ' . $autor['nombre'], ' ·' ) ); ?></p>
		</div>
	</article>
	<?php
}

/** Tarjeta simple (foto + título + contexto). */
function npc_tarjeta( $post = null ) {
	$post = get_post( $post );
	?>
	<article class="card">
		<?php echo npc_imagen( $post ); // phpcs:ignore ?>
		<h3><a href="<?php the_permalink( $post ); ?>"><?php echo esc_html( get_the_title( $post ) ); ?></a></h3>
		<p class="meta" style="margin:0"><?php echo esc_html( npc_contexto( $post ) ); ?></p>
	</article>
	<?php
}

/**
 * Caja «Para jugar».
 * - Si hay notas con fecha de evento próxima (campo npc_fecha_evento, AAAA-MM-DD), las muestra
 *   como agenda con la fecha del evento.
 * - Si no, muestra guías recientes sin fecha (para no confundirlas con eventos).
 */
function npc_para_jugar( $n = 4, $excluir = array(), $etiqueta_titulo = 'h2', $id_titulo = 't-util' ) {
	$hoy = wp_date( 'Y-m-d' );
	$q   = new WP_Query( array(
		'post_type'           => 'post',
		'posts_per_page'      => $n,
		'no_found_rows'       => true,
		'ignore_sticky_posts' => true,
		'post__not_in'        => is_singular() ? array( get_the_ID() ) : array(),
		'meta_key'            => 'npc_fecha_evento',
		'orderby'             => 'meta_value',
		'order'               => 'ASC',
		'meta_query'          => array( array( 'key' => 'npc_fecha_evento', 'value' => $hoy, 'compare' => '>=', 'type' => 'DATE' ) ),
	) );
	$agenda = $q->have_posts();
	if ( ! $agenda ) {
		$q = new WP_Query( array(
			'post_type'           => 'post',
			'posts_per_page'      => $n,
			'no_found_rows'       => true,
			'ignore_sticky_posts' => true,
			'cat'                 => npc_cat_id( 'guias' ),
			'post__not_in'        => $excluir,
		) );
	}
	if ( ! $q->have_posts() ) {
		return;
	}
	npc_marcar( wp_list_pluck( $q->posts, 'ID' ) );
	printf( '<p class="mono kicker">%s</p>', $agenda ? 'Fechas y horarios que vienen' : 'Guías y trucos' );
	printf( '<%1$s id="%2$s" class="disp">Para jugar</%1$s>', $etiqueta_titulo, esc_attr( $id_titulo ) ); // phpcs:ignore
	echo '<ul>';
	foreach ( $q->posts as $p ) {
		if ( $agenda ) {
			$ts    = strtotime( get_post_meta( $p->ID, 'npc_fecha_evento', true ) . ' 12:00:00' );
			$badge = sprintf( '<div class="fecha"><div class="mono">%s</div><div class="disp">%s</div></div>', esc_html( npc_mes( $ts ) ), esc_html( wp_date( 'd', $ts ) ) );
		} else {
			$badge = '<div class="fecha guia" aria-hidden="true"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3"/><circle cx="16" cy="11.5" r="1" fill="currentColor"/><circle cx="18" cy="13.5" r="1" fill="currentColor"/></svg><div class="mono">Guía</div></div>';
		}
		printf(
			'<li>%s<div><h3><a href="%s">%s</a></h3><span class="meta">%s</span></div></li>',
			$badge, // phpcs:ignore
			esc_url( get_permalink( $p ) ),
			esc_html( get_the_title( $p ) ),
			esc_html( npc_contexto( $p ) )
		);
	}
	echo '</ul>';
}

// Fecha del evento (la escribe el motor cuando la nota trae una fecha concreta).
add_action( 'init', function () {
	register_post_meta( 'post', 'npc_fecha_evento', array(
		'type'              => 'string',
		'single'            => true,
		'show_in_rest'      => true,
		'sanitize_callback' => function ( $v ) {
			return preg_match( '/^\d{4}-\d{2}-\d{2}$/', (string) $v ) ? $v : '';
		},
		'auth_callback'     => function () {
			return current_user_can( 'edit_posts' );
		},
	) );
} );

/** Menú de respaldo si no hay uno asignado: las secciones principales. */
function npc_menu_respaldo() {
	$secciones = array(
		'escena-latina' => 'Escena latina',
		'esports'       => 'Esports',
		'noticias'      => 'Noticias',
		'guias'         => 'Guías',
		'entrevista'    => 'Entrevistas',
		'opinion-gamer' => 'Opinión',
	);
	echo '<ul>';
	foreach ( $secciones as $slug => $txt ) {
		$id = npc_cat_id( $slug );
		if ( $id ) {
			$actual = ( is_category( $id ) ) ? ' class="current-menu-item"' : '';
			printf( '<li%s><a href="%s">%s</a></li>', $actual, esc_url( get_category_link( $id ) ), esc_html( $txt ) ); // phpcs:ignore
		}
	}
	echo '</ul>';
}

/** [npc_equipo]: tarjetas con las personas que escriben en NPC Latino. */
add_shortcode( 'npc_equipo', function () {
	$personas = array();
	if ( function_exists( 'publishpress_authors_get_all_authors' ) ) {
		foreach ( (array) publishpress_authors_get_all_authors( array( 'hide_empty' => true ) ) as $a ) {
			if ( 'npc' === $a->slug ) {
				continue;
			}
			$personas[] = array(
				'nombre' => $a->display_name,
				'enlace' => $a->link,
				'bio'    => $a->description,
				'avatar' => method_exists( $a, 'get_avatar_url' ) ? $a->get_avatar_url( 128 ) : '',
			);
		}
	} else {
		foreach ( get_users( array( 'role__in' => array( 'administrator', 'editor', 'author' ), 'has_published_posts' => array( 'post' ) ) ) as $u ) {
			if ( 'NPC' === $u->user_login ) {
				continue;
			}
			$personas[] = array(
				'nombre' => $u->display_name,
				'enlace' => get_author_posts_url( $u->ID ),
				'bio'    => get_the_author_meta( 'description', $u->ID ),
				'avatar' => get_avatar_url( $u->ID, array( 'size' => 128, 'default' => '404' ) ),
			);
		}
	}
	if ( ! $personas ) {
		return '';
	}
	$h = '<div class="equipo">';
	foreach ( $personas as $p ) {
		if ( is_array( $p['avatar'] ) ) {
			$p['avatar'] = $p['avatar']['url'] ?? '';
		}
		$h .= '<a class="persona" href="' . esc_url( $p['enlace'] ) . '">' . npc_avatar_html( $p ) . '<strong>' . esc_html( $p['nombre'] ) . '</strong>';
		$h .= ( $p['bio'] && false === stripos( $p['bio'], 'lorem ipsum' ) ) ? '<span>' . esc_html( wp_trim_words( $p['bio'], 24 ) ) . '</span>' : '<span>Ver sus notas →</span>';
		$h .= '</a>';
	}
	return $h . '</div>';
} );
