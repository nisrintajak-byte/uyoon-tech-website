#!/usr/bin/env python3
"""Builds the "Learn wid Uyoon" store on tech.utplgroup.com from ONE file: learn/products.json.

    python3 scripts/build-learn-pages.py

Writes learn/index.html, learn/<slug>/index.html for every product, learn/bundles/index.html,
learn/free/index.html, refund-policy/, terms/, privacy/ and the Learn lines of sitemap.xml.
Edit products.json (prices, text, buy links), run this script and commit the output; CI fails if
the pages drift from products.json, or if any .pdf file or .pdf link appears in the site.

Phase 1 rule: this site never hosts a paid file. Buy buttons go to Gumroad (international) and the
India checkout (Topmate / Razorpay Payment Page), which take payment and deliver the file.
Only covers and low-res watermarked previews live here (see scripts/prepare-learn-images.py)."""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'learn' / 'products.json').read_text(encoding='utf-8'))
S = CFG['settings']
SITE = S['site'].rstrip('/')
e = html.escape
PRODUCTS = CFG['products']
BY_ID = {p['id']: p for p in PRODUCTS}
PAID = [p for p in PRODUCTS if not p.get('free')]
CATS = {c['id']: c for c in CFG['categories']}
BUNDLES = CFG['bundles']
for b in BUNDLES:
    b['sep_inr'] = sum(BY_ID[i]['price_inr'] for i in b['products'])
    b['sep_usd'] = sum(BY_ID[i]['price_usd'] for i in b['products'])

def cat_label(c): return c['hi'] if c['hi'] == c['en'] else f"{c['hi']} · {c['en']}"

MAX_SAVE = max(round(100 - 100 * b['price_inr'] / b['sep_inr']) for b in BUNDLES)

def inr(n): return '₹' + f'{n:,}'
def usd(n): return 'US$' + f'{n:g}'
def url_of(p): return '/learn/free/' if p.get('free') else f"/learn/{p['slug']}/"

WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true" width="18" height="18" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 '
           '10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.7-1.3.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2.2-.6.2-1.1.1-1.2l-.4-.2z"/></svg>')

# ---------- shared page parts ----------

def head(title, desc, path, og_image=None, schema=None, noindex=False):
    og = og_image or f'{SITE}/assets/learn/og-default.png'
    sch = ''
    if schema:
        sch = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False, separators=(',', ':')) + '</script>\n'
    return f'''<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' + chr(10) if noindex else ''}<link rel="canonical" href="{SITE}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn wid Uyoon">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{e(og)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F2F4D">
<link rel="icon" type="image/svg+xml" href="/assets/uyoon-tech-icon.svg">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700;800&family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Figtree:wght@400;500;600&family=JetBrains+Mono:wght@500;600&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/learn.css">
{sch}<script>window.LEARN={json.dumps({"ga4": S['ga4_id'], "pixel": S['meta_pixel_id'], "endpoint": S['free_sample_endpoint'], "refDays": S['ref_cookie_days'], "indiaRef": S['india_ref_param'], "intlRef": S['intl_ref_param']}, separators=(',', ':'))};</script>
<script src="/assets/learn.js" defer></script>
</head>
<body class="learn">
<!--page-start-->
'''

CUR = ' aria-current="page"'
LAZY = ' loading="lazy"'
NAV = [('/learn/', 'सभी प्रोडक्ट', 'All'), ('/learn/bundles/', 'बंडल', 'Bundles'), ('/learn/free/', 'फ़्री सैंपल', 'Free')]

def header(active):
    links = ''.join(
        f'<a href="{h}"{CUR if h == active else ""}>{hi} <small>{en}</small></a>'
        for h, hi, en in NAV)
    banner = ''
    if S.get('staging_notice'):
        banner = ('<div class="stage-note" role="note">स्टेजिंग प्रीव्यू: टेक्स्ट, फ़ोटो और ख़रीदने के लिंक अभी प्लेसहोल्डर हैं। '
                  '<span>Staging preview: text, images and buy links are placeholders.</span></div>\n')
    return f'''{banner}<header class="site-head lw-head">
  <div class="wrap">
    <a class="brand" href="/learn/">
      <img class="mark" src="/assets/uyoon-tech-mark.svg" width="46" height="46" alt="">
      <span><span class="brand-name">Learn wid Uyoon</span><span class="brand-sub">by Uyoon Tech Solutions</span></span>
    </a>
    <nav class="nav lw-nav" aria-label="Learn">{links}<a href="/">Uyoon Tech</a></nav>
  </div>
</header>
'''

