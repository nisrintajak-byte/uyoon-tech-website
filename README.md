# tech.utplgroup.com

Website of **Uyoon Tech Solutions** (a UTPL Group unit). Plain static HTML, no build step.

- Deployed by the Vercel project `mess-manager-tech` from the repository root.
- Pages: home, `/support`, `/kuwait` (EN) and `/kuwait/ar` (AR), `/mess-manager` with its
  `privacy`, `terms` and `delete-account` pages (linked from the Play Store listing; keep these URLs),
  `/little-learners` with `privacy` (EN), `privacy/ar` (AR) and `terms` (the privacy URL is given to Google Play; keep it).
- The Kuwait pages are generated: edit `scripts/build-kuwait-pages.py`, run
  `python3 scripts/build-kuwait-pages.py`, and commit the output. CI fails if they drift.
- **Learn wid Uyoon** (`/learn/`) is one page generated from `learn/products.json` (titles, prices, covers,
  Gumroad links, Gumroad store link). Edit it, run `python3 scripts/build-learn-pages.py`, commit the output.
  Resize a cover with `scripts/prepare-learn-images.py <name> <image>`. Set `staging_notice` to `false` before
  go-live. Only cover images live here; Gumroad takes payment and delivers the files. CI fails on any PDF or
  Excel file or link.
- History before this repo lived in `nisrintajak-byte/mess-manager` under `website/tech`
  and was carried over with `git subtree split`.
