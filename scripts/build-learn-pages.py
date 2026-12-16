#!/usr/bin/env python3
"""Builds the Learn Wid Uyoon landing page (/learn/) from learn/products.json.

    python3 scripts/build-learn-pages.py

Every Buy link = store_url + "/l/" + slug + "?" + utm (store_url is set once in products.json, so a
Gumroad username change is one line). Products with "live": false are hidden. Gumroad takes payment
and delivers the files: only cover images live on this site. CI fails if learn/index.html drifts from
products.json, or if a PDF, Excel or ZIP file or link appears anywhere in the site."""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'learn' / 'products.json').read_text(encoding='utf-8'))
SITE = 'https://tech.utplgroup.com'
STORE = CFG['store_url'].rstrip('/')
e = html.escape
LIVE = [p for p in CFG['products'] if p.get('live')]
FREE = next((p for p in LIVE if not p['price_inr']), None)

def link(p):
    return f"{STORE}/l/{p['slug']}?{CFG['utm']}"

ICON = {
    'hindi': '<path d="M4 5h16v11H8l-4 4z"/><path d="M8 9h8M8 12h5"/>',
    'fast': '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    'tools': '<path d="M9 11l3 3 8-8"/><path d="M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h9"/>',
    'tap': '<path d="M9 11V5a2 2 0 0 1 4 0v6"/><path d="M13 9a2 2 0 0 1 4 0v2a2 2 0 0 1 4 0v3a7 7 0 0 1-7 7h-1a7 7 0 0 1-6-3l-3-5a2 2 0 0 1 3-2l2 2"/>',
    'pay': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
}
def icon(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg>'

def card(p, i):
    badge = ''
    if p.get('badge') == 'free':
        badge = '<span class="badge b-free">FREE</span>'
    elif p.get('badge') == 'popular':
        badge = '<span class="badge b-pop">लोकप्रिय / Popular</span>'
    free = not p['price_inr']
    price = '<b>मुफ़्त</b> <small>/ Free</small>' if free else f'<b>₹{p["price_inr"]:,}</b>'
    label = 'मुफ़्त लें / Get free' if free else 'ख़रीदें / Buy'
    return f'''<article class="pc" data-cat="{e(p['category'])}" data-reveal style="--d:{i % 4}">
  <div class="pc-img"><img src="{e(p['cover'])}" width="800" height="450" alt="{e(p['title'])}"{'' if i < 2 else ' loading="lazy"'} decoding="async">{badge}</div>
  <div class="pc-body">
    <h3>{e(p['title'])}</h3>
    <p><span class="k">क्या है:</span> {e(p['what'])}</p>
    <p><span class="k">किसके लिए:</span> {e(p['who'])}</p>
    <div class="pc-foot"><span class="pc-price">{price}</span><a class="buy" href="{e(link(p))}" target="_blank" rel="noopener" data-buy>{label}</a></div>
  </div>
</article>'''

def build():
    cats = CFG['categories']
    used = [c for c in cats if any(p['category'] == c for p in LIVE)]
    chips = '<button type="button" class="fchip" data-filter="all" aria-pressed="true">सभी <small>(All)</small></button>' + ''.join(
        f'<button type="button" class="fchip" data-filter="{c}" aria-pressed="false">{e(cats[c])}</button>' for c in used)
    cards = '\n'.join(card(p, i) for i, p in enumerate(LIVE))
    free_btn = (f'<a class="btn-main" href="{e(link(FREE))}" target="_blank" rel="noopener" data-buy>मुफ़्त सैंपल लें <small>/ Get Free Sample</small></a>'
                if FREE else '')
    banner = ('<div class="stage-note" role="note">स्टेजिंग प्रीव्यू · Staging preview</div>\n') if CFG.get('staging_notice') else ''
    title = 'Learn Wid Uyoon – हिंदी में कोर्स, ई-बुक और टूल्स | Hindi courses, ebooks and templates'
    desc = 'आसान हिंदी में Gulf Job Kit, English, Accounting, Meta Ads, Online Marketing, AI प्रॉम्प्ट और बहुत कुछ। ₹149 से शुरू, फ़ाइल तुरंत ईमेल पर।'
    faq = [('फ़ाइल कैसे मिलेगी?', 'पेमेंट के तुरंत बाद आपके ईमेल पर लिंक आता है। Gumroad Library में भी हमेशा रहती है।'),
           ('क्या मोबाइल पर खुलेगी?', 'हाँ, PDF मोबाइल, टैबलेट और लैपटॉप सब पर खुलती है। Excel फ़ाइल मोबाइल पर Google Sheets में भी चलती है।'),
           ('पेमेंट कैसे करें?', 'Gumroad पर UPI, डेबिट/क्रेडिट कार्ड। विदेश (Gulf आदि) से कार्ड से।'),
           ('सवाल हो तो?', 'support@utplgroup.com पर लिखिए।')]
    faq_html = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq).replace(
        'support@utplgroup.com पर', '<a href="mailto:support@utplgroup.com">support@utplgroup.com</a> पर')
    schema = {"@context": "https://schema.org", "@type": "ItemList", "name": "Learn Wid Uyoon", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": p['title'], "description": p['what'], "image": SITE + p['cover'],
         "brand": {"@type": "Brand", "name": "Learn Wid Uyoon"},
         "offers": {"@type": "Offer", "price": str(p['price_inr']), "priceCurrency": "INR", "availability": "https://schema.org/InStock", "url": link(p)}}}
        for i, p in enumerate(LIVE)]}
    page = f'''<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/learn/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Learn Wid Uyoon">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/learn/">
<meta property="og:image" content="{SITE}/assets/learn/og-gulf-job-kit.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="675">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1F4E85">
<link rel="icon" type="image/svg+xml" href="/assets/uyoon-tech-icon.svg">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/assets/learn.css">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False, separators=(',', ':'))}</script>
<script src="/assets/learn.js" defer></script>
</head>
<body class="lwu">
<!--page-start-->
{banner}<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="/learn/"><img src="/assets/learn/badge.webp" width="44" height="44" alt=""><span><b>Learn Wid Uyoon</b><small>by Uyoon Tech Solutions</small></span></a>
    <nav aria-label="Main"><a href="/">Home</a><a href="/learn/" aria-current="page">Learn</a><a href="/support/">Support</a></nav>
  </div>
</header>

<section class="hero">
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="tagline">देखें, सोचें, समझें</p>
      <h1>आसान हिंदी में सीखिए: <em>नौकरी, इंग्लिश, बिज़नेस और AI</em></h1>
      <p class="sub">किताबें, कोर्स और टूल्स जो सच में काम आएँ। मोबाइल पर पढ़ें, ख़रीदते ही फ़ाइल ईमेल पर।</p>
      <div class="actions">{free_btn}<a class="btn-line" href="#products">सारे प्रोडक्ट देखें <small>/ View all</small></a></div>
    </div>
    <div class="hero-logo"><img src="/assets/learn/logo.webp" width="400" height="320" alt="Learn Wid Uyoon: देखें, सोचें, समझें"></div>
  </div>
</section>

<main>
  <section class="why">
    <div class="wrap why-grid">
      <div class="box" data-reveal>{icon('hindi')}<h2>आसान हिंदी</h2><p>मुश्किल बातें सीधी भाषा में, कोई भारी शब्द नहीं</p></div>
      <div class="box" data-reveal style="--d:1">{icon('fast')}<h2>सस्ता और तुरंत</h2><p>₹149 से शुरू, पेमेंट के बाद फ़ाइल तुरंत ईमेल पर</p></div>
      <div class="box" data-reveal style="--d:2">{icon('tools')}<h2>काम की चीज़ें</h2><p>हर किताब में स्टेप-बाय-स्टेप तरीका, चेकलिस्ट और अभ्यास</p></div>
    </div>
  </section>

  <section class="products" id="products">
    <div class="wrap">
      <h2 class="sec-title">सारे प्रोडक्ट <small>/ All products</small></h2>
      <div class="filters" role="group" aria-label="Category">{chips}</div>
      <p class="ref-note" hidden></p>
      <div class="grid">
{cards}
      </div>
    </div>
  </section>

  <section class="how">
    <div class="wrap">
      <h2 class="sec-title">ख़रीदना कैसे काम करता है <small>/ How buying works</small></h2>
      <ol class="steps">
        <li data-reveal>{icon('tap')}<span>“ख़रीदें” दबाइए</span></li>
        <li data-reveal style="--d:1">{icon('pay')}<span>UPI, कार्ड या कोई भी तरीका चुनकर पेमेंट कीजिए (Gumroad पर, 100% सुरक्षित)</span></li>
        <li data-reveal style="--d:2">{icon('mail')}<span>फ़ाइल तुरंत आपके ईमेल पर, और Gumroad Library में हमेशा के लिए</span></li>
      </ol>
    </div>
  </section>

  <section class="faq">
    <div class="wrap narrow">
      <h2 class="sec-title">सवाल-जवाब <small>/ FAQ</small></h2>
      {faq_html}
    </div>
  </section>

  <section class="disclaimer">
    <div class="wrap narrow">
      <p>ज़रूरी सूचना: हमारे सभी प्रोडक्ट सिर्फ़ जानकारी और मार्गदर्शन के लिए हैं। हम किसी भी नतीजे, जैसे नौकरी, कमाई, मुनाफ़ा, मार्क्स या बिज़नेस की सफलता, का कोई दावा या गारंटी नहीं करते। नियम, दाम और सरकारी प्रक्रिया बदल सकती है, ज़रूरी फ़ैसले से पहले आधिकारिक स्रोत से जाँच लें।</p>
    </div>
  </section>
</main>

<footer class="foot">
  <div class="wrap">
    <p>© Learn Wid Uyoon · by Uyoon Tech Solutions · देखें, सोचें, समझें</p>
    <p>Payments and downloads are handled securely by Gumroad. Questions: <a href="mailto:support@utplgroup.com">support@utplgroup.com</a></p>
  </div>
</footer>
<!--page-end-->
</body>
</html>
'''
    (ROOT / 'learn' / 'index.html').write_text(page, encoding='utf-8')

def sitemap():
    sm = ROOT / 'sitemap.xml'
    text = re.sub(r'  <!-- learn:start -->.*?<!-- learn:end -->\n', '', sm.read_text(encoding='utf-8'), flags=re.S)
    block = f'  <!-- learn:start -->\n  <url><loc>{SITE}/learn/</loc><lastmod>{CFG["updated"]}</lastmod></url>\n  <!-- learn:end -->\n'
    sm.write_text(text.replace('</urlset>', block + '</urlset>'), encoding='utf-8')

if __name__ == '__main__':
    for p in CFG['products']:
        assert re.fullmatch(r'[a-z0-9-]+', p['slug']), f"bad slug: {p['slug']}"
        assert p['category'] in CFG['categories'], f"unknown category: {p['category']}"
        assert not re.search(r'\.(pdf|xlsx?|zip)$', p['cover'], re.I), 'cover must be an image'
        if p.get('live'):
            assert (ROOT / p['cover'].lstrip('/')).exists(), f"missing cover: {p['cover']}"
    build()
    sitemap()
    print(f'Built learn/index.html: {len(LIVE)} live products ({len(CFG["products"]) - len(LIVE)} hidden).')
