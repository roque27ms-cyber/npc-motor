</div><!-- #contenido -->
<footer class="pie">
	<div class="wrap rejilla">
		<div>
			<?php
			$logo_id = get_theme_mod( 'custom_logo' );
			if ( $logo_id ) {
				echo wp_get_attachment_image( $logo_id, 'full', false, array( 'alt' => 'NPC Latino', 'style' => 'height:52px;width:auto' ) );
			} elseif ( npc_opcion( 'npc_logo_url' ) ) {
				printf( '<img src="%s" alt="NPC Latino" style="height:52px;width:auto" loading="lazy">', esc_url( npc_opcion( 'npc_logo_url' ) ) );
			}
			?>
			<p class="disp lema">#SoloParaGamers</p>
			<p><?php echo esc_html( npc_opcion( 'npc_pie_texto' ) ); ?></p>
		</div>
		<div class="boletin">
			<?php
			$mc = get_option( 'mc4wp', array() );
			if ( function_exists( 'mc4wp_show_form' ) && ! empty( $mc['api_key'] ) ) :
				?>
				<h2>Recibe lo más importante de la semana</h2>
				<?php mc4wp_show_form(); ?>
			<?php else : ?>
				<h2>Síguenos</h2>
				<p>Lo más importante de cada día, también en nuestras redes:</p>
				<p class="redes"><?php
				$enl = array();
				foreach ( npc_redes() as $nombre => $url ) {
					$enl[] = sprintf( '<a href="%s" target="_blank" rel="noopener me">%s</a>', esc_url( $url ), esc_html( $nombre ) );
				}
				echo implode( ' · ', $enl ); // phpcs:ignore
				?></p>
			<?php endif; ?>
		</div>
		<nav aria-label="Pie">
			<?php
			if ( has_nav_menu( 'pie' ) ) {
				wp_nav_menu( array( 'theme_location' => 'pie', 'container' => false, 'depth' => 1 ) );
			} else {
				echo '<ul>';
				if ( function_exists( 'mc4wp_show_form' ) && ! empty( $mc['api_key'] ) ) { // si el boletín ocupa «Síguenos», las redes van aquí
					foreach ( npc_redes() as $nombre => $url ) {
						printf( '<li><a href="%s" target="_blank" rel="noopener me">%s</a></li>', esc_url( $url ), esc_html( $nombre ) );
					}
				}
				foreach ( array( 'sobre-npc-latino' => 'Sobre NPC Latino', 'equipo' => 'Equipo', 'contactos' => 'Contacto', 'politica-de-privacidad' => 'Política de privacidad' ) as $slug => $txt ) {
					$p = get_page_by_path( $slug );
					if ( $p ) {
						printf( '<li><a href="%s">%s</a></li>', esc_url( get_permalink( $p ) ), esc_html( $txt ) );
					}
				}
				if ( npc_opcion( 'npc_correo' ) ) {
					printf( '<li><a href="mailto:%1$s">%1$s</a></li>', esc_attr( npc_opcion( 'npc_correo' ) ) );
				}
				echo '</ul>';
			}
			?>
		</nav>
	</div>
	<div class="wrap mono final">NPC Latino · npclatino.com · <?php echo esc_html( wp_date( 'Y' ) ); ?></div>
</footer>
<?php wp_footer(); ?>
</body>
</html>
