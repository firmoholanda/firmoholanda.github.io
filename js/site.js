// the i in firmo blinks gray at random; nav: eased scroll (accelerates, then decelerates), animate the section you jump to, mark the section in view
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

// the i in "firmo" blinks gray now and then, and every so often turns yellow for a moment.
// each one keeps its own random clock. always runs, even with reduced motion on (his choice).
(function () {
  function rand(a, b) { return a + Math.random() * (b - a); }
  [].slice.call(document.querySelectorAll('.y')).forEach(function (el) {
    // an episode is a list of [class, ms] steps: a gray blink (a quarter of them stutter, like a bad bulb)
    // or, one time in five, a slow yellow moment
    function episode() {
      var r = Math.random();
      if (r < 0.2) return [['gold', rand(700, 1300)]];
      if (r < 0.4) return [['off', 70], ['', 70], ['off', rand(110, 200)]];
      return [['off', rand(120, 320)]];
    }
    function blink() {
      var steps = document.hidden ? [] : episode();
      (function run(i) {
        el.classList.remove('off', 'gold');
        if (i === steps.length) return setTimeout(blink, rand(1200, 5200));
        if (steps[i][0]) el.classList.add(steps[i][0]);
        setTimeout(function () { run(i + 1); }, steps[i][1]);
      })(0);
    }
    setTimeout(blink, rand(600, 2400));
  });
})();

// easter egg: click the i in the hero and the light bulb switches on, warming the whole page from the i.
// click again to switch it off, or it goes off by itself after a few seconds.
(function () {
  var el = document.querySelector('.hero .y');
  if (!el) return;
  var root = document.documentElement, timer = null;
  function off() {
    clearTimeout(timer);
    root.classList.remove('bulb');
    el.classList.remove('lit');
  }
  el.addEventListener('click', function () {
    if (root.classList.contains('bulb')) return off();
    var r = el.getBoundingClientRect();
    root.style.setProperty('--bulb-x', (r.left + r.width / 2) + 'px');
    root.style.setProperty('--bulb-y', (r.top + r.height / 2) + 'px');
    root.classList.add('bulb');
    el.classList.add('lit');
    timer = setTimeout(off, 3200);
  });
})();
