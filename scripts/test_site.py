"""Whole-project checks: page structure, metadata, assets, css/js sanity, readme and build helpers.
Run: python3 -m unittest discover -s scripts -v"""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

import build

ROOT = build.ROOT
PAGE = (ROOT / "index.html").read_text()


class Collector(HTMLParser):
    """Collects every start tag as (tag, attrs dict) plus the text of <title>."""

    def __init__(self):
        super().__init__()
        self.tags, self.title, self._in_title = [], "", False

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._in_title = tag == "title"

    def handle_endtag(self, tag):
        self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


DOC = Collector()
DOC.feed(PAGE)


def tags(name):
    return [a for t, a in DOC.tags if t == name]


class HeadTests(unittest.TestCase):
    def test_doctype_lang_and_charset(self):
        self.assertTrue(PAGE.lstrip().lower().startswith("<!doctype html>"))
        self.assertTrue(tags("html")[0].get("lang"))
        self.assertTrue(any(m.get("charset") for m in tags("meta")))

    def test_title_and_description(self):
        self.assertTrue(DOC.title.strip())
        meta = {m.get("name"): m.get("content") for m in tags("meta") if m.get("name")}
        self.assertTrue(meta.get("viewport"))
        self.assertGreater(len(meta.get("description", "")), 50)

    def test_open_graph_complete_and_image_exists(self):
        og = {m["property"]: m["content"] for m in tags("meta") if m.get("property", "").startswith("og:")}
        for key in ("og:type", "og:title", "og:description", "og:url", "og:image"):
            self.assertTrue(og.get(key), f"missing {key}")
        self.assertTrue(og["og:image"].startswith("https://"))
        local = og["og:image"].split("firmoholanda.github.io/", 1)[1]
        self.assertTrue((ROOT / local).is_file(), f"og image missing: {local}")

    def test_json_ld_is_valid_person(self):
        raw = re.search(r'<script type="application/ld\+json">(.*?)</script>', PAGE, re.S).group(1)
        data = json.loads(raw)
        self.assertEqual(data["@type"], "Person")
        self.assertEqual(data["name"], "firmo holanda")
        for url in data["sameAs"] + [data["url"], data["image"]]:
            self.assertTrue(url.startswith("https://"), url)

    def test_canonical_and_favicon(self):
        canon = [l for l in tags("link") if l.get("rel") == "canonical"]
        self.assertEqual(len(canon), 1)
        icons = [l for l in tags("link") if l.get("rel") == "icon"]
        self.assertTrue(icons and (ROOT / icons[0]["href"]).is_file())

    def test_external_stylesheet_has_integrity(self):
        for l in tags("link"):
            if l.get("rel") == "stylesheet" and l["href"].startswith("http"):
                self.assertTrue(l.get("integrity"), l["href"])
                self.assertEqual(l.get("crossorigin"), "anonymous")


class BodyTests(unittest.TestCase):
    def test_ids_are_unique(self):
        ids = Counter(a["id"] for _, a in DOC.tags if "id" in a)
        self.assertEqual([i for i, n in ids.items() if n > 1], [])

    def test_single_h1(self):
        self.assertEqual(len(tags("h1")), 1)

    def test_images_have_alt_and_size(self):
        for img in tags("img"):
            self.assertIn("alt", img, img.get("src"))
            if "avatar" in img.get("class", ""):
                self.assertTrue(img.get("width") and img.get("height"), "avatar needs width/height (layout shift)")

    def test_new_tab_links_use_noopener(self):
        for a in tags("a"):
            if a.get("target") == "_blank":
                self.assertIn("noopener", a.get("rel", ""), a.get("href"))

    def test_external_links_are_https(self):
        for a in tags("a"):
            href = a.get("href", "")
            if re.match(r"[a-z]+:", href) and not href.startswith(("mailto:", "tel:")):
                self.assertTrue(href.startswith("https://"), href)

    def test_every_section_has_a_nav_link_or_is_hero(self):
        nav = set(re.findall(r'href="#([\w-]+)"', re.search(r"<nav.*?</nav>", PAGE, re.S).group(0)))
        for s in tags("section"):
            if s.get("id"):
                self.assertIn(s["id"], nav, f"section #{s['id']} not reachable from nav")

    def test_contact_email_present(self):
        self.assertTrue(any(a.get("href", "").startswith("mailto:") for a in tags("a")))


class AssetTests(unittest.TestCase):
    def test_no_unreferenced_assets(self):
        projects = json.loads(build.DATA.read_text())["projects"]
        self.assertEqual(build.unreferenced_assets(PAGE, projects), [])

    def test_no_empty_files_in_img(self):
        empty = [str(p) for p in (ROOT / "img").rglob("*") if p.is_file() and p.stat().st_size == 0]
        self.assertEqual(empty, [])

    def test_resume_is_a_pdf(self):
        head = (ROOT / "assets/resume-firmo-holanda.pdf").read_bytes()[:5]
        self.assertEqual(head, b"%PDF-")

    def test_versioned_urls_match_file_hashes(self):
        for url, path in build.VERSIONED.items():
            self.assertIn(f"{url}?v={build.file_hash(path)}", PAGE, f"{url} hash is stale, run the build")


