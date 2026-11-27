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

// nav: eased scroll (accelerates, then decelerates), animate the section you jump to, mark the section in view
(function () {
  var links = [].slice.call(document.querySelectorAll('.navbar a[href^="#"]'));
  if (!links.length) return;

  var root = document.documentElement;
  var DURATION = 1000;
  function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; } // easeInOutCubic

  var cancelScroll = null; // stops the running animation, if any

  function scrollToY(y) {
    if (cancelScroll) cancelScroll();
    var start = window.pageYOffset, dist = y - start, t0 = null, stopped = false;
    root.style.scrollBehavior = 'auto'; // our own easing, not the browser's
    function stop() {
      stopped = true;
      root.style.scrollBehavior = '';
      ['wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.removeEventListener(ev, stop); });
      cancelScroll = null;
    }
    // never fight the user: any manual scroll input ends the animation
    ['wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.addEventListener(ev, stop, { passive: true }); });
    cancelScroll = stop;
    function step(ts) {
      if (stopped) return;
      if (t0 === null) t0 = ts;
      var p = Math.min((ts - t0) / DURATION, 1);
      window.scrollTo(0, start + dist * ease(p));
      if (p < 1) { requestAnimationFrame(step); } else { stop(); }
    }
    requestAnimationFrame(step);
  }

  function play(target) {
    target.classList.remove('nav-anim');
    void target.offsetWidth; // restart the animation
    target.classList.add('nav-anim');
    setTimeout(function () { target.classList.remove('nav-anim'); }, 1400);
  }

  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      var hash = a.getAttribute('href');
      var target = document.querySelector(hash);
      if (!target) return;
      e.preventDefault();
      var navHeight = document.querySelector('.navbar').offsetHeight;
      var y = hash === '#home' ? 0 : target.getBoundingClientRect().top + window.pageYOffset - navHeight;
      var max = root.scrollHeight - window.innerHeight;
      scrollToY(Math.max(0, Math.min(y, max)));
      setTimeout(function () { play(target); }, DURATION * 0.55); // as the section arrives
      if (history.pushState) history.pushState(null, '', hash);
    });
  });

  if (!('IntersectionObserver' in window)) return;
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      links.forEach(function (a) { a.removeAttribute('aria-current'); });
      var a = byId[en.target.id];
      if (a) a.setAttribute('aria-current', 'true');
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  Object.keys(byId).forEach(function (id) {
    var el = document.getElementById(id);
    if (el) io.observe(el);
  });
})();
