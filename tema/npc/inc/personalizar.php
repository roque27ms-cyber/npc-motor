<?php
/**
 * Ajustes editables desde Apariencia → Personalizar → «NPC Latino».
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

function npc_opciones_por_defecto() {
	return array(
		'npc_logo_url'      => 'https://npclatino.com/wp-content/uploads/2024/02/Asset-2.png',
		'npc_lema_h1'       => 'Noticias de videojuegos y esports en Latinoamérica',
		'npc_juegos'        => 'Street Fighter 6, Tekken 8, Smash Bros., League of Legends, Valorant, Free Fire, CoD Mobile, Fortnite, Pokémon GO, GTA 6, Counter-Strike 2, Minecraft, Roblox, EA Sports FC',
		'npc_instagram'     => 'https://www.instagram.com/npclatino/',
		'npc_facebook'      => 'https://www.facebook.com/npclatino/',
		'npc_x'             => 'https://x.com/npclatino',
		'npc_tiktok'        => 'https://www.tiktok.com/@npclatinooficial',
		'npc_yt_fuente'     => 'UCVvGRyxEO5E86rmUKCzcm5g',
		'npc_yt_canal'      => 'https://www.youtube.com/channel/UCVvGRyxEO5E86rmUKCzcm5g',
		'npc_podcast2_url'  => 'https://www.youtube.com/results?search_query=NPC+Podcast+Caribe%C3%B1o+Gamer',
		'npc_documental'    => '',
		'npc_correo'        => 'medios@npclatino.com',
		'npc_pie_texto'     => 'Noticias de videojuegos y esports para la comunidad latina, desde República Dominicana.',
	);
}

function npc_opcion( $clave ) {
	$d = npc_opciones_por_defecto();
	return get_theme_mod( $clave, $d[ $clave ] ?? '' );
}

add_action( 'customize_register', function ( $wp ) {
	$wp->add_section( 'npc', array( 'title' => 'NPC Latino', 'priority' => 30 ) );
	$campos = array(
		'npc_logo_url'     => array( 'Logo para fondo oscuro (URL), si no hay logo personalizado', 'url' ),
		'npc_lema_h1'      => array( 'Frase principal de la portada', 'text' ),
		'npc_juegos'       => array( 'Juegos de la barra «Por juego» (separados por coma)', 'textarea' ),
		'npc_instagram'    => array( 'Enlace de Instagram', 'url' ),
		'npc_facebook'     => array( 'Enlace de Facebook', 'url' ),
		'npc_x'            => array( 'Enlace de X', 'url' ),
		'npc_tiktok'       => array( 'Enlace de TikTok', 'url' ),
		'npc_yt_fuente'    => array( 'YouTube: ID del canal (UC…) o de la lista (PL…) para el último episodio', 'text' ),
		'npc_yt_canal'     => array( 'Enlace de «De Tú a Tú Podcast»', 'url' ),
		'npc_podcast2_url' => array( 'Enlace de «NPC Podcast» (Caribeño Gamer)', 'url' ),
		'npc_documental'   => array( 'Enlace del Documental Smash Bros RD', 'url' ),
		'npc_correo'       => array( 'Correo de contacto', 'email' ),
		'npc_pie_texto'    => array( 'Texto del pie', 'textarea' ),
	);
	$d = npc_opciones_por_defecto();
	foreach ( $campos as $id => $c ) {
		$san = 'sanitize_text_field';
		if ( 'url' === $c[1] ) {
			$san = 'esc_url_raw';
		} elseif ( 'email' === $c[1] ) {
			$san = 'sanitize_email';
		} elseif ( 'textarea' === $c[1] ) {
			$san = 'sanitize_textarea_field';
		}
		$wp->add_setting( $id, array( 'default' => $d[ $id ], 'sanitize_callback' => $san ) );
		$wp->add_control( $id, array( 'label' => $c[0], 'section' => 'npc', 'type' => $c[1] ) );
	}
} );

/** Redes de NPC (nombre visible => clave de la opción), en el orden en que se muestran. */
function npc_redes() {
	$redes = array();
	foreach ( array( 'Instagram' => 'npc_instagram', 'TikTok' => 'npc_tiktok', 'Facebook' => 'npc_facebook', 'X' => 'npc_x', 'YouTube' => 'npc_yt_canal' ) as $nombre => $clave ) {
		$url = npc_opcion( $clave );
		if ( $url ) {
			$redes[ $nombre ] = $url;
		}
	}
	return $redes;
}
