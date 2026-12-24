# Hidden for now (not deployed)

This folder is listed in `.vercelignore`, so nothing here is served on the website.
It keeps, unchanged, everything for the two products that are hidden until launch:

- `index.html`, `support/index.html`, `assets/scanner.js`, `assets/scanner.css`: the full pages as they were before hiding (Dec 2026)
- `assets/`: the two product icons

To show the products again, copy their cards back from these files, move the icons back to `/assets/`,
remove the `hidden` flags in `scripts/build-kuwait-pages.py` and rerun it.
