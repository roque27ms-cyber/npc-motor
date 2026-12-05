<?php
/**
 * Página no encontrada.
 */
get_header();
?>
<main class="wrap vacio">
	<p class="mono kicker" style="color:var(--naranja-texto)">Error 404</p>
	<h1 class="disp">Game over</h1>
	<p style="font-size:18px;color:var(--texto-2)">Esta página no existe o cambió de lugar. Busca lo que querías leer:</p>
	<form role="search" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>" style="display:flex;gap:10px;max-width:560px;margin:24px auto 0">
		<label class="sr" for="npc-s3">Buscar</label>
		<input id="npc-s3" type="search" name="s" style="flex:1;min-height:46px;border-radius:10px;border:1.5px solid var(--noche);padding:0 14px;font:inherit">
		<button type="submit" class="btn-ig" style="border:none;cursor:pointer;font:inherit;font-weight:700">Buscar</button>
	</form>
	<p style="margin-top:28px"><a class="ver" href="<?php echo esc_url( home_url( '/' ) ); ?>">← Volver a la portada</a></p>
</main>
<?php
get_footer();
