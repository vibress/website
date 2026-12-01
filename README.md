# Vibress website

A dependency-free, static English/Arabic website for the Vibress ecosystem.
No build step, scripts, analytics, remote fonts, backend or deployment secrets.

## Preview and verification

From the repository root:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/ or /ar/. The static site uses relative paths
for root or subpath hosting. Run `python3 -B tests/test_site.py`.

Browser visual, responsive, keyboard, assistive-technology and actual hosting
checks remain required before publishing. No Pages deployment, custom domain
or automatic publishing is configured. Product readiness and release claims
must follow the source repositories; do not add unverified installer commands.

## Brand assets

The three SVG files are unchanged copies from Core commit
`f158735b055d0957833b324f79ed0ccf630dee71`, under assets/brand.
See [brand guidelines](https://github.com/vibress/vibress/blob/f158735b055d0957833b324f79ed0ccf630dee71/docs/design/VIBRESS_BRAND_GUIDELINES.md)
and the upstream notice in assets/LICENSE. The owner must confirm the
website repository's own licensing and deployment policy before public launch.
