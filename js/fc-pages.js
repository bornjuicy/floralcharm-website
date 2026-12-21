/* Floral Charm guide pages: menu, frosted bar, phone order bar, reveal, Motion switch, tap petals + chime with a sound switch
   (the same effect as the homepage, rule card: a tap gives a petal burst and a chime, with a sound switch). Our own code, no library. */
(function (d, w) {
  var R = d.documentElement, KEY = 'fc4-calm';
  /* reveal: transform/opacity only */
  var rvs = [].slice.call(d.querySelectorAll('.rv'));
  if ('IntersectionObserver' in w) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -6% 0px' });
    rvs.forEach(function (e) { io.observe(e); });
  } else { rvs.forEach(function (e) { e.classList.add('in'); }); }
  /* menu sheet (phones) */
  var btn = d.getElementById('menuBtn'), sheet = d.getElementById('sheet');
  function setMenu(open) { sheet.classList.toggle('open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); }
  if (btn && sheet) {
    btn.addEventListener('click', function () { setMenu(!sheet.classList.contains('open')); });
    sheet.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }
  /* menu turns solid once the page moves; the order bar shows after the first screen */
  var nav = d.getElementById('nav'), bar = d.getElementById('bar'), hero = d.querySelector('.phero'), q = 0;
  function onScroll() {
    q = 0;
    var y = w.scrollY || w.pageYOffset || 0;
    if (nav) nav.classList.toggle('solid', y > 24);
    if (bar && hero) {
      var on = hero.getBoundingClientRect().bottom < (w.innerHeight || 0) * 0.5;
      if (on !== bar.classList.contains('show')) { bar.classList.toggle('show', on); bar.setAttribute('aria-hidden', on ? 'false' : 'true'); [].forEach.call(bar.querySelectorAll('a'), function (a) { a.tabIndex = on ? 0 : -1; }); }
    }
  }
  w.addEventListener('scroll', function () { if (!q) q = requestAnimationFrame(onScroll); }, { passive: true });
  onScroll();
  /* Motion switch: the same choice as on the homepage (stored on this device) */
  var mot = d.getElementById('mot');
  function paint() { var calm = R.classList.contains('calm'); if (mot) { mot.setAttribute('aria-pressed', calm ? 'false' : 'true'); mot.textContent = 'Motion: ' + (calm ? 'off' : 'on'); } if (calm) rvs.forEach(function (e) { e.classList.add('in'); }); }
  if (mot) mot.addEventListener('click', function () { var calm = !R.classList.contains('calm'); R.classList.toggle('calm', calm); try { localStorage.setItem(KEY, calm ? '1' : '0'); } catch (e) {} paint(); });
  paint();
  /* tap: petal burst + soft chime; the sound switch is in the nav (desktop) and the footer, stored as on the homepage */
  var soundOn = true, ac = null, rm = false;
  try { soundOn = localStorage.getItem('fc4-sound') !== '0'; } catch (e) {}
  try { rm = w.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
  var snds = [].slice.call(d.querySelectorAll('[data-snd]'));
  function setSnd() { snds.forEach(function (b) { b.setAttribute('aria-pressed', soundOn ? 'true' : 'false'); if (b.id === 'snd') b.setAttribute('aria-label', 'Tap sound: ' + (soundOn ? 'on' : 'off')); else b.textContent = 'Tap sound: ' + (soundOn ? 'on' : 'off'); }); }
  function chime(v) {
    if (!soundOn) return;
    try {
      ac = ac || new (w.AudioContext || w.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume();
      var t = ac.currentTime;
      [[1046.5, 1], [1568, .55], [2093, .25]].forEach(function (f, i) { var s = ac.createOscillator(), g = ac.createGain(); s.type = 'sine'; s.frequency.value = f[0]; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.05 * f[1] * (v || 1), t + .012 + i * .01); g.gain.exponentialRampToValueAtTime(.0001, t + .9); s.connect(g); g.connect(ac.destination); s.start(t); s.stop(t + 1); });
    } catch (e) {}
  }
  function burst(x, y) {
    if (R.classList.contains('calm') || !d.body.animate) return;
    var n = rm ? 4 : 8;
    for (var i = 0; i < n; i++) {
      var p = d.createElement('i'); p.className = 'pt'; p.setAttribute('aria-hidden', 'true'); d.body.appendChild(p);
      var a = Math.random() * Math.PI * 2, r = (rm ? 22 : 46) + Math.random() * (rm ? 14 : 46), s = .7 + Math.random() * .6, rot = (Math.random() * 2 - 1) * 220, dx = Math.cos(a) * r, dy = Math.sin(a) * r + (rm ? 6 : 28);
      var an = p.animate([{ transform: 'translate3d(' + (x - 7) + 'px,' + (y - 9) + 'px,0) scale(' + (s * .4) + ') rotate(0deg)', opacity: 1 }, { transform: 'translate3d(' + (x - 7 + dx) + 'px,' + (y - 9 + dy) + 'px,0) scale(' + s + ') rotate(' + rot + 'deg)', opacity: 0 }], { duration: rm ? 700 : 950 + Math.random() * 350, easing: 'cubic-bezier(.2,.7,.3,1)', fill: 'forwards' });
      an.onfinish = (function (el) { return function () { el.remove(); }; })(p);
    }
  }
  setSnd();
  snds.forEach(function (b) { b.addEventListener('click', function () { soundOn = !soundOn; try { localStorage.setItem('fc4-sound', soundOn ? '1' : '0'); } catch (e) {} setSnd(); if (soundOn) chime(1.2); }); });
  d.addEventListener('click', function (e) {
    var t = e.target, ctl = t.closest && t.closest('a,button,summary'), x = e.clientX, y = e.clientY;
    if (!x && !y && t.getBoundingClientRect) { var rc = t.getBoundingClientRect(); x = rc.left + rc.width / 2; y = rc.top + rc.height / 2; }
    if (ctl && ctl.hasAttribute('data-snd')) return;   /* the sound switch plays its own confirmation */
    burst(x, y); chime(ctl ? 1 : .8);
  });
})(document, window);
