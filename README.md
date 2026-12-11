# tech.utplgroup.com

Website of **Uyoon Tech Solutions** (a UTPL Group unit). Plain static HTML, no build step.

- Deployed by the Vercel project `mess-manager-tech` from the repository root.
- Pages: home, `/support`, `/kuwait` (EN) and `/kuwait/ar` (AR), `/mess-manager` with its
  `privacy`, `terms` and `delete-account` pages (linked from the Play Store listing; keep these URLs),
  `/little-learners` with `privacy` (EN), `privacy/ar` (AR) and `terms` (the privacy URL is given to Google Play; keep it).
- The Kuwait pages are generated: edit `scripts/build-kuwait-pages.py`, run
  `python3 scripts/build-kuwait-pages.py`, and commit the output. CI fails if they drift.
- **Learn wid Uyoon store** (`/learn/`, product pages, `/learn/bundles/`, `/learn/free/`, and the store's
  `/refund-policy/`, `/terms/`, `/privacy/`) is generated from ONE file: `learn/products.json` (prices, text,
  buy links, GA4 / Pixel IDs, WhatsApp, free-sample endpoint). Edit it, run `python3 scripts/build-learn-pages.py`,
  commit the output. Prepare covers and watermarked previews with `scripts/prepare-learn-images.py <slug> <folder>`.
  Set `staging_notice` to `false` before go-live. Paid PDFs are never stored here: buy buttons go to Gumroad
  (international) and the India checkout, which deliver the file. CI fails on any PDF file or PDF link.
- History before this repo lived in `nisrintajak-byte/mess-manager` under `website/tech`
  and was carried over with `git subtree split`.
