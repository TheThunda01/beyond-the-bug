"""Regression checks for the site index and links back from the standalone books."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
try:
    from navigation import PUBLIC, masthead, pagination
    from reader import home_index
finally:
    sys.path.pop(0)


class Homepage(unittest.TestCase):
    def test_heading_attributes_in_rendered_articles(self):
        html = """
        <header class="intro" id="about"><h1>Brandon J. Huynh</h1></header>
        <article id="a-book"><h3>Contents</h3></article>
        <article class="project" id="sample" data-collection="Research">
          <h3 class="anchored" data-anchor-id="sample"><a href="https://example.org/">Weeks &amp; years</a></h3>
          <p>Compare the same weeks.</p>
        </article>
        <article id="essay" data-collection="Writing">
          <time>April 27</time><h3><a href="https://example.org/">An essay</a></h3>
        </article>
        """
        records = home_index(html)
        self.assertEqual([r[3] for r in records], [
            "index.html#about", "index.html#books", "index.html#studies", "index.html#sample", "index.html#essay"
        ])
        self.assertEqual(records[-2][1], "Weeks & years")
        self.assertEqual(records[-2][-1], "Compare the same weeks.")
        self.assertEqual(records[-1][-1], "Public Health Post · April 27")

    def test_missing_heading_names_its_source(self):
        html = ('<header class="intro"></header>'
                '<article id="example" data-collection="Research"><p>No heading</p></article>')
        with self.assertRaisesRegex(ValueError, "example"):
            home_index(html)

    def test_destinations_in_desktop_and_mobile_navigation(self):
        for home, section, prefix in [("", "", ""), ("../", "ape", "../index.html"),
                                      ("../", "chapters", "../index.html"), (PUBLIC, "ile", PUBLIC + "index.html")]:
            html = masthead(home, section)
            if section:
                active = "studies" if section == "chapters" else "books"
                self.assertEqual(html.count(f'href="{prefix}#{active}" aria-current="location"'), 2)
            for anchor in ("books", "studies", "research", "writing"):
                self.assertEqual(html.count(f'href="{prefix}#{anchor}"'), 2)

    def test_return_links_respect_the_collection(self):
        entries = {"first": {"title": "One"}, "last": {"title": "Two"}}
        for section, target in (("ape", "books"), ("ile", "books"), ("chapters", "studies")):
            for key, rel in (("first", "prev"), ("last", "next")):
                html = pagination(entries, key, "../", section)
                self.assertIn(f'href="../index.html#{target}" rel="{rel}"', html)
