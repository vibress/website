import html.parser
import pathlib
import re
import unittest
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]

class Page(html.parser.HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class SiteTests(unittest.TestCase):
    def pages(self):
        return [(ROOT / "index.html", "en", "ltr"), (ROOT / "ar/index.html", "ar", "rtl")]
    def test_languages_and_landmarks(self):
        for file, lang, direction in self.pages():
            tags = Page(file).tags
            self.assertIn(("html", {"lang": lang, "dir": direction}), tags)
            for tag in ["main", "h1", "header", "footer", "nav", "title"]:
                self.assertEqual(sum(t == tag for t, _ in tags), 1)
            ids = [a["id"] for _, a in tags if "id" in a]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertIn("main", ids)
            self.assertTrue(any(a.get("href") == "#main" for t, a in tags if t == "a"))
    def test_local_references_and_fragments(self):
        for file, _, _ in self.pages():
            tags = Page(file).tags
            ids = {a["id"] for _, a in tags if "id" in a}
            for _, attrs in tags:
                for key in ["href", "src", "srcset"]:
                    if key not in attrs:
                        continue
                    url = urlsplit(attrs[key])
                    if url.scheme:
                        self.assertEqual(url.scheme, "https")
                        self.assertIn(url.hostname, ("github.com", "vibress.github.io"))
                        if url.hostname == "vibress.github.io":
                            self.assertTrue(url.path.startswith("/website/"))
                    elif url.fragment and not url.path:
                        self.assertIn(url.fragment, ids)
                    else:
                        target = (file.parent / url.path).resolve()
                        self.assertTrue(target.is_relative_to(ROOT))
                        if target.is_dir():
                            target = target / "index.html"
                        self.assertTrue(target.is_file(), str(target))
    def test_no_script_or_data_collection(self):
        for file, _, _ in self.pages():
            for tag, attrs in Page(file).tags:
                self.assertNotIn(tag, ["script", "form", "iframe", "object", "embed"])
                self.assertFalse(any(k.startswith("on") for k in attrs))
                if tag == "img":
                    self.assertIn("alt", attrs)
    def test_language_switch(self):
        for file, lang, _ in self.pages():
            other = "ar" if lang == "en" else "en"
            self.assertTrue(any(t == "a" and a.get("lang") == other and a.get("hreflang") == other for t, a in Page(file).tags))

if __name__ == "__main__":
    unittest.main()
