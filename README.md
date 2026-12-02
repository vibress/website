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

## Browser QA and hosting candidate

CI runs Chromium, Firefox and WebKit browser checks against the explicit public-file
bundle at root and /website/ paths: Arabic/English, light/dark, 320/390/768/
1440px, keyboard skip/navigation, local image loading, text contrast and
horizontal overflow, plus a 200% root text-size stress test at two widths.
It retains eight screenshots per engine and a static review bundle if the checks pass.
The Playwright package is pinned for QA only; its transitive dependencies
and the runner-provided Chrome version are not production runtime inputs.

Run locally with a disposable environment and installed Chrome (other engines
use --engine firefox or --engine webkit after Playwright browser installation):

```sh
python3 -m venv /tmp/vibress-site-qa
/tmp/vibress-site-qa/bin/python -m pip install --only-binary=:all: playwright==1.65.2
/tmp/vibress-site-qa/bin/python -B tests/test_browser.py --screenshots /tmp/vibress-site-screenshots
python3 -B tests/stage_site.py /tmp/vibress-site-public
```

Use fresh output paths. An explicit local Chromium executable can be passed
with --chrome-path. The static bundle includes only seven allowlisted
public files and .nojekyll. It excludes repository metadata, tests and CI.
Review the rendered screenshots, actual browser zoom, real device/Safari and
screen reader behavior, and final hosting before launch. These automated
checks are not full WCAG certification.

For deployment, a static host may serve the staged directory. GitHub Pages
is a proposed option; prefer a reviewed workflow deploying only the staged
artifact from the protected accepted source, not the full repository root.
See [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).
A manual Pages workflow is prepared but disabled until the owner configures
and verifies the protection settings, approves the exact source SHA, and
configures both independent revision pins and the activation variable.
See [website launch runbook](docs/LAUNCH.md). No Pages settings, domain or
publication have been activated, and no automatic publishing is configured. Product readiness and release claims
must follow the source repositories; do not add unverified installer commands.

## Brand assets

The three SVG files are unchanged copies from Core commit
`f158735b055d0957833b324f79ed0ccf630dee71`, under assets/brand.
See [brand guidelines](https://github.com/vibress/vibress/blob/f158735b055d0957833b324f79ed0ccf630dee71/docs/design/VIBRESS_BRAND_GUIDELINES.md)
and the upstream notice in assets/LICENSE. The owner must confirm the
website repository's own licensing and deployment policy before public launch.
