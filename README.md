# tech.utplgroup.com

Website of **Uyoon Tech Solutions** (a UTPL Group unit). Plain static HTML, no build step.

- Deployed by the Vercel project `mess-manager-tech` from the repository root.
- Pages: home, `/support`, `/kuwait` (EN) and `/kuwait/ar` (AR), `/mess-manager` with its
  `privacy`, `terms` and `delete-account` pages (linked from the Play Store listing; keep these URLs),
  `/little-learners` with `privacy` (EN), `privacy/ar` (AR) and `terms` (the privacy URL is given to Google Play; keep it).
- The Kuwait pages are generated: edit `scripts/build-kuwait-pages.py`, run
  `python3 scripts/build-kuwait-pages.py`, and commit the output. CI fails if they drift.
- **Learn Wid Uyoon e-books** are no longer sold on this site; they moved to the Unifair e-commerce site. `/learn/`
  redirects to the home page (`vercel.json`). The product list `learn/products.json` and covers in `assets/learn/` are
  kept in the repo for reference but are not deployed (`.vercelignore`). CI still fails on any PDF, Excel or ZIP file or link.
- `/mess-manager/app/` is the Mess Manager web app (PWA), a built Expo web export copied from
  `nisrintajak-byte/mess-manager` (`website/tech/mess-manager/app/`). Do not edit it by hand; copy a new export over it.
  `vercel.json` sends every path under `/mess-manager/app/` to its `index.html` so a refresh on a deep link works,
  and keeps `sw.js` and `index.html` uncached so updates reach users.
- History before this repo lived in `nisrintajak-byte/mess-manager` under `website/tech`
  and was carried over with `git subtree split`.
