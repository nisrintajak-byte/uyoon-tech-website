// Learn Wid Uyoon landing page: category filter, agent ref code passed on to Gumroad, scroll reveal.
(function () {
  // Agent code: ?ref=RAHUL10 is kept for 30 days and added to every Gumroad link.
  var KEY = 'lwu_ref', DAYS = 30, ref = '';
  try {
    var q = new URLSearchParams(location.search).get('ref');
    if (q && /^[A-Za-z0-9_-]{2,32}$/.test(q)) localStorage.setItem(KEY, JSON.stringify({ code: q.toUpperCase(), t: Date.now() }));
    var saved = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (saved && Date.now() - saved.t < DAYS * 864e5) ref = saved.code; else localStorage.removeItem(KEY);
  } catch (err) { /* storage blocked: no ref code */ }
  if (ref) {
    document.querySelectorAll('a[data-buy]').forEach(function (a) {
      try {
        var u = new URL(a.href);
        u.searchParams.set('ref', ref);
        u.searchParams.set('utm_campaign', 'ref-' + ref);
        a.href = u.toString();
      } catch (err) { /* keep link as is */ }
    });
    var note = document.querySelector('.ref-note');
    if (note) { note.textContent = '✓ कोड ' + ref + ' लगा दिया गया · Code ' + ref + ' applied'; note.hidden = false; }
  }

  // Category filter (no page reload).
  var chips = document.querySelectorAll('.fchip');
  chips.forEach(function (chip) {
    chip.addEventListener('click', function () {
      var cat = chip.dataset.filter;
      chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c === chip)); });
      document.querySelectorAll('.grid .pc').forEach(function (card) {
        card.hidden = !(cat === 'all' || card.dataset.cat === cat);
        card.classList.add('in');
      });
    });
  });

  // Scroll reveal.
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.documentElement.classList.add('lw-anim');
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
  }, { rootMargin: '0px 0px -5% 0px' });
  document.querySelectorAll('[data-reveal]').forEach(function (el) { io.observe(el); });
})();