def footer():
    wa = ''
    if S['whatsapp']:
        num = re.sub(r'\D', '', S['whatsapp'])
        wa = f'<a href="https://wa.me/{num}" rel="noopener">WhatsApp: {e(S["whatsapp"])}</a>'
    else:
        wa = '<span class="todo">WhatsApp: नंबर जल्द / number coming soon</span>'
    return f'''<footer class="site-foot lw-foot">
  <div class="wrap">
    <div class="foot-cols">
      <div>
        <h3 class="foot-brand"><img src="/assets/uyoon-tech-mark.svg" width="32" height="32" alt="">Learn wid Uyoon</h3>
        <p>हिंदी में सीखें, अपने मोबाइल पर। Practical PDF books, courses and templates in Hindi.</p>
      </div>
      <div>
        <h3>Learn</h3>
        <a href="/learn/">सभी प्रोडक्ट / All products</a>
        <a href="/learn/bundles/">बंडल / Bundles</a>
        <a href="/learn/free/">फ़्री सैंपल / Free sample</a>
      </div>
      <div>
        <h3>मदद / Help</h3>
        <a href="/refund-policy/">रिफ़ंड नीति / Refund</a>
        <a href="/terms/">शर्तें / Terms</a>
        <a href="/privacy/">गोपनीयता / Privacy</a>
        <a href="/support/">संपर्क / Contact</a>
        <a href="mailto:{S['support_email']}">{S['support_email']}</a>
        {wa}
      </div>
    </div>
    <div class="legal-line">
      <span>© Learn wid Uyoon · a brand of {e(S['seller'])} · by Uyoon Tech Solutions</span>
      <span>CIN {e(S['seller_cin'])} · Indore, India</span>
    </div>
  </div>
</footer>
<!--page-end-->
</body>
</html>
'''

def cover(p, cls='cv', big=False, eager=False):
    """Real cover if products.json names one, else a styled placeholder made with CSS."""
    img = p.get('cover') if big else (p.get('thumb') or p.get('cover'))
    cat = CATS[p['category']]
    if img:
        w, h = (1280, 720) if big or not p.get('thumb') else (1000, 1000)
        return (f'<img class="{cls}" src="{e(img)}" width="{w}" height="{h}" alt="{e(p["hi"])}"'
                f'{"" if eager else LAZY} decoding="async">')
    return (f'<div class="{cls} cv-ph cat-{p["category"]}" role="img" aria-label="{e(p["hi"])}">'
            f'<span class="cv-cat">{e(cat["en"])}</span><b>{e(p["hi"])}</b><i>{e(p["en"])}</i>'
            f'<span class="cv-brand">Learn wid Uyoon</span></div>')

def buy_buttons(item, kind, where):
    """Two buy buttons. kind = 'product' or 'bundle'. Empty link -> disabled 'coming soon'."""
    pid = item.get('slug')
    def btn(link, region, hi, en, price, cur):
        data = (f'data-buy="{region}" data-item="{e(pid)}" data-kind="{kind}" data-name="{e(item["en"])}" '
                f'data-price="{price}" data-currency="{cur}" data-where="{where}"')
        cls = 'btn buy buy-' + region
        if link:
            return f'<a class="{cls}" href="{e(link)}" rel="noopener" {data}><b>{hi}</b><small>{en}</small></a>'
        return f'<span class="{cls} buy-off" aria-disabled="true" {data}><b>{hi}</b><small>{en} · जल्द / coming soon</small></span>'
    return ('<div class="buy-row">'
            + btn(item.get('india_link'), 'india', 'भारत से ख़रीदें (UPI)', f'Buy in India · {inr(item["price_inr"])}', item['price_inr'], 'INR')
            + btn(item.get('intl_link'), 'intl', 'International / Gulf (Card)', f'विदेश से · {usd(item["price_usd"])}', item['price_usd'], 'USD')
            + '</div><p class="ref-note" hidden></p>')

def price_block(item, sep=False):
    s = ''
    if sep:
        s = f'<s>{inr(item["sep_inr"])}</s> '
    return (f'<div class="price"><span class="p-in">{s}<b>{inr(item["price_inr"])}</b> <small>भारत / India</small></span>'
            f'<span class="p-us">{("<s>" + usd(item["sep_usd"]) + "</s> ") if sep else ""}<b>{usd(item["price_usd"])}</b> <small>International / Gulf</small></span></div>')

