// Learn wid Uyoon store: ref/UTM tracking on buy links, GA4 + Meta Pixel events,
// category filters, free-sample form, scroll reveal and preview-image protection.
// Settings come from window.LEARN, written by scripts/build-learn-pages.py from learn/products.json.
(function () {
  var L = window.LEARN || {};
  var UTM = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];

  // ---------- analytics (load only when an ID is set) ----------
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  if (L.ga4) {
    var g = document.createElement('script');
    g.async = true;
    g.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(L.ga4);
    document.head.appendChild(g);
    gtag('js', new Date());
    gtag('config', L.ga4);
  }
  if (L.pixel) {
    !function (f, b, e, v, n, t, s) { if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); }; if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = []; t = b.createElement(e); t.async = !0; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s); }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', L.pixel);
    window.fbq('track', 'PageView');
  }
  function track(name, params, fbName) {
    if (L.ga4) gtag('event', name, params);
    if (L.pixel && window.fbq && fbName) window.fbq('track', fbName, { content_ids: params.items ? [params.items[0].item_id] : undefined, value: params.value, currency: params.currency });
    if (!L.ga4 && window.console) console.log('[learn] event', name, params); // visible on staging before IDs are set
  }

  // ---------- cookies: ref code (30 days) and UTM ----------
  function setCookie(k, v, days) { document.cookie = k + '=' + encodeURIComponent(v) + ';max-age=' + days * 86400 + ';path=/;SameSite=Lax' + (location.protocol === 'https:' ? ';Secure' : ''); }
  function getCookie(k) { var m = document.cookie.match('(?:^|; )' + k + '=([^;]*)'); return m ? decodeURIComponent(m[1]) : ''; }
  var q = new URLSearchParams(location.search);
  var days = L.refDays || 30;
  var ref = (q.get('ref') || '').trim();
  if (/^[A-Za-z0-9_-]{2,32}$/.test(ref)) setCookie('lwu_ref', ref.toUpperCase(), days);
  var utm = {};
  UTM.forEach(function (k) { var v = q.get(k); if (v) utm[k] = v.slice(0, 100); });
  if (Object.keys(utm).length) setCookie('lwu_utm', JSON.stringify(utm), days);
  ref = getCookie('lwu_ref');
  try { utm = JSON.parse(getCookie('lwu_utm') || '{}'); } catch (err) { utm = {}; }

  function withParams(href, region) {
    try {
      var u = new URL(href, location.href);
      Object.keys(utm).forEach(function (k) { if (!u.searchParams.has(k)) u.searchParams.set(k, utm[k]); });
      if (ref) {
        var name = region === 'india' ? (L.indiaRef || 'ref') : (L.intlRef || 'ref');
        u.searchParams.set(name, ref);
        if (!u.searchParams.has('utm_content')) u.searchParams.set('utm_content', 'ref-' + ref);
      }
      return u.toString();
    } catch (err) { return href; }
  }

  document.querySelectorAll('a[data-buy]').forEach(function (a) { a.href = withParams(a.getAttribute('href'), a.dataset.buy); });
  if (ref) {
    document.querySelectorAll('.ref-note').forEach(function (p) {
      p.textContent = 'कोड ' + ref + ' लगा दिया गया · Code ' + ref + ' applied';
      p.hidden = false;
    });
  }

  // ---------- events ----------
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-buy]');
    if (!a) return;
    var india = a.dataset.buy === 'india';
    track(india ? 'click_buy_india' : 'click_buy_international', {
      currency: a.dataset.currency, value: Number(a.dataset.price), placement: a.dataset.where, ref_code: ref || undefined,
      items: [{ item_id: a.dataset.item, item_name: a.dataset.name, item_category: a.dataset.kind, price: Number(a.dataset.price) }]
    }, 'InitiateCheckout');
  });
  var pp = document.querySelector('[data-product]');
  if (pp) {
    track('view_product', {
      currency: 'INR', value: Number(pp.dataset.price),
      items: [{ item_id: pp.dataset.product, item_name: pp.dataset.name, item_category: pp.dataset.category, price: Number(pp.dataset.price) }]
    }, 'ViewContent');
  }

  // ---------- filters on /learn/ ----------
  var chips = document.querySelectorAll('.fchip');
  function applyFilter(cat) {
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.dataset.filter === cat)); });
    document.querySelectorAll('.pgrid .pc').forEach(function (card) {
      card.hidden = !(cat === 'all' || card.dataset.cat === cat);
    });
  }
  if (chips.length) {
    chips.forEach(function (c) {
      c.addEventListener('click', function () {
        applyFilter(c.dataset.filter);
        history.replaceState(null, '', c.dataset.filter === 'all' ? location.pathname + '#grid' : '#' + c.dataset.filter);
      });
    });
    var h = location.hash.slice(1);
    if (document.querySelector('.fchip[data-filter="' + h + '"]')) applyFilter(h);
  }
  document.querySelectorAll('[data-cat-link]').forEach(function (a) { a.href = '/learn/#' + a.dataset.catLink; });

  // ---------- free sample form ----------
  var form = document.getElementById('free-form');
  if (form) {
    var msg = form.querySelector('.form-msg');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var d = new FormData(form);
      if (d.get('website')) return; // bot trap
      var name = String(d.get('name') || '').trim(), email = String(d.get('email') || '').trim();
      if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { msg.textContent = 'कृपया नाम और सही ईमेल लिखें। Please enter your name and a valid email.'; return; }
      if (!d.get('consent')) { msg.textContent = 'कृपया सहमति वाला बॉक्स चुनें। Please tick the consent box.'; return; }
      var done = function () {
        msg.textContent = 'धन्यवाद ' + name + '! सैंपल कुछ मिनट में आपके ईमेल पर आएगा (स्पैम भी देखें)। Thanks! Check your inbox in a few minutes.';
        form.reset();
        track('free_sample_signup', { method: 'form', ref_code: ref || undefined }, 'Lead');
      };
      if (!L.endpoint) { msg.textContent = 'स्टेजिंग: फ़ॉर्म अभी किसी शीट/ईमेल टूल से नहीं जुड़ा। Staging: the form is not connected yet.'; track('free_sample_signup', { method: 'staging' }); return; }
      var body = new URLSearchParams({ name: name, email: email, consent: 'yes', ref: ref, page: location.pathname, utm: JSON.stringify(utm), ts: new Date().toISOString() });
      form.querySelector('button').disabled = true;
      fetch(L.endpoint, { method: 'POST', mode: 'no-cors', body: body })
        .then(done, function () { msg.textContent = 'कुछ गड़बड़ हुई, दोबारा कोशिश करें। Something went wrong, please try again.'; })
        .finally(function () { form.querySelector('button').disabled = false; });
    });
  }

  // ---------- protect preview images only ----------
  document.addEventListener('contextmenu', function (ev) { if (ev.target.closest('.pv-wrap')) ev.preventDefault(); });
  document.addEventListener('dragstart', function (ev) { if (ev.target.closest('.pv-wrap')) ev.preventDefault(); });

  // ---------- scroll reveal ----------
  var items = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.documentElement.classList.add('lw-anim');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach(function (el) { io.observe(el); });
  }
})();
