#!/usr/bin/env python3
"""Builds the one-page "Learn wid Uyoon" store at /learn/ from learn/products.json.

    python3 scripts/build-learn-pages.py

Edit products.json (titles, prices, covers, Gumroad links), run this script and commit the output.
CI fails if learn/index.html drifts from products.json, or if a PDF or Excel file or link appears.
Gumroad takes payment and delivers the files; this site only shows cover images."""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / 'learn' / 'products.json').read_text(encoding='utf-8'))
S = CFG['settings']
SITE = 'https://tech.utplgroup.com'
e = html.escape
LAZY = ' loading="lazy"'

def inr(n): return '₹' + f'{n:,}'

def cover(item, i):
    if item.get('cover'):
        return (f'<img class="cv" src="{e(item["cover"])}" width="1280" height="720" alt="{e(item["hi"])}"'
                f'{"" if i < 4 else LAZY} decoding="async">')
    return (f'<div class="cv cv-ph tone-{i % 5}" role="img" aria-label="{e(item["hi"])}">'
            f'<b>{e(item["hi"])}</b><i>{e(item["en"])}</i><span class="cv-brand">Learn wid Uyoon</span></div>')

def card(item, i, bundle=False):
    free = not item['price_inr']
    if free:
        price = '<b>फ़्री</b> <small>/ Free</small>'
        label = 'फ़्री में लें / Get free'
    else:
        usd = f' <small>· US${item["price_usd"]:g}</small>' if item.get('price_usd') else ''
        price = f'<b>{inr(item["price_inr"])}</b>{usd}'
        label = 'ख़रीदें / Buy'
    if item.get('link'):
        btn = f'<a class="buy" href="{e(item["link"])}" target="_blank" rel="noopener">{label}</a>'
    else:
        btn = '<span class="buy buy-off" aria-disabled="true">जल्द / Soon</span>'
    tag = '<span class="tag">बंडल · Bundle</span>' if bundle else ''
    return f'''<article class="pc{' pc-bundle' if bundle else ''}" data-reveal style="--d:{i % 4}">
  <div class="pc-img">{cover(item, i)}{tag}</div>
  <div class="pc-body">
    <h3>{e(item['hi'])}</h3>
    <p class="pc-en">{e(item['en'])}</p>
    <p class="pc-line">{e(item['desc'])}</p>
    <div class="pc-foot"><span class="pc-price">{price}</span>{btn}</div>
  </div>
</article>'''

def build():
    store = S.get('gumroad_store')
    view_all = (f'<a class="btn btn-amber" href="{e(store)}" target="_blank" rel="noopener"><b>पूरी दुकान देखें</b>&nbsp;<small>/ View all</small></a>'
                if store else '<span class="btn btn-amber buy-off" aria-disabled="true"><b>पूरी दुकान देखें</b>&nbsp;<small>/ View all · जल्द</small></span>')
    products = '\n'.join(card(p, i) for i, p in enumerate(CFG['products']))
    bundles = '\n'.join(card(b, i, bundle=True) for i, b in enumerate(CFG['bundles']))
    banner = ('<div class="stage-note" role="note">स्टेजिंग प्रीव्यू: कवर और Gumroad लिंक अभी प्लेसहोल्डर हैं। '
              '<span>Staging preview: covers and Gumroad links are placeholders.</span></div>\n') if S.get('staging_notice') else ''
    title = 'Learn wid Uyoon: आसान हिंदी में किताबें, कोर्स और टेम्पलेट | Hindi ebooks & courses'
    desc = 'आसान हिंदी में किताबें, कोर्स और टेम्पलेट: करियर, बिज़नेस, AI और परिवार के लिए। Hindi ebooks, courses and templates by Uyoon Tech Solutions.'
    page = f'''<!doctype html>
<html lang="hi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/learn/">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/learn/">
<meta property="og:image" content="{SITE}/assets/learn/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F2F4D">
<link rel="icon" type="image/svg+xml" href="/assets/uyoon-tech-icon.svg">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700;800&family=Bricolage+Grotesque:opsz,wght@12..96,700&family=JetBrains+Mono:wght@500;600&display=swap">
<link rel="stylesheet" href="/assets/site.css">
<link rel="stylesheet" href="/assets/learn.css">
<script src="/assets/learn.js" defer></script>
</head>
<body class="learn">
<!--page-start-->
{banner}<header class="site-head">
  <div class="wrap">
    <a class="brand" href="/">
      <img class="mark" src="/assets/uyoon-tech-mark.svg" width="46" height="46" alt="">
      <span><span class="brand-name">Uyoon Tech Solutions</span><span class="brand-sub">Learn wid Uyoon</span></span>
    </a>
    <nav class="nav" aria-label="Main">
      <a href="/">Home</a>
      <a href="/learn/" aria-current="page">Learn</a>
      <a href="/support/">Support</a>
    </nav>
  </div>
</header>

<section class="lw-hero">
  <div class="wrap lw-hero-in">
    <div>
      <h1>Learn wid Uyoon</h1>
      <p class="by">by Uyoon Tech Solutions</p>
      <p class="lead">आसान हिंदी में किताबें, कोर्स और टेम्पलेट</p>
      <div class="hero-actions">{view_all}</div>
    </div>
  </div>
</section>

<main>
  <section class="section" id="products">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">प्रोडक्ट · Products</span><h2>किताबें, कोर्स और टेम्पलेट</h2></div>
      <div class="pgrid">
{products}
      </div>
    </div>
  </section>
  <section class="section" id="bundles">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">बंडल · Bundles</span><h2>साथ में लें, ज़्यादा बचाएँ</h2></div>
      <div class="pgrid">
{bundles}
      </div>
    </div>
  </section>
</main>

<footer class="site-foot">
  <div class="wrap">
    <p class="gum-note">Payments and downloads are handled securely by Gumroad.</p>
    <div class="legal-line">
      <span>© Learn wid Uyoon · by Uyoon Tech Solutions</span>
      <span><a href="/support/">Support</a> · <a href="mailto:support@utplgroup.com">support@utplgroup.com</a></span>
    </div>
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
    block = f'  <!-- learn:start -->\n  <url><loc>{SITE}/learn/</loc><lastmod>{S["updated"]}</lastmod></url>\n  <!-- learn:end -->\n'
    sm.write_text(text.replace('</urlset>', block + '</urlset>'), encoding='utf-8')

if __name__ == '__main__':
    for it in CFG['products'] + CFG['bundles']:
        for k in ('link', 'cover'):
            assert not re.search(r'\.(pdf|xlsx?|csv)(\?|$)', it.get(k) or '', re.I), f'{it["en"]}: {k} must not point to a book or spreadsheet file'
    build()
    sitemap()
    print(f'Built learn/index.html: {len(CFG["products"])} products, {len(CFG["bundles"])} bundles.')