def product_card(p, i):
    cat = CATS[p['category']]
    price = ('<span class="pc-price"><b>फ़्री / Free</b></span>' if p.get('free')
             else f'<span class="pc-price"><b>{inr(p["price_inr"])}</b> <small>· {usd(p["price_usd"])}</small></span>')
    return f'''<a class="pc" href="{url_of(p)}" data-cat="{p['category']}" data-reveal style="--d:{i % 6}">
  <span class="pc-img">{cover(p)}</span>
  <span class="pc-body">
    <span class="chip cat-{p['category']}">{e(cat_label(cat))}</span>
    <b class="pc-title">{e(p['hi'])}</b>
    <span class="pc-en">{e(p['en'])}</span>
    <span class="pc-line">{e(p['tagline'])}</span>
    <span class="pc-foot">{price}<span class="pc-go">देखें / View →</span></span>
  </span>
</a>'''

def bundle_card(b, compact=False):
    items = ''.join(f'<li><a href="{url_of(BY_ID[i])}">{e(BY_ID[i]["hi"])}</a></li>' for i in b['products'])
    save = round(100 - 100 * b['price_inr'] / b['sep_inr'])
    return f'''<article class="bc" id="{b['slug']}" data-reveal>
  <div class="bc-top"><span class="pill">{save}% बचत / save {save}%</span><h3>{e(b['hi'])}</h3><p class="bc-en">{e(b['en'])} · {len(b['products'])} प्रोडक्ट</p></div>
  <p>{e(b['tagline'])}</p>
  {'' if compact else '<ul class="bc-list">' + items + '</ul>'}
  {price_block(b, sep=True)}
  <p class="sep-note">अलग-अलग ख़रीदने पर / bought separately: <s>{inr(b['sep_inr'])}</s></p>
  {buy_buttons(b, 'bundle', 'bundle')}
</article>'''

def write(rel, text):
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')

def org():
    return {"@type": "Organization", "name": S['seller'], "brand": "Learn wid Uyoon", "url": SITE + '/learn/', "email": S['support_email']}

# ---------- /learn/ ----------

def build_index():
    chips = '<button type="button" class="fchip" data-filter="all" aria-pressed="true">सभी <small>All</small></button>' + ''.join(
        f'<button type="button" class="fchip cat-{c["id"]}" data-filter="{c["id"]}" aria-pressed="false">{e(c["hi"])} <small>{e(c["en"])}</small></button>'
        for c in CFG['categories'])
    cards = '\n'.join(product_card(p, i) for i, p in enumerate(PRODUCTS))
    stack = ''.join(f'<span class="hs-{i}">{cover(BY_ID[pid])}</span>' for i, pid in enumerate([7, 6, 9]))
    full = BUNDLES[-1]
    items = [{"@type": "ListItem", "position": i + 1, "url": SITE + url_of(p), "name": p['en']} for i, p in enumerate(PRODUCTS)]
    schema = {"@context": "https://schema.org", "@type": "ItemList", "name": "Learn wid Uyoon", "itemListElement": items}
    body = f'''<section class="lw-hero">
  <div class="wrap lw-hero-in">
    <div class="lw-copy">
      <span class="eyebrow">Learn wid Uyoon</span>
      <h1>हिंदी में सीखें, <em>अपने मोबाइल पर।</em></h1>
      <p class="lead">करियर, बिज़नेस, AI और परिवार के लिए आसान PDF किताबें, कोर्स और टेम्पलेट। ₹99 से शुरू। पेमेंट के तुरंत बाद फ़ाइल ईमेल पर।</p>
      <p class="lead-en">Practical books, courses and templates in Hindi. From ₹99 in India, US$3 abroad.</p>
      <div class="hero-actions">
        <a class="btn btn-amber" href="#grid"><b>प्रोडक्ट देखें</b>&nbsp;<small>· Browse</small></a>
        <a class="btn btn-ghost" href="/learn/free/"><b>फ़्री सैंपल</b>&nbsp;<small>· Free sample</small></a>
      </div>
    </div>
    <div class="hero-stack" aria-hidden="true">{stack}<span class="scan"></span></div>
  </div>
</section>

<main>
  <section class="section" id="grid">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">सभी प्रोडक्ट · All products</span><h2>आप क्या सीखना चाहते हैं?</h2></div>
      <div class="filters" role="group" aria-label="Filter">{chips}</div>
      <div class="pgrid">
{cards}
      </div>
    </div>
  </section>

  <section class="section lw-bundle-cta">
    <div class="wrap cta-row" data-reveal>
      <div><span class="eyebrow">बंडल · Bundles</span><h2>साथ में लें, ज़्यादा बचाएँ</h2>
      <p>{len(BUNDLES)} बंडल, {MAX_SAVE}% तक की बचत। पूरी लाइब्रेरी: <s>{inr(full['sep_inr'])}</s> <b>{inr(full['price_inr'])}</b></p></div>
      <a class="btn btn-navy" href="/learn/bundles/"><b>बंडल देखें</b>&nbsp;<small>· See bundles</small></a>
    </div>
  </section>

  {trust_block()}
</main>
'''
    write('learn/index.html',
          head('Learn wid Uyoon: हिंदी PDF कोर्स, किताबें और टेम्पलेट | Hindi courses & ebooks',
               'करियर, बिज़नेस, AI और परिवार के लिए हिंदी PDF कोर्स और टेम्पलेट, ₹99 से। Hindi PDF courses, ebooks and templates for career, business, AI and family.',
               '/learn/', schema=schema) + header('/learn/') + body + footer())

