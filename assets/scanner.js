// Scanner hero on the home page (styles: assets/scanner.css).
// Cards drift left; at the scan line each one dissolves into amber pixels and its plain-language
// facts appear in the same place on the left. Hover slows the belt, drag scrubs it with inertia.
// The facts come from the product pages and privacy policies on this site: keep them in step.
(function () {
  var hero = document.querySelector('.sh');
  if (!hero) return;

  // One entry per .sh-card, in the same order.
  var DATA = [
    { name: 'Uyoon Tech', tag: 'About us', title: 'Software for everyday life',
      body: 'Uyoon Tech Solutions builds simple, trustworthy apps for people in India and the GCC. We are a unit of Unifair Trading Pvt Ltd, Indore.',
      items: ['Two apps: Mess Manager and Little Learners',
              'Every product works in English, Arabic, Urdu and Hindi',
              'We also build apps and websites for businesses',
              'Phone numbers and personal details are never sold to advertisers'],
      foot: 'Contact: support@utplgroup.com' },
    { name: 'Mess Manager', tag: 'What you should know', title: 'Room expenses, fair and on record',
      body: "A shared notebook for a Room's expenses: who paid, who shares, and who owes whom.",
      items: ['Edits and deletions stay visible in the history',
              'Payments need proof, and the Room Admin confirms them',
              'Free with small ads, never on payment or settlement screens',
              'Google Play handles payment. We never see your card or bank details',
              'You can delete your account and its data at any time'],
      foot: 'Privacy policy: tech.utplgroup.com/mess-manager/privacy' },
    // HIDDEN FOR NOW (Dec 2026): Uyoon Al Wasel and Salon Booking cards are hidden on the home page.
    // To show them again, uncomment these two entries and unwrap their .sh-card <template> in index.html.
    // { name: 'Uyoon Al Wasel', tag: 'How it works', title: 'Reach a car owner without their number',
    //   body: 'A smart QR and NFC sticker for your car. Anyone who scans it can alert you about your vehicle.',
    //   items: ['The person scanning never sees your phone number',
    //           'In an emergency they can call for help',
    //           'Your family gets an alert with the location',
    //           'In English, Arabic, Urdu and Hindi'],
    //   foot: 'wasel.utplgroup.com' },
    // { name: 'Salon Booking', tag: 'How it works', title: 'Book a salon in three steps',
    //   body: 'Each salon, barbershop or nail studio gets its own booking link with its own name, logo and colours.',
    //   items: ['Pick a service, a staff member and a free time slot',
    //           'No app to download',
    //           'The owner manages services, prices, staff and hours',
    //           'In English, Arabic and Urdu'],
    //   foot: 'salon.utplgroup.com' },
    { name: 'Little Learners', tag: 'Privacy in short', title: 'Made for children, collects nothing',
      body: 'A free learning game for ages 4 to 8: words, numbers and alphabets in English, Hindi and Arabic.',
      items: ['No ads of any kind',
              'No sign-up, and no personal data collected',
              'Progress stays only on the device. We cannot see it',
              'The Android app sends no data to us or anyone else',
              'Parents can reset everything from Settings for grown-ups'],
      foot: 'Privacy policy: tech.utplgroup.com/little-learners/privacy' },
    { name: 'عيون تك', tag: 'الخصوصية باختصار', rtl: true, title: 'برمجيات للحياة اليومية',
      body: 'نبني تطبيقات بسيطة وموثوقة للناس في الهند ودول الخليج.',
      items: ['كل تطبيق بالعربية والإنجليزية والأردية والهندية',
              'لا نعرض رقم هاتفك للغرباء ولا نبيع بياناتك',
              'يمكنك تنزيل بياناتك أو حذفها في أي وقت',
              'للتواصل: support@utplgroup.com'],
      foot: 'tech.utplgroup.com' }
  ];

  var belt = hero.querySelector('.sh-belt');
  var readsEl = hero.querySelector('.sh-reads');
  var cv = hero.querySelector('.sh-fx');
  var ctx = cv.getContext && cv.getContext('2d');
  var nameEl = hero.querySelector('.sh-badge .n');
  var tagEl = hero.querySelector('.sh-badge .l');
  var cards = Array.prototype.slice.call(hero.querySelectorAll('.sh-card'));
  if (!ctx || !window.CSS || !CSS.supports('container-type', 'inline-size')) return;
  var N = Math.min(cards.length, DATA.length);

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  var reads = DATA.slice(0, N).map(function (d) {
    var box = el('div', 'sh-read'), t = el('div', 'sh-text'), ul = el('ul');
    if (d.rtl) { t.dir = 'rtl'; t.lang = 'ar'; }
    d.items.forEach(function (x) { ul.appendChild(el('li', '', x)); });
    t.append(el('span', 'tag', d.tag), el('h2', '', d.title), el('p', '', d.body), ul, el('div', 'foot', d.foot));
    box.appendChild(t); readsEl.appendChild(box); return box;
  });

  function hash(a, b, c) {
    var h = (a * 374761393 + b * 668265263 + c * 2147483647) | 0;
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }

  // Sticker QR on the Al Wasel card (decorative pattern, not a real code).
  var qr = hero.querySelector('.qr');
  if (qr) {
    var n = 25, r = '', F = [[0, 0], [n - 7, 0], [0, n - 7]];
    var finder = function (x, y) {
      for (var k = 0; k < 3; k++) {
        var fx = F[k][0], fy = F[k][1];
        if (x >= fx && x < fx + 7 && y >= fy && y < fy + 7) {
          var dx = x - fx, dy = y - fy;
          return (dx === 0 || dy === 0 || dx === 6 || dy === 6 || (dx > 1 && dx < 5 && dy > 1 && dy < 5)) ? 1 : 0;
        }
        if (x >= fx - 1 && x <= fx + 7 && y >= fy - 1 && y <= fy + 7) return 0;
      }
      return -1;
    };
    for (var y = 0; y < n; y++) for (var x = 0; x < n; x++) {
      var v = finder(x, y); if (v < 0) v = hash(x, y, 7) < 0.48 ? 1 : 0;
      if (v) r += '<rect x="' + x + '" y="' + y + '" width="1.02" height="1.02"/>';
    }
    qr.innerHTML = '<svg viewBox="0 0 ' + n + ' ' + n + '" fill="#071514">' + r + '</svg>';
  }

  hero.classList.add('on');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var W, cw, ch, gap, Lx, dpr, bw, bh, span, period, auto, off, radius;
  function measure() {
    var br = belt.getBoundingClientRect();
    W = br.width; bw = W; bh = br.height;
    var r = cards[0].getBoundingClientRect(); cw = r.width; ch = r.height;
    var g = getComputedStyle(hero).getPropertyValue('--sh-gap');
    var probe = document.createElement('div'); probe.style.width = g; probe.style.position = 'absolute';
    hero.appendChild(probe); gap = probe.getBoundingClientRect().width; probe.remove();
    radius = getComputedStyle(cards[0]).borderTopRightRadius;
    Lx = W / 2; dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = bw * dpr; cv.height = bh * dpr;
    span = cw + gap; period = span * N; auto = reduce ? 0 : -0.075 * W;
  }
  measure(); off = W / 2 - 0.62 * cw;
  window.addEventListener('resize', function () { var p = off / span; measure(); off = p * span; });

  var vel = auto, hover = 0, hoverT = 0, drag = false, lastX = 0, lastT = 0, dv = 0;
  belt.addEventListener('pointerenter', function () { hoverT = 1; });
  belt.addEventListener('pointerleave', function () { hoverT = 0; });
  belt.addEventListener('pointerdown', function (e) {
    drag = true; belt.classList.add('drag'); belt.setPointerCapture(e.pointerId);
    lastX = e.clientX; lastT = performance.now(); dv = 0;
  });
  belt.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var t = performance.now(), dx = e.clientX - lastX;
    off += dx; dv = dx / Math.max(8, t - lastT) * 1000 * 0.8 + dv * 0.2; lastX = e.clientX; lastT = t;
  });
  function end() { if (!drag) return; drag = false; belt.classList.remove('drag'); vel = dv; }
  belt.addEventListener('pointerup', end);
  belt.addEventListener('pointercancel', end);
  belt.addEventListener('wheel', function (e) {
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { vel -= e.deltaX * 6; e.preventDefault(); }
  }, { passive: false });

  var PAL = ['#B8650E', '#D9822B', '#F2A33A', '#F5B257', '#FFD58F', '#FFE9C2', '#FFF8EC'];
  var sparks = [], cur = -1, prev = performance.now(), t = 0, visible = true, raf = 0;
  function mod(a, b) { return ((a % b) + b) % b; }

  function frame(now) {
    raf = 0;
    var dt = Math.min(0.05, (now - prev) / 1000); prev = now; t += dt;
    hover += (hoverT - hover) * Math.min(1, dt * 4);
    if (!drag) { var target = auto * (1 - 0.65 * hover); vel += (target - vel) * (1 - Math.exp(-2.2 * dt)); off += vel * dt; }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, bw, bh);
    var crossing = -1;
    for (var i = 0; i < N; i++) {
      var x = mod(off + i * span + span, period) - span, cut = Math.max(0, Math.min(cw, Lx - x));
      var c = cards[i], k = reads[i];
      c.style.transform = k.style.transform = 'translate3d(' + x + 'px,0,0)';
      if (cut > 0) {
        c.style.clipPath = 'inset(0 0 0 ' + cut + 'px round 0 ' + radius + ' ' + radius + ' 0)';
        var m = 'linear-gradient(90deg,transparent ' + cut + 'px,#000 ' + (cut + 26) + 'px)';
        c.style.webkitMaskImage = c.style.maskImage = m;
        k.style.visibility = 'visible'; k.style.clipPath = 'inset(0 ' + (cw - cut) + 'px 0 0)';
      } else {
        c.style.clipPath = c.style.webkitMaskImage = c.style.maskImage = '';
        k.style.visibility = 'hidden';
      }
      if (cut > 0 && cut < cw) { crossing = i; if (x + cw > Lx) fx(i, x, cut); }
    }
    if (crossing >= 0 && crossing !== cur) { cur = crossing; nameEl.textContent = DATA[cur].name; tagEl.textContent = DATA[cur].tag; }
    for (var j = sparks.length - 1; j >= 0; j--) {
      var s = sparks[j]; s.life -= dt;
      if (s.life <= 0) { sparks.splice(j, 1); continue; }
      s.x += s.vx * dt; s.y += s.vy * dt;
      ctx.globalAlpha = Math.min(1, s.life * 2.2); ctx.fillStyle = s.c; ctx.fillRect(s.x, s.y, s.s, s.s);
    }
    ctx.globalAlpha = 1;
    if (visible) raf = requestAnimationFrame(frame);
  }

  function fx(i, x, cut) {
    var top = 70, hw = Math.min(150, x + cw - Lx);
    var g = ctx.createLinearGradient(Lx, 0, Lx + 150, 0);
    g.addColorStop(0, 'rgba(242,163,58,.4)'); g.addColorStop(1, 'rgba(242,163,58,0)');
    ctx.fillStyle = g; ctx.fillRect(Lx, top, hw, ch);
    var G = 3, R = 0.3 * cw, rows = Math.ceil(ch / G), gx0 = Math.floor(cut / G);
    var gx1 = Math.min(Math.ceil(cw / G), Math.ceil((cut + R) / G)), tw = Math.floor(t * 9) + 97;
    for (var gx = gx0; gx < gx1; gx++) {
      var sx = x + gx * G, d = sx - Lx; if (d < 0) continue;
      var p = Math.pow(1 - d / R, 1.7); if (p <= 0) continue;
      for (var row = -5; row < rows + 5; row++) {
        var inside = row >= 0 && row < rows, edge = inside ? 1 : (row < 0 ? 1 + row / 5 : 1 - (row - rows + 1) / 5);
        if (hash(gx, row, i) >= (inside ? p * 0.92 : p * 0.16 * edge)) continue;
        if (!reduce && hash(gx, row, tw) < 0.22) continue;
        var h2 = hash(row, gx, i + 31), ci = d < 10 ? 4 + Math.floor(h2 * 3) : Math.floor(h2 * h2 * 7), sz = 1.1 + h2 * 1.7;
        var jx = reduce ? 0 : (hash(gx, row, tw + 5) - 0.5) * 1.6, jy = reduce ? 0 : (hash(row, gx, tw + 9) - 0.5) * 1.6;
        ctx.fillStyle = PAL[ci]; ctx.fillRect(sx + jx, top + row * G + jy, sz, sz);
      }
    }
    if (!reduce) for (var s = 0; s < 3; s++) if (Math.random() < 0.7) sparks.push({
      x: Lx + Math.random() * 30, y: top - 10 + Math.random() * (ch + 20),
      vx: -30 + Math.random() * 70 + vel * 0.6, vy: (Math.random() - 0.5) * 50,
      s: 0.8 + Math.random() * 1.8, c: PAL[Math.floor(Math.random() * 7)], life: 0.3 + Math.random() * 0.8 });
  }

  // Run only while the hero is on screen and the tab is visible.
  function wake() { if (visible && !raf) { prev = performance.now(); raf = requestAnimationFrame(frame); } }
  var io = new IntersectionObserver(function (entries) {
    visible = entries[0].isIntersecting && !document.hidden; wake();
  });
  io.observe(belt);
  document.addEventListener('visibilitychange', function () { visible = !document.hidden; wake(); });
  raf = requestAnimationFrame(frame);
})();
