<!doctype html>
<html <?php language_attributes(); ?>>
<head>
<meta charset="<?php bloginfo( 'charset' ); ?>">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B1B3A">
<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="saltar sr" href="#contenido">Ir al contenido</a>
<header class="cabecera">
	<div class="wrap">
		<a class="logo" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="NPC Latino, inicio">
			<?php
			$logo_id = get_theme_mod( 'custom_logo' );
			if ( $logo_id ) {
				echo wp_get_attachment_image( $logo_id, 'full', false, array( 'alt' => 'NPC Latino', 'loading' => 'eager' ) );
			} elseif ( npc_opcion( 'npc_logo_url' ) ) {
				printf( '<img src="%s" alt="NPC Latino" width="160" height="48" loading="eager">', esc_url( npc_opcion( 'npc_logo_url' ) ) );
			} else {
				echo '<span class="logo-texto">NPC Latino</span>';
			}
			?>
		</a>
		<nav class="menu-principal" aria-label="Secciones">
			<?php
			wp_nav_menu( array(
				'theme_location' => 'primary_menu',
				'container'      => false,
				'depth'          => 1,
				'fallback_cb'    => 'npc_menu_respaldo',
			) );
			?>
		</nav>
		<div class="acciones">
			<button type="button" class="btn-icono" data-npc-abre="buscador" aria-controls="buscador" aria-expanded="false" aria-label="Buscar"><?php echo npc_icono( 'buscar' ); // phpcs:ignore ?></button>
			<a class="btn-ig" href="<?php echo esc_url( npc_opcion( 'npc_instagram' ) ); ?>" target="_blank" rel="noopener">Síguenos en Instagram</a>
			<button type="button" class="btn-icono btn-menu" data-npc-abre="tira-menu" aria-controls="tira-menu" aria-expanded="false" aria-label="Abrir menú"><?php echo npc_icono( 'menu' ); // phpcs:ignore ?></button>
		</div>
	</div>
	<div class="buscador" id="buscador">
		<div class="wrap">
			<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>">
				<label class="sr" for="npc-s">Buscar en NPC Latino</label>
				<input id="npc-s" type="search" name="s" placeholder="Busca un juego, un jugador o un torneo" value="<?php echo esc_attr( get_search_query() ); ?>">
				<button type="submit">Buscar</button>
			</form>
		</div>
	</div>
</header>
<nav class="tira-menu" id="tira-menu" aria-label="Secciones">
	<?php
	wp_nav_menu( array(
		'theme_location' => 'primary_menu',
		'container'      => false,
		'depth'          => 1,
		'fallback_cb'    => 'npc_menu_respaldo',
	) );
	?>
</nav>
<div id="contenido">