def trust_block():
    return f'''<section class="section trust">
    <div class="wrap cols-2">
      <div class="section-head" data-reveal><span class="eyebrow">Learn wid Uyoon के बारे में · About</span>
        <h2>आसान हिंदी, असली काम की बातें</h2>
        <p>Learn wid Uyoon, Uyoon Tech Solutions का लर्निंग ब्रांड है, जो {e(S['seller'])} (Indore) की यूनिट है। हम वही ऐप और टूल बनाते हैं जो भारत और Gulf में लोग रोज़ इस्तेमाल करते हैं, और वही अनुभव इन किताबों में आसान हिंदी में लिखा है।</p>
      </div>
      <ul class="trust-list" data-reveal>
        <li><b>सुरक्षित पेमेंट</b><span>UPI (भारत) और कार्ड (International) भरोसेमंद चेकआउट से। Secure checkout.</span></li>
        <li><b>तुरंत डिलीवरी</b><span>पेमेंट के बाद फ़ाइल सीधे आपके ईमेल पर। Instant email delivery.</span></li>
        <li><b>मोबाइल पर पढ़ें</b><span>हर फ़ाइल फ़ोन पर खुलती है। Opens on any phone.</span></li>
        <li><b>असली कंपनी</b><span>{e(S['seller'])}, CIN {e(S['seller_cin'])}. मदद: {e(S['support_email'])}</span></li>
      </ul>
    </div>
  </section>'''

# ---------- /learn/<slug>/ ----------

def faq_block(item_name=None):
    qs = ''.join(f'<details data-reveal><summary>{e(f["q"])}</summary><p>{e(f["a"])}</p></details>' for f in CFG['faq'])
    return f'''<section class="section" id="faq"><div class="wrap narrow">
    <div class="section-head"><span class="eyebrow">सवाल-जवाब · FAQ</span><h2>अक्सर पूछे जाने वाले सवाल</h2></div>
    <div class="faq">{qs}</div>
    <p class="faq-more"><a href="/refund-policy/">रिफ़ंड नीति पढ़ें / Read the refund policy</a></p>
  </div></section>'''

def previews(p):
    imgs = p.get('previews') or []
    if imgs:
        tiles = ''.join(f'<figure class="pv-wrap" data-reveal><img class="pv" src="{e(src)}" alt="{e(p["hi"])}: पेज {i + 1}" loading="lazy" decoding="async" draggable="false"><span class="wm" aria-hidden="true">Learn wid Uyoon</span></figure>'
                        for i, src in enumerate(imgs[:4]))
    else:
        tiles = ''.join(f'<figure class="pv-wrap pv-ph" data-reveal><div class="pv-page"><b>{e(p["hi"])}</b>'
                        f'<span>{e(p["inside"][i % len(p["inside"])])}</span><i></i><i></i><i></i><i></i></div>'
                        f'<span class="wm" aria-hidden="true">Learn wid Uyoon</span></figure>' for i in range(3))
    return f'<div class="pv-grid">{tiles}</div>'

def related_bundle(p):
    own = [b for b in BUNDLES if p['id'] in b['products']]
    pick = [b for b in own if b['slug'] != 'full-library'][:1]
    full = BUNDLES[-1]
    if full not in pick:
        pick.append(full)
    return ''.join(bundle_card(b, compact=True) for b in pick)

