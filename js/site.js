// pause/play control for autoplaying demo videos; respects reduced-motion
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.tile-img video').forEach(function (v) {
    var wrap = v.parentElement;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'vid-toggle';
    function sync() { btn.textContent = v.paused ? 'play' : 'pause'; btn.setAttribute('aria-label', (v.paused ? 'play ' : 'pause ') + (v.getAttribute('aria-label') || 'video')); }
    if (reduce) { v.removeAttribute('autoplay'); v.pause(); }
    btn.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      if (v.paused) { v.play(); } else { v.pause(); }
    });
    v.addEventListener('play', sync); v.addEventListener('pause', sync);
    wrap.appendChild(btn); sync();
  });
})();