class CssJsTests(unittest.TestCase):
    def test_css_braces_balanced(self):
        css = re.sub(r"/\*.*?\*/", "", (ROOT / "css/style.css").read_text(), flags=re.S)
        self.assertEqual(css.count("{"), css.count("}"))

    def test_css_custom_properties_are_defined(self):
        css = (ROOT / "css/style.css").read_text()
        defined = set(re.findall(r"(--[\w-]+)\s*:", css))
        used = set(re.findall(r"var\((--[\w-]+)\s*\)", css))  # var(--x, fallback) may be set from js
        self.assertEqual(sorted(used - defined), [])

    def test_css_has_reduced_motion_and_mobile_rules(self):
        css = (ROOT / "css/style.css").read_text()
        self.assertIn("prefers-reduced-motion", css)
        self.assertIn("@media", css)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_js_syntax(self):
        r = subprocess.run(["node", "--check", str(ROOT / "js/site.js")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_js_selectors_exist_in_page(self):
        js = (ROOT / "js/site.js").read_text()
        self.assertIn(".navbar", js)
        self.assertTrue(any("navbar" in a.get("class", "") for t, a in DOC.tags if t == "div") or "navbar" in PAGE)

    def test_bulb_easter_egg_is_wired_to_the_hero_i(self):
        js = (ROOT / "js/site.js").read_text()
        css = (ROOT / "css/style.css").read_text()
        self.assertIn("'.hero .y'", js)
        for cls in ("bulb", "lit"):
            self.assertIn(f"'{cls}'", js)
        self.assertIn("html.bulb::after", css)
        self.assertIn(".y.lit", css)
        hero = re.search(r'<header id="home".*?</header>', PAGE, re.S).group(0)
        self.assertIn('<span class="y">i</span>', hero)

    def test_bulb_overlay_never_blocks_clicks(self):
        css = (ROOT / "css/style.css").read_text()
        block = re.search(r"html::after \{(.*?)\}", css, re.S).group(1)
        self.assertIn("pointer-events: none", block)


class ProjectDataTests(unittest.TestCase):
    projects = json.loads(build.DATA.read_text())["projects"]

    def test_names_are_lowercase_and_slug_like(self):
        for p in self.projects:
            self.assertRegex(p["name"], r"^[a-z0-9][a-z0-9.\-]*$")

    def test_descriptions_and_chips_are_non_empty(self):
        for p in self.projects:
            self.assertTrue(p["desc"].strip(), p["name"])
            self.assertTrue(p["chips"], p["name"])
            self.assertEqual(len(p["chips"]), len(set(p["chips"])), f"{p['name']} has duplicate chips")

    def test_every_project_has_a_tile_in_the_page(self):
        for p in self.projects:
            self.assertIn(build.esc_text(p["name"]), PAGE, p["name"])

    def test_tile_count_matches_data(self):
        self.assertEqual(PAGE.count('class="chips"'), len(self.projects))


class ReadmeTests(unittest.TestCase):
    readme = (ROOT / "readme.md").read_text()

    def test_listed_paths_exist(self):
        rows = re.findall(r"^\| [^|`]*`([^`|]+)`", self.readme, re.M)
        self.assertTrue(rows)
        for path in rows:
            self.assertTrue((ROOT / path).exists(), f"readme lists missing path: {path}")

    def test_documented_commands_exist(self):
        self.assertIn("python3 scripts/build.py", self.readme)
        self.assertIn("unittest discover -s scripts", self.readme)

    def test_every_top_level_file_is_documented_or_hidden(self):
        ignore = {"readme.md", "css", "js", "img", "data", "scripts", "assets", "echo", "index.html"}
        for p in ROOT.iterdir():
            if not p.name.startswith(".") and p.name not in ignore:
                self.fail(f"top-level {p.name} not covered by readme/tests")


class BuildHelperTests(unittest.TestCase):
    def test_esc_variants(self):
        self.assertEqual(build.esc('a"b<'), "a&quot;b&lt;")
        self.assertEqual(build.esc_text('a"b<'), 'a"b&lt;')

    def test_render_chips(self):
        self.assertEqual(build.render_chips(["a", "b&c"]), '<ul class="chips"><li>a</li><li>b&amp;c</li></ul>')

    def test_stamp_versions_updates_and_is_idempotent(self):
        stale = PAGE
        for url in build.VERSIONED:
            stale = re.sub(re.escape(url) + r"\?v=[\w-]+", f"{url}?v=old", stale)
        once = build.stamp_versions(stale)
        self.assertEqual(once, PAGE)
        self.assertEqual(build.stamp_versions(once), once)

    def test_stamp_versions_fails_when_reference_missing(self):
        with self.assertRaises(build.BuildError):
            build.stamp_versions("<html></html>")

    def test_file_hash_is_stable_8_hex(self):
        h = build.file_hash("css/style.css")
        self.assertRegex(h, r"^[0-9a-f]{8}$")
        self.assertEqual(h, build.file_hash("css/style.css"))

    def test_unreferenced_assets_reports_orphans(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "img/source").mkdir(parents=True)
            (root / "css").mkdir()
            (root / "css/style.css").write_text("")
            for f in ("img/used.png", "img/orphan.png", "img/source/master.png"):
                (root / f).write_bytes(b"x")
            old = build.ROOT
            build.ROOT = root
            try:
                out = build.unreferenced_assets('<img src="img/used.png">', [])
            finally:
                build.ROOT = old
            self.assertEqual(out, ["img/orphan.png"])

    def test_check_mode_does_not_write(self):
        before = (ROOT / "index.html").read_text()
        build.build(check=True)
        self.assertEqual((ROOT / "index.html").read_text(), before)


if __name__ == "__main__":
    unittest.main()