def build_product(p):
    cat = CATS[p['category']]
    path = url_of(p)
    title = f"{p['hi']} | {p['seo_en']} – Learn wid Uyoon"
    desc = f"{p['tagline']} {p['seo_en']}. India {inr(p['price_inr'])} (UPI), International {usd(p['price_usd'])}."
    og = (SITE + p['cover']) if p.get('cover', '').startswith('/') else (p.get('cover') or None)
    offers = [{"@type": "Offer", "price": str(p['price_inr']), "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": SITE + path, "seller": org()},
              {"@type": "Offer", "price": str(p['price_usd']), "priceCurrency": "USD", "availability": "https://schema.org/InStock", "url": SITE + path, "seller": org()}]
    schema = {"@context": "https://schema.org", "@type": "Product", "name": p['en'], "alternateName": p['hi'],
              "description": p['tagline'], "category": cat['en'], "brand": {"@type": "Brand", "name": "Learn wid Uyoon"},
              "sku": f"LWU-{p['id']:02d}", "offers": offers}
    if og:
        schema['image'] = og
    who = ''.join(f'<li>{e(x)}</li>' for x in p['for_whom'])
    ben = ''.join(f'<li>{e(x)}</li>' for x in p['benefits'])
    inside = ''.join(f'<li><span class="lv">{i + 1:02d}</span>{e(x)}</li>' for i, x in enumerate(p['inside']))
    body = f'''<main class="pp" data-product="{p['slug']}" data-name="{e(p['en'])}" data-price="{p['price_inr']}" data-category="{cat['en']}">
  <section class="pp-hero">
    <div class="wrap pp-hero-in">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="/learn/">Learn</a> / <a href="/learn/#grid" data-cat-link="{p['category']}">{e(cat['hi'])}</a></nav>
      <div class="pp-cover">{cover(p, 'cv cv-big', big=True, eager=True)}<span class="scan"></span></div>
      <div class="pp-head">
        <span class="chip cat-{p['category']}">{e(cat_label(cat))} · {e(p['format'])}</span>
        <h1>{e(p['hi'])}</h1>
        <p class="pp-en">{e(p['en'])}</p>
        <p class="lead">{e(p['tagline'])}</p>
        <ul class="ben">{ben}</ul>
        {price_block(p)}
        {buy_buttons(p, 'product', 'top')}
        <p class="pay-note">पेमेंट के तुरंत बाद फ़ाइल ईमेल पर · File by email right after payment</p>
      </div>
    </div>
  </section>

  <section class="section"><div class="wrap cols-2">
    <div data-reveal><span class="eyebrow">किसके लिए · Who is it for</span><h2>यह आपके लिए है अगर…</h2><ul class="who">{who}</ul></div>
    <div data-reveal><span class="eyebrow">अंदर क्या है · What's inside</span><h2>लेवल और चैप्टर</h2><ol class="inside">{inside}</ol></div>
  </div></section>

  <section class="section"><div class="wrap">
    <div class="section-head"><span class="eyebrow">प्रीव्यू · Preview</span><h2>अंदर के कुछ पेज</h2><p>छोटे साइज़ के सैंपल पेज, वॉटरमार्क के साथ। Low-resolution sample pages.</p></div>
    {previews(p)}
  </div></section>

  {trust_block()}

  {faq_block()}

  <section class="section" id="reviews"><div class="wrap narrow">
    <div class="section-head"><span class="eyebrow">रिव्यू · Reviews</span><h2>ख़रीदारों की राय</h2></div>
    <p class="empty-reviews">अभी कोई रिव्यू नहीं। हम सिर्फ़ असली ख़रीदारों के रिव्यू दिखाएँगे। No reviews yet; only real buyer reviews will appear here.</p>
  </div></section>

  <section class="section buy-again"><div class="wrap">
    <div class="buy-final" data-reveal>
      <div><span class="eyebrow">अभी ख़रीदें · Buy now</span><h2>{e(p['hi'])}</h2>{price_block(p)}</div>
      {buy_buttons(p, 'product', 'bottom')}
    </div>
    <div class="section-head" style="margin-top:48px"><span class="eyebrow">बंडल में और बचत · Save with a bundle</span><h2>यह प्रोडक्ट इन बंडल में भी है</h2></div>
    <div class="bgrid">{related_bundle(p)}</div>
  </div></section>
</main>
'''
    write(f"learn/{p['slug']}/index.html", head(title, desc, path, og_image=og, schema=schema) + header(None) + body + footer())

# ---------- /learn/bundles/ ----------

