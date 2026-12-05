(function () {
  // Abrir y cerrar el buscador y el menú del celular.
  document.querySelectorAll('[data-npc-abre]').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = document.getElementById(b.getAttribute('data-npc-abre'));
      if (!el) return;
      var abierto = el.classList.toggle('abierto');
      b.setAttribute('aria-expanded', abierto ? 'true' : 'false');
      if (abierto) { var i = el.querySelector('input'); if (i) i.focus(); }
    });
  });
  // Copiar el enlace de la nota.
  document.querySelectorAll('[data-npc-copiar]').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-npc-copiar');
      var listo = function () { b.setAttribute('aria-label', 'Enlace copiado'); b.style.borderColor = '#FF5400'; };
      if (navigator.clipboard) { navigator.clipboard.writeText(url).then(listo); } else { listo(); }
    });
  });
  // Video de YouTube: se carga solo al tocar «reproducir» (la portada pesa menos).
  document.querySelectorAll('[data-npc-video]').forEach(function (c) {
    var b = c.querySelector('.play');
    if (!b) return;
    b.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + c.getAttribute('data-npc-video') + '?autoplay=1&rel=0';
      f.title = b.getAttribute('aria-label') || 'Video de YouTube';
      f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      f.allowFullscreen = true;
      c.innerHTML = '';
      c.appendChild(f);
    });
  });
})();
