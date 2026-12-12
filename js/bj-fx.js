/* Click effects: our own code. Lettering = glyph outlines of "Dela Gothic One" (c) 2020 The Dela Gothic Project Authors, SIL Open Font License 1.1. */
(function () {
  "use strict";
  if (window.BJFX) return;
  const TAU = Math.PI * 2;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const rnd = (a = 1, b) => (b === undefined ? Math.random() * a : a + Math.random() * (b - a));
  const out = t => 1 - (1 - t) ** 3, inn = t => t * t * t;
  const back = t => 1 + 2.70158 * (t - 1) ** 3 + 1.70158 * (t - 1) ** 2;

  /* brand palette: paper, mango shade, navy line, lime accent */
  const P = { fill: "#FBF5E6", shade: "#FFB627", line: "#24213A", accent: "#7DBB3C", halo: "#FBF5E6" };

  /* ---------- spring: overshoot and settle ---------- */
  function Spring(x, k, d) { this.x = x; this.v = 0; this.to = x; this.k = k || 420; this.d = d || 14; }
  Spring.prototype.step = function (dt) {
    for (let n = Math.max(1, Math.ceil(dt / 0.008)), h = dt / n; n--;) { this.v += (-this.k * (this.x - this.to) - this.d * this.v) * h; this.x += this.v * h; }
    return this.x;
  };

  /* ---------- reduced motion ---------- */
  const mq = window.matchMedia ? matchMedia("(prefers-reduced-motion: reduce)") : null;
  let calm = !!(mq && mq.matches), enabled = true, wordsOn = true, sizeOpt = 1;
  // effect size: a number (0.6 = 60%), or { phone: 0.6, desktop: 1 } where phone means a viewport under 480 px wide
  const sizeNow = () => { const v = typeof sizeOpt === "object" && sizeOpt ? (innerWidth < 480 ? sizeOpt.phone : sizeOpt.desktop) : sizeOpt; const n = +v; return n > 0 ? Math.min(2, Math.max(0.3, n)) : 1; };
  let cur = { k: 1, ox: 0, oy: 0 };   // the scale and its anchor for effects being added right now
  try { mq && mq.addEventListener && mq.addEventListener("change", e => { calm = e.matches; }); } catch (e) {}
  const live = () => enabled && !calm;

  /* ---------- one canvas over the page ---------- */
  let cv = null, g = null, dpr = 1, W = 0, H = 0;
  function ensure() {
    if (cv || !document.body) return !!cv;
    cv = document.createElement("canvas"); cv.className = "bjfx-layer"; cv.setAttribute("aria-hidden", "true");
    cv.style.cssText = "position:fixed;left:0;top:0;width:100vw;height:100vh;pointer-events:none;z-index:2147483000;visibility:hidden;contain:strict";
    document.body.appendChild(cv); g = cv.getContext("2d"); size(); return true;
  }
  function size() {
    dpr = Math.min(2, window.devicePixelRatio || 1); W = innerWidth; H = innerHeight;
    if (cv) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cv.style.width = W + "px"; cv.style.height = H + "px"; }
  }
  addEventListener("resize", () => { if (cv) size(); });

  /* ---------- the clock: one rAF loop that sleeps when idle ---------- */
  const fx = [], movers = new Set(), timers = [];
  let running = false, last = 0, now = 0, gen = 0, lastWall = 0;
  const perf = { frames: 0, sum: 0, worst: 0, over20: 0, list: [] };
  function later(ms, f) { timers.push({ at: now + ms / 1000, f, born: performance.now() }); kick(); armWatch(); }
  // one loop at a time; if frames stalled (background tab), the next kick starts a fresh loop and the old one stops itself
  function kick() { const n = performance.now(); if (running && n - lastWall < 300) return; running = true; const my = ++gen; last = lastWall = n; requestAnimationFrame(ms => loop(ms, my)); }
  function loop(ms, my) {
    if (my !== gen) return; lastWall = performance.now();
    const raw = ms - last; last = ms;
    const dt = clamp(raw / 1000, 0, 0.034);
    if (raw > 0 && raw < 1000) { perf.frames++; perf.sum += raw; if (raw > perf.worst) perf.worst = raw; if (raw > 20) perf.over20++; if (perf.list.length < 600) perf.list.push(raw); }
    now += dt;
    for (let i = timers.length - 1; i >= 0; i--) if (timers[i].at <= now) { const t = timers.splice(i, 1)[0]; try { t.f(); } catch (e) {} }
    movers.forEach(m => { try { m(dt); } catch (e) { movers.delete(m); } });
    draw(dt);
    if (!fx.length && !movers.size && !timers.length) { running = false; if (cv) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); cv.style.visibility = "hidden"; } return; }
    requestAnimationFrame(m => loop(m, my));
  }
  function draw(dt) {
    if (!cv) return;
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
    if (!fx.length) return;
    cv.style.visibility = "visible";
    const wall = performance.now();
    for (let i = fx.length - 1; i >= 0; i--) { const p = fx[i]; p.t += dt; if (p.t >= p.life || wall - p.born > 600) fx.splice(i, 1); }   // wall-clock limit too
    for (const p of fx) {
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.save(); g.lineJoin = g.lineCap = "round";
      if (p.hole) { const h = p.hole; g.beginPath(); g.rect(-50, -50, W + 100, H + 100); rrect(h.x, h.y, h.w, h.h, h.r || 0); g.clip("evenodd"); }
      if (p.k !== 1) { g.translate(p.ox, p.oy); g.scale(p.k, p.k); g.translate(-p.ox, -p.oy); }
      try { p.draw(p.t / p.life, p.t); } catch (e) {}
      g.restore();
    }
  }
  /* life in seconds; hole = {x,y,w,h} in viewport px: the control's own box, kept clear so effects sit behind it */
  function add(life, drawFn, hole, org) { if (!live() || !ensure()) return; fx.push({ t: 0, life: Math.min(life, 0.42), draw: drawFn, hole, born: performance.now(), k: cur.k, ox: org ? org.x : cur.ox, oy: org ? org.y : cur.oy }); kick(); armWatch(); }
  // a rounded rectangle as a sub-path (for the cut-out under pill buttons and rounded cards)
  function rrect(x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2));
    if (!r) { g.rect(x, y, w, h); return; }
    g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.arcTo(x + w, y, x + w, y + r, r); g.lineTo(x + w, y + h - r); g.arcTo(x + w, y + h, x + w - r, y + h, r);
    g.lineTo(x + r, y + h); g.arcTo(x, y + h, x, y + h - r, r); g.lineTo(x, y + r); g.arcTo(x, y, x + r, y, r); g.closePath();
  }
  // the element's own corner radius in px (first corner; % of the shorter side; 9999px pills clamp to half the height)
  function radiusOf(el, r) {
    try { const v = String(getComputedStyle(el).borderTopLeftRadius || "0").split(" ")[0]; const n = parseFloat(v) || 0; return /%$/.test(v) ? Math.min(r.width, r.height) * n / 100 : n; } catch (e) { return 0; }
  }
  /* watchdog: a plain timer clears anything older than 600 ms even if animation frames stall
     (background tab, frozen frame, busy main thread), so a stamp can never stay frozen on screen */
  let watchT = 0;
  const squashes = new Set();
  function wipe() { if (cv) { g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); cv.style.visibility = "hidden"; } }
  function armWatch() { if (!watchT) watchT = setTimeout(sweep, 650); }
  function sweep() {
    watchT = 0; const n = performance.now();
    for (let i = fx.length - 1; i >= 0; i--) if (n - fx[i].born > 600) fx.splice(i, 1);
    for (let i = timers.length - 1; i >= 0; i--) if (n - timers[i].born > 1500) timers.splice(i, 1);
    squashes.forEach(q => { if (n - q.st.born > 600) q.finish(); });
    if (!fx.length) wipe();
    if (fx.length || timers.length || squashes.size) armWatch();
  }
  function clearAll() { fx.length = 0; timers.length = 0; squashes.forEach(q => q.finish()); wipe(); }
  try { document.addEventListener("visibilitychange", clearAll); addEventListener("pagehide", clearAll); addEventListener("pageshow", clearAll); } catch (e) {}

  /* ---------- drawing helpers: two tones and a line ---------- */
  function blob(cs, lw, col) {
    const u = new Path2D(); for (const [x, y, r] of cs) if (r > 0.3) { u.moveTo(x + r, y); u.arc(x, y, r, 0, TAU); }
    g.save(); g.lineWidth = lw * 2; g.strokeStyle = P.line; g.stroke(u); g.restore();
    g.save(); g.clip(u); g.fillStyle = col ? col[1] : P.shade; g.fillRect(-1e4, -1e4, 2e4, 2e4);
    const r = cs[0] ? cs[0][2] : 8; g.translate(-r * 0.18, -r * 0.3); g.fillStyle = col ? col[0] : P.fill; g.fill(u); g.restore();
  }
  function shape(path, lw, off) {
    g.save(); g.lineWidth = lw * 2; g.strokeStyle = P.line; g.stroke(path); g.restore();
    g.save(); g.clip(path); g.fillStyle = P.shade; g.fillRect(-1e4, -1e4, 2e4, 2e4); g.translate(-off * 0.7, -off); g.fillStyle = P.fill; g.fill(path); g.restore();
  }

  /* ---------- the effects ---------- */
  // PUFF: lobes swell with overshoot, roll, and leave by shrinking (opacity never changes)
  function puff(x, y, o = {}) {
    const n = o.n || 5, size = o.size || 11, vx = o.vx || 0, vy = o.vy == null ? -16 : o.vy, life = o.life || 0.38, sp = o.spread || 1;
    const lobes = [{ a: 0, d: 0, r: size, s: 1 }].concat(Array.from({ length: n }, (_, i) => ({ a: i / n * TAU + rnd(0.6), d: rnd(0.3, 0.9) * size * sp, r: rnd(0.55, 1) * size, s: rnd(0.6, 1.3) })));
    add(life, (k, t) => {
      const grow = back(clamp(t / 0.12)), die = 1 - inn(clamp((k - 0.45) / 0.55)), px = x + vx * out(k) * life, py = y + vy * out(k) * life;
      blob(lobes.map(l => [px + Math.cos(l.a + t * 2 * l.s) * l.d * (0.5 + out(k)), py + Math.sin(l.a + t * 2 * l.s) * l.d * (0.5 + out(k)), l.r * grow * die]), 1.4, o.col);
    }, o.hole);
  }
  // BURST: lime needles, a mango star, a paper star on top; it leaves by its points thinning
  function burst(x, y, o = {}) {
    const r = o.r || 44, spikes = o.spikes || 12, life = o.life || 0.34;
    const j = Array.from({ length: spikes * 2 }, (_, i) => (i % 2 ? rnd(0.36, 0.5) : rnd(0.78, 1.15))), rot = rnd(TAU);
    const pins = Array.from({ length: 8 }, (_, i) => ({ a: i / 8 * TAU + rnd(0.5), l: rnd(1.25, 1.7), w: rnd(0.035, 0.06) }));
    const star = (R, turn, inner) => { const p = new Path2D(); j.forEach((m, i) => { const a = rot + turn + i / j.length * TAU, rr = R * (i % 2 ? m * inner : m); p[i ? "lineTo" : "moveTo"](x + Math.cos(a) * rr, y + Math.sin(a) * rr); }); p.closePath(); return p; };
    add(life, k => {
      const R = r * out(clamp(k / 0.28)), hollow = 1 + inn(clamp((k - 0.3) / 0.7)) * 1.3, r0 = R * 0.6 * Math.min(1.9, hollow);
      g.fillStyle = P.accent; g.beginPath();
      for (const n of pins) { const l = R * n.l; if (l <= r0) continue; g.moveTo(x + Math.cos(n.a - n.w) * r0, y + Math.sin(n.a - n.w) * r0); g.lineTo(x + Math.cos(n.a) * l, y + Math.sin(n.a) * l); g.lineTo(x + Math.cos(n.a + n.w) * r0, y + Math.sin(n.a + n.w) * r0); }
      g.fill();
      const big = star(R * 1.16, 0.19, hollow); g.fillStyle = P.shade; g.fill(big); g.strokeStyle = P.line; g.lineWidth = 1.3; g.stroke(big);
      shape(star(R * 0.84, 0, hollow), 1.4, 3);
    }, o.hole);
  }
  // WEDGES: little lime arrowheads that point at the thing and fly off it
  function wedges(x, y, o = {}) {
    const n = o.n || 3, r = o.r || 14, len = o.len || 9, dir = o.dir == null ? -0.9 : o.dir, fan = o.fan || 0.42, life = o.life || 0.3;
    add(life, k => {
      const a = out(clamp(k / 0.45)), b = inn(clamp((k - 0.35) / 0.65));
      g.fillStyle = P.accent; g.strokeStyle = P.line; g.lineWidth = 1.2; g.beginPath();
      for (let i = 0; i < n; i++) { const an = dir + (i - (n - 1) / 2) * fan, r0 = r + len * b * 1.3, r1 = r + len * a * 1.3, hw = 0.08 + 2.4 / (r1 + 8); if (r1 - r0 < 0.6) continue;
        g.moveTo(x + Math.cos(an) * r0, y + Math.sin(an) * r0); g.lineTo(x + Math.cos(an - hw) * r1, y + Math.sin(an - hw) * r1); g.lineTo(x + Math.cos(an + hw) * r1, y + Math.sin(an + hw) * r1); g.closePath(); }
      g.fill(); g.stroke();
    }, o.hole);
  }
  // SPLASH: a crown of tongues rises from a line and falls back; teardrop drops fly
  function splash(x, y, o = {}) {
    const w = o.w || 30, h = o.h || 22, life = o.life || 0.4, n = 7;
    const ts = Array.from({ length: n }, (_, i) => ({ u: i / (n - 1) - 0.5, h: h * rnd(0.55, 1.1) * (1 - Math.abs(i / (n - 1) - 0.5) * 0.7), lean: rnd(-0.4, 0.4), d: rnd(0, 0.12) }));
    add(life, k => {
      const p = new Path2D(); p.moveTo(x - w * 0.62, y);
      ts.forEach(s => { const kk = clamp((k - s.d) / 0.85), up = Math.sin(kk * Math.PI) * s.h, bx = x + s.u * w, half = w / n * 0.62, tx = bx + (s.u * 1.6 + s.lean) * up * 0.5;
        p.quadraticCurveTo(bx - half, y - up * 0.25, tx, y - up); p.quadraticCurveTo(bx + half * 0.5, y - up * 0.3, bx + half, y); });
      p.lineTo(x + w * 0.62, y); p.closePath(); shape(p, 1.3, 2.5);
    }, o.hole);
    for (let i = 0; i < 6; i++) { const a = -Math.PI / 2 + rnd(-1.1, 1.1), v = rnd(110, 200), r0 = rnd(1.8, 3.4);
      add(life * rnd(0.8, 1), (k, t) => { const px = x + Math.cos(a) * v * t, py = y - 4 + Math.sin(a) * v * t + 620 * t * t, r = r0 * (1 - inn(clamp((k - 0.55) / 0.45))), ang = Math.atan2(Math.sin(a) * v + 1240 * t, Math.cos(a) * v);
        if (r < 0.4) return; g.translate(px, py); g.rotate(ang); const d = new Path2D(); d.moveTo(-r * 2.6, 0); d.quadraticCurveTo(-r * 0.6, -r * 1.05, r * 0.5, -r * 0.9); d.arc(r * 0.4, 0, r * 0.95, -1.4, 1.4); d.quadraticCurveTo(-r * 0.6, r * 1.05, -r * 2.6, 0); shape(d, 1, r * 0.5); }, o.hole); }
  }
  // DUST: low flat puffs that kick sideways plus two pebbles; for typing, landings and toasts
  function dust(x, y, o = {}) {
    const s = o.size || 5, dir = o.dir || 0;
    for (let i = 0; i < (o.n || 3); i++) { const side = dir || (i % 2 ? 1 : -1);
      puff(x + side * rnd(0, 4), y, { n: 3, size: s * rnd(0.7, 1.1), vx: side * rnd(18, 42), vy: -rnd(4, 14), life: o.life || 0.32, hole: o.hole }); }
    for (let i = 0; i < 2; i++) { const a = -Math.PI / 2 + rnd(-1, 1), v = rnd(60, 110), sz = rnd(1.4, 2.4);
      add(0.3, (k, t) => { const r = sz * (1 - inn(clamp((k - 0.5) / 0.5))); if (r < 0.3) return; g.beginPath(); g.arc(x + Math.cos(a) * v * t, y + Math.sin(a) * v * t + 500 * t * t, r, 0, TAU); g.fillStyle = P.line; g.fill(); }, o.hole); }
  }
  // CLOUD: a storm cloud for progress (puff in navy shade)
  function cloud(x, y, o = {}) {
    puff(x, y, { n: 6, size: o.size || 9, vx: -20, vy: -8, life: 0.4, spread: 1.3, hole: o.hole, col: ["#FBF5E6", P.line] });
  }

  /* ---------- lettering: Dela Gothic One outlines (SIL OFL 1.1), units 1000/em, baseline y=800 ---------- */
  const GL = {"ド":[1000,"M971 373Q937 427 919 480Q901 532 879 617L879 617Q673 543 395 487L395 487L395 805L113 805Q120 637 122 469Q123 301 123 49L123 49L395 49L395 256Q527 272 684 304Q840 336 971 373L971 373ZM931 243L850 269Q834 199 793 114L793 114L873 89Q910 163 931 243L931 243ZM826 276L746 302Q727 224 688 147L688 147L768 122Q808 201 826 276L826 276Z"],"ン":[1000,"M130 807Q108 726 87 671Q65 615 23 557L23 557Q210 557 333 533Q455 508 543 452L543 452Q623 401 667 305Q711 209 728 62L728 62Q788 83 847 99Q905 114 990 134L990 134Q966 320 900 436Q833 552 717 634L717 634Q613 708 474 748Q335 788 130 807L130 807ZM603 219L422 399Q298 353 222 331Q146 309 10 282L10 282Q57 237 106 177Q155 116 178 76L178 76Q304 111 403 144Q502 177 603 219L603 219Z"],"カ":[1000,"M580 133L960 133L961 381Q961 464 960 505L960 505Q958 607 917 669Q876 730 792 762Q708 793 567 807L567 807Q505 694 459 637L459 637Q355 750 114 804L114 804Q81 682 17 564L17 564Q192 545 255 474L255 474Q294 431 308 356L308 356L87 356L87 133L320 133L320 44L581 44Q581 104 580 133L580 133ZM509 566Q593 568 634 558Q674 548 691 518Q708 488 708 425L708 425Q708 395 705 356L705 356L568 356Q551 486 509 566L509 566Z"],"チ":[1000,"M758 306L977 306L977 502L744 502Q723 606 668 666L668 666Q610 730 488 765Q365 800 183 813L183 813Q165 743 144 687Q123 630 90 578L90 578Q126 581 171 581L171 581Q265 581 347 566Q428 551 461 520L461 520Q470 511 476 502L476 502L23 502L23 306L503 306L500 263Q405 263 310 263Q214 262 119 261L119 261Q119 195 118 151Q116 107 109 63L109 63Q170 64 289 64L289 64Q621 64 927 47L927 47Q920 91 919 138Q917 185 917 260L917 260L757 262Q758 277 758 306L758 306Z"],"ッ":[1000,"M703 188L945 243Q923 374 867 470Q811 565 724 634L724 634Q643 698 537 741Q430 783 295 812L295 812Q257 740 224 688Q191 636 141 588L141 588Q286 569 374 547Q462 525 523 490L523 490Q568 464 603 426L603 426L450 453Q433 414 408 352L408 352Q366 246 343 196L343 196L561 174Q566 186 596 259L596 259Q626 331 640 375L640 375Q682 304 703 188L703 188ZM409 466L211 507L172 419Q160 390 140 346Q120 302 90 231L90 231L306 198Q360 344 409 466L409 466Z"],"ズ":[1000,"M773-93L857-81Q858-10 840 58L840 58L755 46Q773-20 773-93L773-93ZM884-78L968-66Q969 5 951 73L951 73L866 61Q883-5 884-78L884-78ZM969 572Q889 709 850 810L850 810Q720 750 550 657L550 657Q391 754 200 807L200 807Q162 746 123 693Q84 640 24 573L24 573Q235 548 384 481Q532 413 631 300L631 300L84 300L84 84L844 80L939 290Q852 415 741 515L741 515Q857 559 969 572L969 572Z"],"ザ":[1000,"M870 83L840 79Q841 83 850 125L850 125L964 125L964 340L873 340Q868 501 789 599Q709 697 582 745Q455 792 280 814L280 814Q244 742 206 685Q167 627 112 576L112 576Q285 573 391 549Q496 525 550 475Q603 424 612 340L612 340L399 340L399 506L139 506L139 340L36 340L36 125L139 125L139 38L399 38L399 125L593 125Q588 99 573 38L573 38L793 38Q803-11 803-68L803-68L887-56Q888 15 870 83L870 83ZM914-53L998-41Q999 30 981 98L981 98L896 86Q913 20 914-53L914-53Z"],"ポ":[1000,"M623 315L623 365L840 334Q867 424 909 492Q950 560 1014 629L1014 629Q887 707 809 778L809 778Q739 674 698 588Q656 501 623 369L623 369L623 642Q623 709 599 743Q574 776 515 789Q455 801 336 800L336 800Q336 766 325 707Q313 648 296 604L296 604Q261 676 192 778L192 778Q114 707-13 629L-13 629Q51 560 93 492Q134 424 161 334L161 334L378 365L378 315L49 315L49 100L378 100L378 42L623 42L623 100L785 100Q758 65 758 20L758 20Q758-15 776-45Q793-76 824-93Q854-111 889-111L889-111Q924-111 955-93Q985-76 1003-45Q1020-15 1020 20L1020 20Q1020 62 997 96Q973 130 935 144L935 144L935 315L623 315ZM889-52Q859-52 838-30Q817-9 817 20L817 20Q817 50 838 72Q859 93 889 93L889 93Q919 93 940 72Q961 50 961 20L961 20Q961-9 940-30Q919-52 889-52L889-52ZM306 583Q322 584 344 584L344 584Q367 584 373 577Q378 569 378 541L378 541L378 369Q346 496 306 583L306 583Z"],"ゴ":[1000,"M777-109L861-97Q862-26 844 42L844 42L759 30Q777-36 777-109L777-109ZM888-94L972-82Q973-11 955 57L955 57L870 45Q887-21 888-94L888-94ZM650 521L650 295L81 295L81 74L925 74L925 777L647 777L647 756L71 756L71 521L650 521Z"],"!":[309,"M30 20L279 20Q279 87 274 277L274 277Q272 307 272 321L272 321Q252 462 247 567L247 567L62 567Q57 462 37 321L37 321L36 277Q30 123 30 20L30 20ZM270 642L270 820L38 820L38 642L270 642Z"]};
  const WORDS = { don: "ドン!", kachi: "カチッ", zuza: "ズザッ", pon: "ポン", gogo: "ゴゴゴゴ" };
  const STYLE = { don: "solid", kachi: "solid", zuza: "dots", pon: "hollow", gogo: "solid" };
  const paths = {}, baked = new Map();
  const glyph = ch => paths[ch] || (GL[ch] && (paths[ch] = new Path2D(GL[ch][1])));
  // Each word is painted once per size into a small canvas (halo, drop shadow, navy edge, fill), so a word costs one drawImage a frame.
  function bake(name, px) {
    const key = name + "|" + px + "|" + dpr; let c = baked.get(key); if (c) return c;
    const chars = [...WORDS[name]], s = px / 1000 * dpr, style = STYLE[name];
    const lay = []; let x = 0;
    chars.forEach((ch, i) => { const adv = GL[ch][0]; lay.push({ ch, x, rot: [-0.1, 0.07, -0.05, 0.09, -0.06][i % 5], dy: [0, -40, 30, -20, 10][i % 5], sc: i === 0 ? 1.12 : 1 }); x += adv * (ch === "!" ? 1.1 : 0.86); });
    const pad = 140, wU = x + pad * 2, hU = 1000 + pad * 2;
    c = document.createElement("canvas"); c.width = Math.ceil(wU * s); c.height = Math.ceil(hU * s);
    const q = c.getContext("2d"); q.scale(s, s); q.translate(pad, pad + 60); q.lineJoin = "round";
    const each = fn => lay.forEach(l => { const p = glyph(l.ch); if (!p) return; q.save(); q.translate(l.x + 500, 350 + l.dy); q.rotate(l.rot); q.scale(l.sc, l.sc); q.translate(-500, -350); fn(p); q.restore(); });
    each(p => { q.strokeStyle = P.halo; q.lineWidth = 170; q.stroke(p); });                              // paper halo: reads on dark and light pages
    each(p => { q.save(); q.translate(46, 54); q.fillStyle = P.line; q.strokeStyle = P.line; q.lineWidth = 90; q.stroke(p); q.fill(p); q.restore(); }); // flat drop shadow
    each(p => { q.strokeStyle = P.line; q.lineWidth = 90; q.stroke(p); });                               // navy edge
    let fill = P.shade;
    if (style === "hollow") fill = P.fill;
    if (style === "dots" && px >= 18) { const T = Math.max(4, Math.round(150 * s)), t = document.createElement("canvas"); t.width = t.height = T; const y = t.getContext("2d"); y.fillStyle = P.fill; y.fillRect(0, 0, T, T); y.fillStyle = P.line; for (const [a, b] of [[0, 0], [T, 0], [0, T], [T, T], [T / 2, T / 2]]) { y.beginPath(); y.arc(a, b, T * 0.17, 0, TAU); y.fill(); } fill = q.createPattern(t, "repeat"); if (fill.setTransform) fill.setTransform(new DOMMatrix().scale(1 / s)); }
    each(p => { q.fillStyle = fill; q.fill(p); });
    c.wU = wU; c.hU = hU; baked.set(key, c); return c;
  }
  // A word lands a size too big on a spring, jitters while it stays, and leaves by shrinking. px = letter height.
  function word(name, x, y, o = {}) {
    if (!live() || !wordsOn || !WORDS[name]) return;
    const px = Math.max(8, Math.round((o.size || 26) * cur.k)), c = bake(name, px), sp = new Spring(0.25, 620, 16); sp.to = 1; let lt = 0;
    const w = c.width / dpr, h = c.height / dpr, rot = o.rot == null ? -0.12 : o.rot;
    // keep it on screen
    x = clamp(x, w * 0.5 + 4, Math.max(w * 0.5 + 4, W - w * 0.5 - 4)); y = clamp(y, h * 0.5 + 4, Math.max(h * 0.5 + 4, H - h * 0.5 - 4));
    { const keepK = cur.k; cur.k = 1; try { add(o.life || 0.4, (k, t) => {
      const sc = sp.step(t - lt) * (1 - inn(clamp((k - 0.8) / 0.2))); lt = t; if (sc < 0.02) return;
      g.translate(x + Math.sin(t * 40) * 0.7, y + Math.cos(t * 33) * 0.7); g.rotate(rot); g.drawImage(c, -w / 2 * sc, -h / 2 * sc, w * sc, h * sc);
    }, undefined, { x, y }); } finally { cur.k = keepK; } }
  }

  /* ---------- squash: the control itself squashes and overshoots on a spring (after the click, so taps never miss) ---------- */
  const squashing = new WeakMap();
  function squash(el, amt) {
    if (!live() || !el || !el.style || el.closest("[data-fx-nosquash]")) return;
    const r = el.getBoundingClientRect(); if (r.width > 480 || r.height > 160 || r.width < 6) return;
    let st = squashing.get(el);
    if (!st) {
      const cs = getComputedStyle(el);
      if ((cs.scale && cs.scale !== "none") || (el.style.scale && el.style.scale !== "")) return;
      if (cs.display === "inline") return;                                    // scale needs a box
      const tp = cs.transitionProperty || "";
      st = { y: new Spring(1, 900, 34), age: 0, prevT: el.style.transitionProperty, fixT: /\ball\b|scale/.test(tp) };
      if (st.fixT) el.style.transitionProperty = "background-color,color,border-color,box-shadow,opacity,transform,filter";
      squashing.set(el, st);
      let q;
      const finish = () => { el.style.scale = ""; if (st.fixT) el.style.transitionProperty = st.prevT || ""; squashing.delete(el); movers.delete(step); squashes.delete(q); };
      const step = dt => {
        st.age += dt; const y = st.y.step(dt), done = st.age >= 0.4 || (Math.abs(y - 1) < 0.002 && Math.abs(st.y.v) < 0.02);   // hard stop at 400 ms
        if (done || !el.isConnected) { finish(); return; }
        el.style.scale = (1 + (1 - y) * 0.6).toFixed(4) + " " + y.toFixed(4);           // keeps volume: shorter = wider
      };
      movers.add(step); q = { st, finish }; squashes.add(q);
    }
    st.y.x = Math.max(0.9, 1 - (amt || 0.1)); st.y.v = 0; st.y.to = 1; st.age = 0; st.born = performance.now(); kick(); armWatch();
  }

  /* ---------- what a control is ---------- */
  const CONFIRM = /^\s*(?:[✓✔+]\s*)?(approve|confirm|save|send|submit|done|yes|ok|okay|apply|publish|post|add|create|start|go|run|book|accept|turn on|switch on|mark (?:as )?done|got it|copy|download|upload|finish|complete)\b/i;
  const TABBY = '[role="tab"],[role="tablist"] *,[role="menuitem"],nav a,nav button,.seg-ctl *,.tabs *,.ktabs *,[data-go],[data-cn],[data-cg]';
  const SWITCHY = '[role="switch"],.switch,.toggle,[class*="-sw"],[class$="sw"],[aria-pressed]';
  function rectOf(el) {
    let r = el.getBoundingClientRect();
    if ((r.width < 4 || r.height < 4) && el.parentElement) { const lab = el.closest("label") || el.parentElement; r = lab.getBoundingClientRect(); }
    return r;
  }
  function kindOf(el) {
    const forced = el.getAttribute && el.getAttribute("data-fx"); if (forced) return forced;
    const tag = el.tagName, type = (el.type || "").toLowerCase();
    if (tag === "INPUT" && type === "checkbox") return el.closest(SWITCHY) || el.getAttribute("role") === "switch" ? "toggle" : "check";
    if (tag === "INPUT" && type === "radio") return "radio";
    if (tag === "INPUT" && type === "range") return "slide";
    if (el.matches(SWITCHY)) return "toggle";
    if (el.matches(TABBY)) return "tab";
    const txt = (el.getAttribute("aria-label") || el.textContent || "").trim().slice(0, 40);
    if (type === "submit" || CONFIRM.test(txt) || /\b(primary|cta|approve|confirm)\b/i.test(el.className && el.className.baseVal == null ? el.className : "")) return "confirm";
    return "click";
  }

  /* ---------- reactions: one per kind; each is a few beats, at most one word ---------- */
  function react(el, kind, o = {}) {
    if (!live() || !el || !el.getBoundingClientRect) return;
    const r = (o.rect && (!el.isConnected || !el.getBoundingClientRect().width)) ? o.rect : rectOf(el); if (!r.width && !r.height) return;
    kind = kind || kindOf(el);
    const rad = radiusOf(el.matches && el.matches("input") ? (el.closest("label") || el.parentElement || el) : el, r);
    const hole = { x: r.left - r.width * 0.06, y: r.top - r.height * 0.08, w: r.width * 1.12, h: r.height * 1.16, r: rad ? rad * 1.1 : 0 };
    const cx = o.x != null ? o.x : r.left + r.width / 2, cy = o.y != null ? o.y : r.top + r.height / 2;
    const big = r.width > 480 || r.height > 160;
    const ax = big ? cx : r.right, ay = big ? cy - 10 : r.top;                 // where words go: top-right corner, or above the tap on big cards
    const hole2 = big ? undefined : hole;
    const prevCur = cur; cur = { k: sizeNow(), ox: cx, oy: cy };
    try {
    switch (kind) {
      case "off": return;
      case "confirm": {
        const R = clamp(Math.max(r.width, r.height) * 0.62, 34, 74);
        burst(cx, cy, { r: R, hole: hole2 });
        if (!big) { puff(r.left + 4, r.bottom - 2, { size: 8, vx: -40, vy: 6, hole: hole2 }); puff(r.right - 4, r.bottom - 2, { size: 8, vx: 40, vy: 6, hole: hole2 }); }
        squash(el, 0.1);
        word("don", ax + 8, ay - 20, { size: 40, rot: -0.14 });
        break;
      }
      case "toggle": {
        const on = o.on != null ? o.on : isOn(el);
        if (on) { splash(on ? r.right - r.height * 0.4 : r.left + r.height * 0.4, r.top + 2, { w: Math.max(26, r.height * 1.3), h: 18 }); wedges(r.right - 2, r.top + r.height / 2, { dir: -0.2, r: r.height * 0.6, hole }); word("kachi", r.right + 14, r.top - 14, { size: 26 }); }
        else { puff(r.left + r.height * 0.4, cy, { size: 6, vx: -30, vy: -6, hole }); word("kachi", r.right + 10, r.top - 10, { size: 18, rot: 0.08 }); }
        squash(el.matches("input") ? (el.closest("label") || el.parentElement) : el, 0.08);
        break;
      }
      case "check": {
        const on = o.on != null ? o.on : !!el.checked;
        wedges(cx, cy, { n: 4, r: Math.max(r.width, r.height) * 0.6, fan: 0.5, dir: -1.2, hole });
        if (on) { dust(cx, r.bottom, { hole }); word("zuza", r.right + 20, r.top - 12, { size: 22 }); }
        break;
      }
      case "radio": {
        wedges(cx, cy, { n: 5, r: Math.max(r.width, r.height) * 0.6, fan: 0.4, dir: -1.57, hole });
        puff(cx - 8, cy - 6, { size: 6, vx: -20, hole }); puff(cx + 8, cy - 6, { size: 6, vx: 20, hole });
        word("pon", r.right + 16, r.top - 12, { size: 22 });
        break;
      }
      case "tab": {
        wedges(cx, r.top, { n: 3, r: 6, dir: -1.57, fan: 0.55, hole: hole2 });
        puff(r.left + 6, r.bottom - 2, { size: 6, vx: -30, vy: 2, hole: hole2 });
        squash(el, 0.08);
        word("zuza", ax + 6, ay - 12, { size: 20, rot: -0.06 });
        break;
      }
      case "slide": {
        const v = (+el.value - +(el.min || 0)) / ((+(el.max || 100) - +(el.min || 0)) || 1), x = r.left + r.width * clamp(v);
        wedges(x, cy, { n: 3, r: 10, dir: -1.57, hole }); dust(x, r.bottom, { n: 2, size: 4 });
        word("zuza", x + 20, r.top - 12, { size: 18 });
        break;
      }
      case "toast": {
        dust(r.left + 6, r.bottom, { dir: -1, n: 2, size: 6 }); dust(r.right - 6, r.bottom, { dir: 1, n: 2, size: 6 });
        word("zuza", r.right + 10, r.top - 10, { size: 22 });
        break;
      }
      default: { // small click
        if (big) wedges(cx, cy, { n: 3, r: 8, dir: -1.2, fan: 0.5 });
        else { wedges(r.right - 3, r.top + 3, { n: 3, r: 5, dir: -0.8, hole }); squash(el, 0.07); }
        word("kachi", ax + 6, ay - 10, { size: 18, rot: 0.06 });
      }
    }
    } finally { cur = prevCur; }
  }
  function isOn(el) {
    if (el.matches("input")) return !!el.checked;
    const a = el.getAttribute("aria-checked") || el.getAttribute("aria-pressed"); if (a != null) return a === "true";
    const i = el.querySelector && el.querySelector("input[type=checkbox]"); if (i) return !!i.checked;
    return /\b(on|active|is-on|checked)\b/.test(el.className || "");
  }

  /* ---------- progress: storm cloud on the leading edge, ゴゴゴゴ; at the end a burst and ドン! ---------- */
  const prog = new WeakMap();
  function progress(el, v) {
    if (!live() || !el) return; v = clamp(+v || 0);
    const s = prog.get(el) || { v: 0, said: -9, done: false }; prog.set(el, s);
    const r = el.getBoundingClientRect(), x = r.left + r.width * v, y = r.top;
    const prevCur = cur; cur = { k: sizeNow(), ox: x, oy: y };
    try {
    if (v >= 1 && !s.done) { s.done = true; burst(r.right, r.top + r.height / 2, { r: 30 }); word("don", r.right - 10, r.top - 22, { size: 24 }); }
    else if (v > s.v + 0.01) { cloud(x, y - 4, { size: 7 }); if (now - s.said > 1.2) { s.said = now; word("gogo", x, y - 28, { size: 18, rot: 0 }); } }
    } finally { cur = prevCur; }
    if (v < 1) s.done = false; s.v = v;
  }

  /* ---------- typing: dust at the caret ---------- */
  let lastType = 0, mirror = null;
  function caretXY(el) {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!mirror) { mirror = document.createElement("div"); mirror.setAttribute("aria-hidden", "true"); mirror.style.cssText = "position:fixed;left:-9999px;top:0;visibility:hidden;white-space:pre-wrap;word-wrap:break-word;overflow:hidden"; document.body.appendChild(mirror); }
    for (const p of ["fontFamily", "fontSize", "fontWeight", "letterSpacing", "lineHeight", "paddingLeft", "paddingRight", "paddingTop", "borderLeftWidth", "borderTopWidth", "boxSizing", "textTransform"]) mirror.style[p] = cs[p];
    mirror.style.width = el.tagName === "TEXTAREA" ? r.width + "px" : "auto"; mirror.style.whiteSpace = el.tagName === "TEXTAREA" ? "pre-wrap" : "pre";
    const pos = el.selectionStart == null ? (el.value || "").length : el.selectionStart;
    mirror.textContent = (el.value || "").slice(0, pos); const mark = document.createElement("span"); mark.textContent = "​"; mirror.appendChild(mark);
    const mx = mark.offsetLeft - (el.scrollLeft || 0), my = mark.offsetTop - (el.scrollTop || 0) + (parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.3);
    return { x: clamp(r.left + mx, r.left + 4, r.right - 4), y: clamp(r.top + my, r.top + 6, r.bottom - 3) };
  }
  function typed(el) {
    const t = performance.now(); if (t - lastType < 50) return; lastType = t;
    const prevCur = cur; try { const p = caretXY(el); cur = { k: sizeNow(), ox: p.x, oy: p.y }; dust(p.x, p.y, { n: 2, size: 3.6 }); } catch (e) {} finally { cur = prevCur; }
  }

  /* ---------- wire: one line per page ---------- */
  const CLICKABLE = 'button,[role="button"],[role="tab"],[role="switch"],[role="menuitem"],a[href],summary,.chip,.pill,[data-go],[data-cn],[data-fx]';
  const TOASTS = '.toast,[role="status"].toast,[role="alert"],.bjfx-toast';
  let wired = false, lastHit = { el: null, t: 0 };
  function wire(root, opts) {
    root = root || document; opts = opts || {};
    if (opts.palette) Object.assign(P, opts.palette), baked.clear();
    if (opts.words != null) wordsOn = opts.words !== false;
    if (opts.size != null) sizeOpt = opts.size;
    if (wired) return api; wired = true;
    // paint the sound words once in idle time, so the first tap never waits for lettering
    const warm = () => { if (calm) return; dpr = Math.min(2, window.devicePixelRatio || 1); [["don", 40], ["kachi", 26], ["kachi", 18], ["zuza", 22], ["zuza", 20], ["zuza", 18], ["pon", 22], ["gogo", 18]].forEach(([n, px]) => { try { bake(n, Math.max(8, Math.round(px * sizeNow()))); } catch (e) {} }); };
    try { (window.requestIdleCallback || (f => setTimeout(f, 1200)))(warm, { timeout: 3000 }); } catch (e) {}
    root.addEventListener("click", e => {
      if (!live()) return;
      const el = e.target && e.target.closest && e.target.closest(CLICKABLE); if (!el) return;
      if (el.closest('[data-fx="off"]') || el.disabled || el.getAttribute("aria-disabled") === "true") return;
      const now2 = performance.now(); if (lastHit.el === el && now2 - lastHit.t < 60) return; lastHit = { el, t: now2 };
      const kind = kindOf(el), o = { rect: rectOf(el) };
      if (e.detail > 0 && (el.getBoundingClientRect().width > 480)) { o.x = e.clientX; o.y = e.clientY; }
      // read the new state after the app's own click handlers ran
      requestAnimationFrame(() => react(el, kind, o));
    }, { capture: true, passive: true });
    root.addEventListener("change", e => {
      if (!live()) return; const el = e.target; if (!el || el.tagName !== "INPUT" || el.closest('[data-fx="off"]')) return;
      const t = (el.type || "").toLowerCase(); if (t === "checkbox" || t === "radio" || t === "range") react(el, kindOf(el));
    }, { capture: true, passive: true });
    root.addEventListener("input", e => {
      if (!live()) return; const el = e.target; if (!el || el.closest && el.closest('[data-fx="off"]')) return;
      if (el.tagName === "TEXTAREA" || (el.tagName === "INPUT" && /^(text|search|email|url|tel|number|)$/i.test(el.type || ""))) typed(el);
      else if (el.tagName === "INPUT" && el.type === "range") { const t = performance.now(); if (t - lastType > 70) { lastType = t; const r = el.getBoundingClientRect(), v = (+el.value - +(el.min || 0)) / ((+(el.max || 100) - +(el.min || 0)) || 1); dust(r.left + r.width * clamp(v), r.bottom, { n: 1, size: 4 }); } }
    }, { capture: true, passive: true });
    try {
      const mo = new MutationObserver(list => {
        if (!live()) return;
        for (const m of list) {
          if (m.type === "attributes") { const el = m.target; if (el.tagName === "PROGRESS") progress(el, el.max ? el.value / el.max : el.value); else if (el.getAttribute("role") === "progressbar") { const mx = +el.getAttribute("aria-valuemax") || 100, mn = +el.getAttribute("aria-valuemin") || 0; progress(el, (+el.getAttribute("aria-valuenow") - mn) / ((mx - mn) || 1)); } continue; }
          for (const n of m.addedNodes) if (n.nodeType === 1 && n.matches && n.matches(TOASTS) && !n.closest('[data-fx="off"]')) { const node = n; later(300, () => { if (node.isConnected) react(node, "toast"); }); }
        }
      });
      mo.observe(document.body, { childList: true, subtree: true, attributes: true, attributeFilter: ["value", "aria-valuenow"] });
      api._mo = mo;
    } catch (e) {}
    return api;
  }

  function stats() {
    const l = perf.list.slice().sort((a, b) => a - b), p = q => l.length ? +l[Math.min(l.length - 1, Math.floor(q * l.length))].toFixed(1) : null;
    return { frames: perf.frames, avgMs: perf.frames ? +(perf.sum / perf.frames).toFixed(2) : null, fps: perf.frames ? +(1000 / (perf.sum / perf.frames)).toFixed(1) : null, p95Ms: p(0.95), worstMs: +perf.worst.toFixed(1), over20ms: perf.over20, live: fx.length, calm };
  }
  function resetStats() { perf.frames = perf.sum = perf.worst = perf.over20 = 0; perf.list = []; }

  const api = window.BJFX = {
    version: 1, wire, react, progress, kindOf, stats, resetStats,
    burst, puff, wedges, splash, dust, word, squash,
    palette: p => { Object.assign(P, p || {}); baked.clear(); return P; },
    words: on => { if (on != null) wordsOn = on !== false; return wordsOn; },
    size: v => { if (v != null) sizeOpt = v; return sizeNow(); },
    off: () => { enabled = false; }, on: () => { enabled = true; },
    get calm() { return calm; }, get active() { return fx.length; }, Spring
  };
})();