def build_bundles():
    cards = '\n'.join(bundle_card(b) for b in BUNDLES)
    schema = {"@context": "https://schema.org", "@type": "ItemList", "name": "Learn wid Uyoon bundles", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": b['en'], "alternateName": b['hi'], "description": b['tagline'],
         "brand": {"@type": "Brand", "name": "Learn wid Uyoon"}, "url": f"{SITE}/learn/bundles/#{b['slug']}",
         "offers": [{"@type": "Offer", "price": str(b['price_inr']), "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": f"{SITE}/learn/bundles/#{b['slug']}"},
                    {"@type": "Offer", "price": str(b['price_usd']), "priceCurrency": "USD", "availability": "https://schema.org/InStock", "url": f"{SITE}/learn/bundles/#{b['slug']}"}]}}
        for i, b in enumerate(BUNDLES)]}
    body = f'''<section class="lw-hero lw-hero-sm"><div class="wrap">
  <span class="eyebrow">बंडल · Bundles</span>
  <h1>साथ में लें, <em>ज़्यादा बचाएँ।</em></h1>
  <p class="lead">5 बंडल, हर एक में अलग-अलग ख़रीदने से कम कीमत। Save up to {MAX_SAVE}% with a bundle.</p>
</div></section>
<main><section class="section"><div class="wrap"><div class="bgrid">
{cards}
</div></div></section>
{faq_block()}
</main>
'''
    write('learn/bundles/index.html',
          head('बंडल: हिंदी कोर्स और PDF पर बचत | Hindi course bundles – Learn wid Uyoon',
               'Gulf Success, Business Growth, Career, Creator और Full Library बंडल। Save on Hindi PDF courses and templates bundles.',
               '/learn/bundles/', schema=schema) + header('/learn/bundles/') + body + footer())

# ---------- /learn/free/ ----------

def build_free():
    p = BY_ID[0]
    body = f'''<section class="lw-hero lw-hero-sm"><div class="wrap free-in">
  <div>
    <span class="eyebrow">फ़्री सैंपल · Free sample</span>
    <h1>{e(p['hi'])}</h1>
    <p class="lead">{e(p['tagline'])}</p>
    <p class="lead-en">Get 10 ready-to-use Hindi AI prompts by email. Free.</p>
  </div>
  <form class="free-form" id="free-form" novalidate>
    <label>आपका नाम / Your name<input name="name" autocomplete="name" required maxlength="80"></label>
    <label>ईमेल / Email<input name="email" type="email" autocomplete="email" required maxlength="120" inputmode="email"></label>
    <label class="consent"><input type="checkbox" name="consent" required> मैं सहमत हूँ कि Learn wid Uyoon ({e(S['seller'])}) मुझे यह सैंपल और नए प्रोडक्ट की जानकारी ईमेल करे। कभी भी अनसब्सक्राइब कर सकते हैं। <small>I agree to receive this sample and product updates by email; I can unsubscribe any time. See the <a href="/privacy/">Privacy Policy</a>.</small></label>
    <input type="text" name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
    <button class="btn btn-amber" type="submit"><b>सैंपल भेजें</b>&nbsp;<small>· Send me the sample</small></button>
    <p class="form-msg" role="status" aria-live="polite"></p>
  </form>
</div></section>
<main>
  <section class="section"><div class="wrap">
    <div class="section-head"><span class="eyebrow">और भी · More</span><h2>पसंद आया? पूरी किताब देखें</h2></div>
    <div class="pgrid">{product_card(BY_ID[3], 0)}{product_card(BY_ID[4], 1)}</div>
  </div></section>
</main>
'''
    write('learn/free/index.html',
          head('फ़्री: 10 हिंदी AI प्रॉम्प्ट्स | Free Hindi AI prompts – Learn wid Uyoon',
               'ChatGPT और Gemini के लिए 10 हिंदी AI प्रॉम्प्ट्स फ़्री में ईमेल पर पाएँ। Free Hindi AI prompts sample by email.',
               '/learn/free/') + header('/learn/free/') + body + footer())

# ---------- policy pages ----------

POLICY_HEAD = {
    'refund-policy': ('रिफ़ंड नीति', 'Refund Policy'),
    'terms': ('नियम और शर्तें', 'Terms of Sale'),
    'privacy': ('गोपनीयता नीति', 'Privacy Policy'),
}

