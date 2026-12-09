// nav tabs and the i in firmo blinking gray at random
// "init" is the hero plus the highlights. without js, every section stays visible.
(function () {
  var root = document.documentElement;
  var ids = ['home', 'portfolio', 'about', 'how-i-code', 'experience', 'faq'];
  var panels = {
    home: [document.getElementById('home'), document.querySelector('section.values')],
    portfolio: [document.getElementById('portfolio')],
    about: [document.getElementById('about')],
    'how-i-code': [document.getElementById('how-i-code')],
    experience: [document.getElementById('experience')],
    faq: [document.getElementById('faq')]
  };
  var links = [].slice.call(document.querySelectorAll('a[href^="#"]'));
  var navLinks = [].slice.call(document.querySelectorAll('.navbar a[href^="#"]'));
  if (!navLinks.length) return;

  function play(el) {
    el.classList.remove('nav-anim');
    void el.offsetWidth; // restart the animation
    el.classList.add('nav-anim');
    setTimeout(function () { el.classList.remove('nav-anim'); }, 1400);
  }

  function show(id, animate) {
    if (ids.indexOf(id) < 0) id = 'home';
    ids.forEach(function (k) {
      panels[k].forEach(function (el) {
        if (!el) return;
        el.hidden = k !== id;
        if (k === id && animate) play(el);
      });
    });
    navLinks.forEach(function (a) {
      if (a.getAttribute('href') === '#' + id) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    root.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    root.style.scrollBehavior = '';
  }

  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      var id = a.getAttribute('href').slice(1);
      if (ids.indexOf(id) < 0) return;
      e.preventDefault();
      show(id, true);
      if (history.pushState) history.pushState(null, '', '#' + id);
    });
  });

  window.addEventListener('popstate', function () { show(location.hash.slice(1), false); });
  show(location.hash.slice(1), false);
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
