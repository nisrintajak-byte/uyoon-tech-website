# tech.utplgroup.com

Website of **Uyoon Tech Solutions** (a UTPL Group unit). Plain static HTML, no build step.

- Deployed by the Vercel project `mess-manager-tech` from the repository root.
- Pages: home, `/support`, `/kuwait` (EN) and `/kuwait/ar` (AR), `/mess-manager` with its
  `privacy`, `terms` and `delete-account` pages (linked from the Play Store listing; keep these URLs),
  `/little-learners` with `privacy` (EN), `privacy/ar` (AR) and `terms` (the privacy URL is given to Google Play; keep it).
- The Kuwait pages are generated: edit `scripts/build-kuwait-pages.py`, run
  `python3 scripts/build-kuwait-pages.py`, and commit the output. CI fails if they drift.
- **Learn Wid Uyoon** (`/learn/`) is one landing page generated from `learn/products.json`: `store_url` (the Gumroad
  store, set once), titles, what/who lines, prices, category, badge, cover and `live` (false = hidden). Every Buy link
  is `store_url/l/<slug>` plus UTM; a visitor's `?ref=CODE` is kept 30 days and added to the links. Edit the JSON, run
  `python3 scripts/build-learn-pages.py`, commit. Add a cover with `scripts/prepare-learn-images.py <slug> <png>`.
  Set `staging_notice` to `false` before go-live. Only cover images live here; Gumroad delivers the files.
  CI fails on any PDF, Excel or ZIP file or link.
- `/mess-manager/app/` is the Mess Manager web app (PWA), a built Expo web export copied from
  `nisrintajak-byte/mess-manager` (`website/tech/mess-manager/app/`). Do not edit it by hand; copy a new export over it.
  `vercel.json` sends every path under `/mess-manager/app/` to its `index.html` so a refresh on a deep link works,
  and keeps `sw.js` and `index.html` uncached so updates reach users.
- **Pocket University** (`/pocket-university/`, `privacy.html`) is built but UNLISTED while the app is under construction:
  `noindex` meta + `X-Robots-Tag` in `vercel.json`, not in `sitemap.xml`, not linked from any page. Its home-page card waits in
  `_hidden/pocket-university-card.html` (`_hidden/` is in `.vercelignore`, so it is never deployed) with the launch steps.
  Screenshots in `assets/pocket-university/` come from the app's web test build (`nisrintajak-byte/pocket-university`).
- History before this repo lived in `nisrintajak-byte/mess-manager` under `website/tech`
  and was carried over with `git subtree split`.
