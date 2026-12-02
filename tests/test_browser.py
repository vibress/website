"""Browser QA against the staged, dependency-free site at / and /website/."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import tempfile
import threading
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright
from stage_site import PUBLIC_FILES, stage_site


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def wait_for_render(page):
    page.wait_for_load_state("load")
    check(page.evaluate("""() => [...document.styleSheets].some(s => s.href && s.href.endsWith('/assets/site.css'))"""),
          "Site stylesheet not loaded")
    page.evaluate("""async () => {
        await document.fonts.ready;
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    }""")


def check_layout(page, width):
    metrics = page.evaluate("""() => ({
        viewport: document.documentElement.clientWidth,
        scroll: document.documentElement.scrollWidth,
        outside: [...document.querySelectorAll('h1,h2,h3,a:not(.skip),.project,.hero-mark,.resource-label,.resource-links a > [aria-hidden="true"]')]
          .filter(e => [...e.getClientRects()].some(r => r.width && (r.left < -1 || r.right > document.documentElement.clientWidth+1)))
          .map(e => ({text: e.textContent.trim().slice(0,80), rect: e.getBoundingClientRect().toJSON(),
                     display: getComputedStyle(e).display})),
        resourceSection: document.querySelector('.resources').getBoundingClientRect().toJSON(),
        resourceList: document.querySelector('.resource-links').getBoundingClientRect().toJSON(),
        resourceDisplay: getComputedStyle(document.querySelector('.resources')).display,
        rootFont: getComputedStyle(document.documentElement).fontSize
    })""")
    check(metrics["scroll"] <= metrics["viewport"] + 1 and not metrics["outside"],
          f"Horizontal overflow at {width}: {metrics}")


def contrast_checks(page):
    failures = page.evaluate("""() => {
        const rgb = s => (s.match(/[\\d.]+/g)||[]).map(Number);
        const luminance = values => values.slice(0,3).map(v => {
          const x=v/255; return x<=.04045 ? x/12.92 : ((x+.055)/1.055)**2.4;
        }).reduce((sum,v,i)=>sum+v*[.2126,.7152,.0722][i],0);
        const background = el => {
          for(let e=el;e;e=e.parentElement) {
            const c=rgb(getComputedStyle(e).backgroundColor);
            if(c.length===3 || c[3]===1) return c;
          }
          throw Error('Missing opaque background');
        };
        return [...document.querySelectorAll('h1,h2,h3,p,a,strong,.eyebrow,.number,.type')]
          .filter(e=>e.getClientRects().length && !e.classList.contains('skip'))
          .flatMap(e=>{
            const c=getComputedStyle(e);
            const a=luminance(rgb(c.color)), b=luminance(background(e));
            const ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
            const size=parseFloat(c.fontSize), weight=parseInt(c.fontWeight,10);
            const minimum=size>=24 || (size>=18.66 && weight>=700) ? 3 : 4.5;
            return ratio+1e-6<minimum ? [{text:e.textContent.slice(0,60),ratio,minimum}] : [];
          });
    }""")
    check(not failures, f"Text contrast failures: {failures}")


def verify_page(page, origin, prefix, lang, scheme, width, output, capture):
    suffix = "ar/" if lang == "ar" else ""
    url = origin + prefix + suffix
    response = page.goto(url, wait_until="load")
    check(response and response.status == 200, f"Page load failed: {url}")
    wait_for_render(page)
    check(page.locator("html").get_attribute("lang") == lang, "Wrong language")
    direction = "rtl" if lang == "ar" else "ltr"
    check(page.locator("html").get_attribute("dir") == direction, "Wrong direction")
    check(page.locator("main").count() == 1 and page.locator("h1").count() == 1, "Landmark missing")
    check(page.locator(".project").count() == 3, "Project card missing")
    check(page.evaluate("getComputedStyle(document.querySelector('.hero')).direction") == direction, "Computed direction mismatch")
    check(page.evaluate("""() => [...document.images].every(i=>i.complete && i.naturalWidth>0)"""), "Broken image")
    selected = "open-press-duotone-inverse.svg" if scheme == "dark" else "open-press-duotone.svg"
    check(page.evaluate("() => [...document.images].every(i => i.currentSrc.endsWith(" + repr(selected) + "))"), "Wrong theme asset")
    check_layout(page, width)
    contrast_checks(page)
    page.keyboard.press("Tab")
    check(page.evaluate("document.activeElement.classList.contains('skip')"), "Skip link not first focus")
    check(page.locator(".skip").bounding_box()["y"] >= 0, "Focused skip link not visible")
    page.keyboard.press("Enter")
    check(page.evaluate("document.activeElement.id") == "main", "Skip link did not focus main")
    page.goto(url, wait_until="load")
    page.locator(".language").click()
    wait_for_render(page)
    other = "en" if lang == "ar" else "ar"
    check(page.locator("html").get_attribute("lang") == other, "Language navigation failed")
    check(urlsplit(page.url).path == prefix + ("ar/" if other == "ar" else ""), "Language switch left site prefix")
    page.locator(".language").click()
    wait_for_render(page)
    check(urlsplit(page.url).path == prefix + suffix, "Language return failed")
    check(page.locator("html").get_attribute("lang") == lang, "Return language mismatch")
    check_layout(page, width)
    if capture:
        page.screenshot(path=str(output / f"{lang}-{scheme}-{width}.png"), full_page=True, animations="disabled")
    if width in (320, 1440):
        # Enlarged root text approximates a text-size stress test, not browser zoom.
        initial_font = page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)")
        page.add_style_tag(content="html {font-size: 200% !important}")
        wait_for_render(page)
        check(page.evaluate("parseFloat(getComputedStyle(document.documentElement).fontSize)") >= initial_font * 1.99,
              "Text enlargement did not take effect")
        check_layout(page, width)
        # Regression: the resource links must remain inside their own grid
        # at enlarged text sizes in both directions; text and arrow must fit.
        resource_overflow = page.evaluate("""() => {
            const container = document.querySelector('.resource-links').getBoundingClientRect();
            return [...document.querySelectorAll('.resource-links a')].flatMap(link => {
                const bounds = link.getBoundingClientRect();
                const label = link.querySelector('.resource-label');
                const arrow = link.querySelector('[aria-hidden="true"]');
                if (!label || !arrow) return [link.textContent];
                const inside = (rect, outer) => rect.left >= outer.left - 1 &&
                    rect.right <= outer.right + 1 && rect.top >= outer.top - 1 && rect.bottom <= outer.bottom + 1;
                // Inline text may wrap into multiple line boxes. Check the actual
                // fragments, not a union rectangle that also covers blank space.
                const text = [...label.getClientRects()].filter(r=>r.width>0 && r.height>0);
                const icon = [...arrow.getClientRects()].filter(r=>r.width>0 && r.height>0);
                const overlaps = (x,y) => Math.min(x.right,y.right)-Math.max(x.left,y.left)>1 &&
                    Math.min(x.bottom,y.bottom)-Math.max(x.top,y.top)>1;
                return inside(bounds, container) && text.length>0 && icon.length>0 &&
                    [...text,...icon].every(r=>inside(r,bounds)) &&
                    !text.some(x=>icon.some(y=>overlaps(x,y))) &&
                    link.scrollWidth <= link.clientWidth + 1
                    ? [] : [{label: link.textContent, bounds: bounds.toJSON(),
                        container: container.toJSON(), text: text.map(r=>r.toJSON()),
                        icon: icon.map(r=>r.toJSON()), linkDisplay: getComputedStyle(link).display}];
            });
        }""")
        check(not resource_overflow, f"Resource link overflow at {lang} {scheme} {width}: {resource_overflow}")
    print(f"PASS {prefix} {lang} {scheme} {width}px")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path, required=True)
    parser.add_argument("--engine", choices=("chromium", "firefox", "webkit"), default="chromium")
    parser.add_argument("--chrome-path", help="Optional local Chromium executable")
    args = parser.parse_args()
    if args.chrome_path and args.engine != "chromium":
        parser.error("--chrome-path is only valid for chromium")
    output = args.screenshots.resolve()
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "site"
        stage_site(root)
        check({p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
              == set(PUBLIC_FILES) | {".nojekyll"}, "Unexpected staged file")
        # Duplicate the staged site at a project-site prefix, not the source tree.
        shutil.copytree(root, Path(temp) / "project")
        shutil.move(Path(temp) / "project", root / "website")
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=root))
        origin = f"http://127.0.0.1:{server.server_port}"
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            with sync_playwright() as playwright:
                options = {}
                if args.engine == "chromium":
                    options = {"executable_path": args.chrome_path} if args.chrome_path else {"channel": "chrome"}
                browser = getattr(playwright, args.engine).launch(**options, headless=True)
                try:
                    print("Browser:", args.engine, browser.version)
                    for prefix in ("/", "/website/"):
                        for lang in ("en", "ar"):
                            for scheme in ("light", "dark"):
                                for width in (320, 390, 768, 1440):
                                    context = browser.new_context(viewport={"width": width, "height": 900}, color_scheme=scheme)
                                    errors = []
                                    def route_request(route):
                                        if route.request.url.startswith(origin + "/"):
                                            route.continue_()
                                        else:
                                            errors.append("Unexpected external request: " + route.request.url)
                                            route.abort()
                                    context.route("**/*", route_request)
                                    try:
                                        page = context.new_page()
                                        page.on("pageerror", lambda error: errors.append(str(error)))
                                        page.on("response", lambda response: errors.append(f"HTTP {response.status}: {response.url}") if response.status >= 400 else None)
                                        verify_page(page, origin, prefix, lang, scheme, width, output,
                                                    prefix == "/" and width in (390, 1440))
                                        check(not errors, str(errors))
                                    finally:
                                        context.close()
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            worker.join(timeout=5)


if __name__ == "__main__":
    main()