def policy_text(kind):
    seller, addr, mail = e(S['seller']), e(S['seller_address']), e(S['support_email'])
    gro = e(S['grievance_officer'])
    contact = f'<p>{seller}, {addr}. Email: <a href="mailto:{mail}">{mail}</a>. Grievance Officer: {gro}, same address and email.</p>'
    if kind == 'refund-policy':
        return ('<div class="sum"><b>संक्षेप में:</b> डिजिटल फ़ाइल होने की वजह से सामान्य तौर पर रिफ़ंड नहीं होता। लेकिन अगर फ़ाइल नहीं खुलती, ग़लत फ़ाइल मिली, फ़ाइल नहीं मिली या दो बार पेमेंट कट गया, तो 7 दिन के अंदर लिखें: हम फ़ाइल ठीक करेंगे या पूरा पैसा लौटाएँगे।</div>'
                f'<h2>1. Digital products</h2><p>Learn wid Uyoon is a brand of {seller}. All products are digital files (PDF books, courses, spreadsheets and design templates) delivered by email or download right after payment. Because a digital file cannot be returned, purchases are generally not refundable once the file has been delivered.</p>'
                '<h2>2. When we refund</h2><ul><li>You were charged twice for the same order.</li><li>You did not receive the file and we cannot deliver it within 48 hours of your message.</li><li>The file is damaged, does not open, or is not the product you bought, and we cannot fix it.</li><li>The product is materially different from its description on this website.</li></ul>'
                '<h2>3. How to ask</h2><p>Write to us within 7 days of purchase with your order email, the product name and the payment reference (UPI transaction ID or Gumroad receipt). We reply within 2 working days.</p>'
                '<h2>4. How refunds are paid</h2><p>Approved refunds go back to the original payment method: UPI and Indian payments through our India checkout provider, international card payments through Gumroad. Banks usually take 5 to 7 working days to show the amount.</p>'
                '<h2>5. Bundles</h2><p>A bundle is one purchase. If one file in a bundle has a problem we fix or replace that file; a partial refund is given only if we cannot.</p>'
                f'<h2>6. Contact</h2>{contact}')
    if kind == 'terms':
        return ('<div class="sum"><b>संक्षेप में:</b> आप जो फ़ाइल ख़रीदते हैं वह सिर्फ़ आपके निजी इस्तेमाल के लिए है। उसे शेयर करना, दोबारा बेचना या इंटरनेट पर डालना मना है। हर फ़ाइल पर ख़रीदार का ईमेल छपा होता है।</div>'
                f'<h2>1. Who we are</h2><p>These terms are an agreement between you and {seller} (CIN {e(S["seller_cin"])}), {addr}, which runs the Learn wid Uyoon store through its unit Uyoon Tech Solutions ("we", "us").</p>'
                '<h2>2. Products and prices</h2><p>We sell digital educational products. Prices are shown in Indian rupees for buyers in India and in US dollars for international buyers, and include applicable taxes unless stated otherwise. We may change prices at any time; the price shown at checkout applies to your order.</p>'
                '<h2>3. Payment and delivery</h2><p>Payments in India are taken by our India checkout provider (UPI and other Indian methods). International payments are taken by Gumroad, which acts as the seller of record for those orders and applies its own terms. The file is delivered by email or download link after successful payment. This website does not store your card or UPI details.</p>'
                '<h2>4. Licence</h2><p>When you buy a product you get a personal, non-transferable licence to use it for your own learning or your own business. You may print it for yourself. You may not share, resell, upload, publish or distribute the file or any part of it, or remove the buyer details printed on it. Templates may be used to make posts for your own business. Breaking these rules ends your licence and may lead to legal action under the Copyright Act, 1957.</p>'
                '<h2>5. Content</h2><p>Our products teach skills in good faith. They are not financial, legal, immigration or professional advice, and we do not promise any job, income or result. Information about other platforms (for example job portals, marketplaces or ad platforms) may change after publication.</p>'
                '<h2>6. Refunds</h2><p>See the <a href="/refund-policy/">Refund Policy</a>.</p>'
                '<h2>7. Agent and referral codes</h2><p>If you arrive through an agent or referral link, the code is stored in a cookie for 30 days and passed to the checkout so the agent can be credited. It does not change the price unless a discount is shown.</p>'
                '<h2>8. Liability</h2><p>To the extent the law allows, our total liability for any claim about a product is limited to the amount you paid for it. Your mandatory rights under the Consumer Protection Act, 2019 (or the consumer law of your country) are not affected.</p>'
                '<h2>9. Law and disputes</h2><p>These terms are governed by the laws of India. Please contact us first; most problems can be solved quickly. Courts at Indore, Madhya Pradesh have jurisdiction, without affecting any right you have to bring a claim in your own country.</p>'
                f'<h2>10. Contact</h2>{contact}')
    return ('<div class="sum"><b>संक्षेप में:</b> हम सिर्फ़ वही जानकारी लेते हैं जो ऑर्डर और फ़्री सैंपल के लिए ज़रूरी है (नाम, ईमेल)। हम आपका डेटा बेचते नहीं। पेमेंट की जानकारी (कार्ड, UPI) हमारे पास नहीं आती।</div>'
            f'<h2>1. Who is responsible</h2><p>{seller}, {addr}, runs the Learn wid Uyoon store on tech.utplgroup.com through its unit Uyoon Tech Solutions and is responsible for your personal data under the Digital Personal Data Protection Act, 2023.</p>'
            '<h2>2. What we collect</h2><ul><li><b>Free sample form:</b> your name, email and your consent, to send the sample and, if you agreed, product updates.</li><li><b>Orders:</b> the checkout provider (India checkout or Gumroad) shares your name, email, product and payment status with us so we can deliver and support your order. Card and UPI details stay with the payment provider.</li><li><b>Referral and campaign codes:</b> a ref code and UTM parameters from the link you clicked, stored in a cookie for up to 30 days.</li><li><b>Usage data:</b> if analytics are switched on, Google Analytics 4 and the Meta Pixel record pages viewed and buttons clicked, using cookies.</li></ul>'
            '<h2>3. Why we use it</h2><p>To deliver products, answer support requests, credit agents, prevent fraud and piracy (for example by printing the buyer email on files), measure which pages and campaigns work, and, only with your consent, send product updates.</p>'
            '<h2>4. Who we share it with</h2><p>Only with service providers that help us run the store: the payment and delivery platforms, our email or spreadsheet tool for the free sample, Google (Analytics) and Meta (Pixel). We do not sell your data.</p>'
            '<h2>5. How long we keep it</h2><p>Order records are kept as long as tax and accounting law requires (usually 8 years). Free-sample contacts are kept until you unsubscribe or ask us to delete them.</p>'
            '<h2>6. Your rights</h2><p>You can ask to see, correct or delete your data, withdraw consent to emails at any time (every email has an unsubscribe link), and complain to our Grievance Officer. We answer within 30 days.</p>'
            f'<h2>7. Contact and Grievance Officer</h2>{contact}')

