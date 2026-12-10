"""Tests for scripts/build.py. Run: python3 -m unittest discover -s scripts -v"""
import json
import re
import tempfile
import unittest
from pathlib import Path

import build

GOOD = {
    "name": "demo",
    "desc": "a demo project",
    "chips": ["ruby", "git"],
    "code": "https://github.com/x/demo",
    "live": None,
    "media": None,
}


def project(**over):
    p = dict(GOOD)
    p.update(over)
    return p


class ValidateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "img").mkdir()
        (self.root / "img/a.png").write_bytes(b"x")
        (self.root / "img/empty.png").write_bytes(b"")
        (self.root / "img/v.mp4").write_bytes(b"x")

    def tearDown(self):
        self.tmp.cleanup()

    def check(self, projects):
        build.validate(projects, root=self.root)

    def test_accepts_valid_data(self):
        self.check([project()])
        self.check([project(media={"kind": "image", "src": "img/a.png"})])
        self.check([project(media={"kind": "video", "shape": "portrait", "src": "img/v.mp4", "poster": "img/a.png"})])

    def test_rejects_empty_list(self):
        with self.assertRaises(build.BuildError):
            self.check([])

    def test_rejects_missing_fields(self):
        for bad in (project(name=""), project(desc=""), project(chips=[]), project(chips=["ok", ""])):
            with self.subTest(bad=bad), self.assertRaises(build.BuildError):
                self.check([bad])

    def test_rejects_duplicate_names(self):
        with self.assertRaises(build.BuildError):
            self.check([project(), project()])

    def test_rejects_non_https_links(self):
        for key in ("code", "live"):
            with self.subTest(key=key), self.assertRaises(build.BuildError):
                self.check([project(**{key: "http://insecure.example"})])

    def test_rejects_missing_or_empty_media(self):
        for src in ("img/nope.png", "img/empty.png"):
            with self.subTest(src=src), self.assertRaises(build.BuildError):
                self.check([project(media={"kind": "image", "src": src})])

    def test_video_needs_poster_and_shape(self):
        with self.assertRaises(build.BuildError):
            self.check([project(media={"kind": "video", "shape": "portrait", "src": "img/v.mp4"})])
        with self.assertRaises(build.BuildError):
            self.check([project(media={"kind": "video", "src": "img/v.mp4", "poster": "img/a.png"})])

    def test_only_one_wide_project(self):
        with self.assertRaises(build.BuildError):
            self.check([project(wide=True), project(name="other", wide=True)])


class RenderTests(unittest.TestCase):
    def test_tile_links_title_and_buttons(self):
        out = build.render_tile(project(live="https://example.com/live"))
        self.assertIn('<h3><a target="_blank" rel="noopener" href="https://github.com/x/demo">demo</a></h3>', out)
        self.assertIn("view live", out)
        self.assertIn("view code", out)

    def test_private_project_has_no_links(self):
        out = build.render_tile(project(code=None))
        self.assertIn("<h3>demo</h3>", out)
        self.assertNotIn("view code", out)
        self.assertNotIn("tile-links", out)
        self.assertNotIn("<a ", out)  # the placeholder must not link anywhere either

    def test_text_is_escaped(self):
        out = build.render_tile(project(desc="<script>alert(1)</script> & it's", name="a<b"))
        self.assertNotIn("<script>", out)
        self.assertIn("&lt;script&gt;", out)
        self.assertIn("it's", out)  # apostrophes stay readable in element text

    def test_attribute_values_are_escaped(self):
        out = build.render_tile(project(code='https://x.test/?a="b"'))
        self.assertIn("&quot;", out)

    def test_wide_class_and_video_shapes(self):
        self.assertIn('class="tile wide"', build.render_tile(project(wide=True)))
        portrait = project(media={"kind": "video", "shape": "portrait", "src": "a.mp4", "poster": "a.png"})
        landscape = project(media={"kind": "video", "shape": "landscape", "src": "a.mp4", "poster": "a.png"})
        self.assertIn("tile-img phone", build.render_tile(portrait))
        self.assertIn("tile-img vid", build.render_tile(landscape))

    def test_placeholder_when_no_media(self):
        self.assertIn('class="ph"', build.render_tile(project()))

    def test_media_links_to_code_before_live(self):
        img = {"kind": "image", "src": "img/a.png"}
        out = build.render_media(project(live="https://example.com/live", media=img))
        self.assertIn('href="https://github.com/x/demo"', out)
        out = build.render_media(project(code=None, live="https://example.com/live", media=img))
        self.assertIn('href="https://example.com/live"', out)

    def test_video_is_linked_and_unlinked_when_no_target(self):
        vid = {"kind": "video", "shape": "portrait", "src": "a.mp4", "poster": "a.png"}
        linked = build.render_media(project(media=vid))
        self.assertTrue(linked.startswith('<a class="tile-img phone"'))
        self.assertIn('href="https://github.com/x/demo"', linked)
        bare = build.render_media(project(code=None, media=vid))
        self.assertTrue(bare.startswith('<div class="tile-img phone"'))
        self.assertNotIn("href=", bare)


class PageTests(unittest.TestCase):
    def test_missing_markers_fail_loudly(self):
        with self.assertRaises(build.BuildError):
            build.replace_between_markers("<html></html>", "x")

    def test_replaces_only_between_markers(self):
        page = f"before\n{build.START}\nold\n{build.END}\nafter"
        out = build.replace_between_markers(page, "NEW")
        self.assertEqual(out, "before\nNEW\nafter")

    def test_repo_data_is_valid_and_page_is_up_to_date(self):
        projects = json.loads(build.DATA.read_text())["projects"]
        build.validate(projects)
        self.assertEqual(build.build(check=True), 0, "run: python3 scripts/build.py")


class SitePageTests(unittest.TestCase):
    """Checks on the real index.html: nav, resume link and local references."""

    @classmethod
    def setUpClass(cls):
        cls.page = (build.ROOT / "index.html").read_text()
        nav = re.search(r'<nav.*?</nav>', cls.page, re.S)
        cls.nav = nav.group(0) if nav else ""

    def test_nav_has_no_resume_tab(self):
        self.assertTrue(self.nav, "nav not found")
        self.assertNotIn("resume", self.nav.lower())

    def test_nav_anchors_point_to_existing_sections(self):
        anchors = re.findall(r'href="#([\w-]+)"', self.nav)
        self.assertTrue(anchors)
        for a in anchors:
            self.assertIn(f'id="{a}"', self.page, f"nav links to missing #{a}")

    def test_resume_pdf_exists_and_is_linked_from_assets(self):
        pdf = build.ROOT / "assets/resume-firmo-holanda.pdf"
        self.assertTrue(pdf.is_file() and pdf.stat().st_size > 0)
        self.assertIn('href="assets/resume-firmo-holanda.pdf"', self.page)
        self.assertFalse((build.ROOT / "resume-firmo-holanda.pdf").exists())

    def test_local_references_exist(self):
        for ref in re.findall(r'(?:href|src)="([^"#?:]+\.[a-z0-9]+)(?:\?[^"]*)?"', self.page):
            self.assertTrue((build.ROOT / ref).exists(), f"missing file: {ref}")


if __name__ == "__main__":
    unittest.main()
