/* Floral Charm guide pages: menu, frosted bar, phone order bar, reveal, Motion switch. Our own code, no library. */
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
})(document, window);
