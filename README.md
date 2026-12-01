# nomadicriz.com

One-page static landing site. No framework, no build step.

- `index.html`, `assets/css/site.css`, `assets/fonts/` (self-hosted woff2, OFL), `assets/img/`, `favicon.svg`
- Run locally: `python3 -m http.server 8000` then open http://localhost:8000
- `source/` holds the original photo (git-ignored, never deployed). `tools/build-images.py` regenerates `assets/img/` from it (needs Pillow; fontTools + brotli for the social image text).
- `screenshots/`, `tools/`, `source/` and this README are excluded from Vercel via `.vercelignore`.