def build_policy(kind):
    hi, en = POLICY_HEAD[kind]
    draft = '<p class="draft-flag">ड्राफ़्ट: अंतिम टेक्स्ट आने तक / Draft until the final text is approved</p>' if S.get('staging_notice') else ''
    body = f'''<section class="lw-hero lw-hero-sm"><div class="wrap">
  <span class="eyebrow">Learn wid Uyoon · {e(S['seller'])}</span>
  <h1>{hi} <em>/ {en}</em></h1>
  <p class="lead">Last updated: {e(S['updated'])}</p>
</div></section>
<main><section class="section"><div class="wrap narrow legal-body">
{draft}{policy_text(kind)}
</div></section></main>
'''
    write(f'{kind}/index.html', head(f'{hi} / {en} – Learn wid Uyoon ({S["seller"]})',
                                       f'{en} of the Learn wid Uyoon store, run by {S["seller"]}.', f'/{kind}/') + header(None) + body + footer())

# ---------- sitemap ----------

def build_sitemap():
    sm = ROOT / 'sitemap.xml'
    text = sm.read_text(encoding='utf-8')
    text = re.sub(r'  <!-- learn:start -->.*?<!-- learn:end -->\n', '', text, flags=re.S)
    paths = ['/learn/', '/learn/bundles/', '/learn/free/'] + [url_of(p) for p in PAID] + ['/refund-policy/', '/terms/', '/privacy/']
    lines = ''.join(f'  <url><loc>{SITE}{x}</loc><lastmod>{S["updated"]}</lastmod></url>\n' for x in paths)
    block = f'  <!-- learn:start -->\n{lines}  <!-- learn:end -->\n'
    text = text.replace('</urlset>', block + '</urlset>')
    sm.write_text(text, encoding='utf-8')

def main():
    assert all(not str(v).lower().endswith('.pdf') for p in PRODUCTS for v in p.values() if isinstance(v, str)), 'No .pdf links in products.json'
    build_index()
    for p in PAID:
        build_product(p)
    build_bundles()
    build_free()
    for k in POLICY_HEAD:
        build_policy(k)
    build_sitemap()
    print(f'Built Learn: {len(PAID)} product pages, {len(BUNDLES)} bundles, free sample, 3 policy pages.')

if __name__ == '__main__':
    main()
