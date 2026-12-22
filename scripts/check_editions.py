"""Check the assembled site and compare chapters, references and graphics across formats."""
from __future__ import annotations

from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import posixpath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as XML
from zipfile import ZipFile

SITE = Path(__file__).resolve().parents[1] / "_book"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


class Page(HTMLParser):
    def __init__(self, epub=False):
        super().__init__()
        self.ids = set()
        self.links = []
        self.article_links = []
        self.collections = {}
        self.in_article = epub
        self.images = []
        self.current = []
        self.citation_targets = set()
        self.returns = Counter()
        self.neighbors = {}
        self.alts = []
        self.tags = Counter()
        self.references = set()
        self.citations = Counter()

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "main":
            self.in_article = True
        if tag == "img":
            self.images.append(d["src"])
        if tag == "a" and d.get("aria-current") == "page":
            self.current.append(d["href"])
        if tag == "a" and d.get("rel") in ("prev", "next"):
            self.neighbors[d["rel"]] = d["href"]
        self.tags[tag] += 1
        if "id" in d:
            ident = d["id"]
            require(ident not in self.ids, "Duplicate identifier " + ident)
            self.ids.add(ident)
            if d.get("data-collection"):
                self.collections[ident] = d["data-collection"]
            if ident.startswith("cite-"):
                self.citation_targets.add(ident)
            if ident.startswith("bib-"):
                self.references.add(ident)
        for key in ("href", "src"):
            if d.get(key):
                self.links.append(d[key])
                if self.in_article:
                    self.article_links.append(d[key])
                frag = urlsplit(d[key]).fragment
                if frag.startswith("cite-"):
                    self.returns[d[key]] += 1
                if frag.startswith("bib-") and self.in_article:
                    self.citations[frag] += 1
        if tag == "img" and d["src"].endswith(".svg"):
            self.alts.append(d.get("alt", ""))

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_article = False


def check_links(pages, files):
    checked = 0
    for name, page in pages.items():
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                require(url.scheme == "https", f"Unexpected external link in {name}: {link}")
                continue
            target = unquote(url.path)
            if target.endswith("/"):
                target += "index.html"
            dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), target)) if target else name
            require(dest in files, f"Missing file linked from {name}: {link}")
            if url.fragment and dest in pages:
                require(unquote(url.fragment) in pages[dest].ids, f"Unknown target in {name}: {link}")
            checked += 1
    return checked


def check_volume(pages, count):
    entries = [ref for page in pages for ref in page.references]
    citations = sum((page.citations for page in pages), Counter())
    alts = [alt for page in pages for alt in page.alts]
    require(len(entries) == len(set(entries)) == count, "Unexpected bibliography length")
    require(set(citations) == set(entries), "Unmatched reference or citation")
    require(len(alts) == 3 and all(len(x) > 40 for x in alts), "Check the three figure descriptions")
    external = {link for page in pages for link in page.article_links if link.startswith("https://")}
    return citations, sorted(alts), external


def check_epub(volume, expected, chapters, count):
    with ZipFile(SITE / volume / f"beyond-the-bug-{volume}.epub") as archive:
        require(archive.testzip() is None, "Unreadable ebook")
        package = XML.fromstring(archive.read("EPUB/content.opf"))
        for field in ("title", "date", "creator", "language", "identifier"):
            value = package.find(".//{http://purl.org/dc/elements/1.1/}" + field)
            require(value is not None and value.text, "Missing ebook field " + field)
        covers = [item for item in package.iter() if "cover-image" in item.get("properties", "").split()]
        require(len(covers) == 1, "The EPUB must name one cover")
        web_cover = (SITE / volume / "cover.jpg").read_bytes()
        require(web_cover == archive.read("EPUB/" + covers[0].get("href")), "Covers differ in HTML and EPUB")
        require(web_cover == (SITE.parent / "books" / volume / "cover.jpg").read_bytes(), "Stale cover")
        pages = {}
        for name in archive.namelist():
            if name.endswith(".xhtml"):
                XML.fromstring(archive.read(name))
                page = Page(epub=True)
                page.feed(archive.read(name).decode("utf-8"))
                pages[name] = page
        checked = check_links(pages, set(archive.namelist()))
        body = [p for name, p in pages.items() if name.startswith("EPUB/text/ch")]
        require(len(body) == chapters, "EPUB chapter count differs from the web edition")
        actual = check_volume(body, count)
        require(expected[0] == actual[0], "EPUB citations differ from the web edition")
        require(expected[1] == actual[1], "EPUB figure descriptions differ from the web edition")
        require(expected[2] == actual[2], "External links differ: " + str(expected[2] ^ actual[2]))
        return checked


def check_reader(pages):
    """Check deep links built outside the manuscripts, including the local search index."""
    library = pages["index.html"]
    require({"about", "books", "studies", "research", "writing", "profile"} <= library.ids,
            "Missing homepage section")
    require("web/brandon-huynh.jpg" in library.images and (SITE / "web/foothills.webp").is_file(),
            "Missing portrait or landscape")
    for group in ("Research", "Writing"):
        require(group in library.collections.values(), "Missing " + group)
    for volume in ("ape", "ile"):
        opening = volume + "/index.html"
        require(volume + "/cover.jpg" in library.images, "Missing library cover " + volume)
        require(library.links.count(opening) >= 2, "Link both the cover and the read button")
        for kind in ("pdf", "epub"):
            filename = f"beyond-the-bug-{volume}.{kind}"
            require(f"{volume}/{filename}" in library.links, f"Missing library link to {filename}")
            for name, page in pages.items():
                if name.startswith(volume + "/"):
                    require(filename in page.links, f"Missing download in {name}")
        sources = Counter(f"{Path(name).name}#{target}" for name, page in pages.items()
                          if name.startswith(volume + "/") for target in page.citation_targets)
        references = pages[volume + "/references.html"]
        citations = sum(sum(p.citations.values()) for name, p in pages.items() if name.startswith(volume + "/"))
        require(sources == references.returns and sum(sources.values()) == citations,
                f"Check citation return links in {volume}")
    for name, page in pages.items():
        require("search-dialog" in page.ids, f"Missing search in {name}")
        prefix = "" if name == "index.html" else "../index.html"
        for anchor in ("books", "studies", "research", "writing"):
            require(prefix + "#" + anchor in page.links, f"Missing {anchor} link in {name}")
        if name == "index.html":
            continue
        require(set(page.current) == {Path(name).name}, f"Current chapter in {name}")
        require(set(page.neighbors) == {"prev", "next"}, f"Missing reading links in {name}")
        for direction, dest in page.neighbors.items():
            if dest.startswith("../index.html"):
                expected = "studies" if name.startswith("chapters/") else "books"
                require(dest == "../index.html#" + expected, f"Return link in {name}")
                continue
            other = "next" if direction == "prev" else "prev"
            neighbor = pages[(Path(name).parent / dest).as_posix()]
            require(neighbor.neighbors.get(other) == Path(name).name, f"One-way navigation at {name}")

    script = (SITE / "web" / "index.js").read_text(encoding="utf-8").strip()
    records = json.loads(script.removeprefix("window.bookIndex = ").removesuffix(";"))
    targets = set()
    home = {"about": "Profile", "books": "Books", "studies": "Studies", **library.collections}
    for collection, title, heading, url, body in records:
        address = urlsplit(url)
        if address.path == "index.html":
            require(collection == home.get(address.fragment) and title, f"Wrong section for {url}")
        else:
            require(collection in ("APE", "ILE", "Study") and title, f"Unlabelled search result {url}")
        require(address.path in pages and not address.scheme and not address.netloc, f"Bad search result {url}")
        if address.fragment:
            require(address.fragment in pages[address.path].ids, f"Bad search anchor {url}")
        require(url not in targets, "Duplicate search result " + url)
        targets.add(url)
    require((pages.keys() - {"index.html"}) <= targets, "Missing chapter in search")
    require({"index.html#" + key for key in home} <= targets, "Missing homepage search result")
    print(f"{len(records)} search destinations checked.")


def main():
    pages = {}
    for file in SITE.rglob("*.html"):
        page = Page()
        page.feed(file.read_text(encoding="utf-8"))
        require(page.tags["h1"] == 1 and page.tags["main"] == 1, f"Check title and main in {file}")
        pages[file.relative_to(SITE).as_posix()] = page
    files = {file.relative_to(SITE).as_posix() for file in SITE.rglob("*") if file.is_file()}
    links = check_links(pages, files)
    check_reader(pages)
    print(f"{len(pages)} HTML pages and {links} local links checked.")
    for name, refs, tables in (("ape", 39, 6), ("ile", 65, 4)):
        book = SITE.parent / "books" / name
        paths = {name + "/" + path.stem + ".html" for path in book.glob("*.qmd")}
        require(paths == {path for path in pages if path.startswith(name + "/")}, f"Missing or extra chapter in {name}")
        html = [pages[path] for path in paths]
        require(sum(p.tags["table"] for p in html) == sum(p.tags["caption"] for p in html) == tables,
                f"Check table captions in {name}")
        expected = check_volume(html, refs)
        links = check_epub(name, expected, len(paths), refs)
        pdf = (SITE / name / f"beyond-the-bug-{name}.pdf").read_bytes()
        require(pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF"), "Incomplete PDF")
        print(f"{name.upper()} · {sum(expected[0].values())} citations, {refs} references, "
              f"{tables} tables, 3 figures, {links} internal EPUB links.")


if __name__ == "__main__":
    main()
