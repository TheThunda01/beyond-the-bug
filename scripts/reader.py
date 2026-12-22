"""Typeset Quarto's rendered chapters in the shared HTML reader."""
from collections import defaultdict
from datetime import date
from html import escape, unescape
import json
import os
from pathlib import Path
import re
import shutil

from navigation import (PUBLIC, ROOT, TITLES, catalog, chapter_menu, dialogs,
                        footer, formats, icon, masthead, mobile, pagination, section_menu)

TABLE = re.compile(
    r'(<div id="(table-[\w-]+)" class="book-exhibit">\s*)'
    r'<p><strong>(.*?)</strong></p>\s*'
    r'<table class="caption-top table">(.*?)</table>', re.S
)


def table(match):
    opening, ident, title, body = match.groups()
    headings = re.findall(r"<th>(.*?)</th>", body)
    if not headings:
        raise ValueError("No column names for " + ident)
    compact = ident in ("table-matrix", "table-groups")
    css = "compact-data" if compact else "record-list"
    html = (opening + '<table role="table" class="caption-top table ' + css + '">'
            + '\n<caption><strong>' + title + '</strong></caption>')
    body = body.replace("<thead>", '<thead role="rowgroup">').replace("<tbody>", '<tbody role="rowgroup">')
    body = body.replace("<tr ", '<tr role="row" ')
    body = body.replace("<th>", '<th role="columnheader" scope="col">')
    if ident == "table-groups":
        for full, short in [("Record", "ID"), ("Collection day", "Day collected"), ("Report day", "Day reported")]:
            body = body.replace(">" + full + "</th>",
                                '><span class="wide-label">' + full + '</span>'
                                '<span class="short-label" aria-hidden="true">' + short + '</span></th>')

    def row(group):
        cells = re.findall(r"<td>(.*?)</td>", group[1], re.S)
        if not cells:  # Column headings
            return group[0]
        if len(cells) != len(headings):
            raise ValueError("Inconsistent column count for " + ident)
        fields = ['<th role="rowheader" scope="row">' + cells[0] + '</th>']
        for label, value in zip(headings[1:], cells[1:]):
            hint = '' if compact else '<span class="field" aria-hidden="true">' + label + '</span>'
            fields.append('<td role="cell">' + hint + '<span>' + value + '</span></td>')
        return group[0].replace(group[1], "\n" + "\n".join(fields) + "\n")

    return html + re.sub(r"<tr [^>]*>(.*?)</tr>", row, body, flags=re.S) + "</table>"


def plain(value):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", value)).split())


def content(path):
    html = path.read_text(encoding="utf-8")
    main = re.search(r'<main [^>]*id="quarto-document-content"[^>]*>(.*?)</main>', html, re.S)
    if not main:
        raise ValueError(f"Missing Quarto document in {path}")
    return main[1].strip()


def citation_links(pages, entries):
    """Link each source back to the paragraph(s) that cite it, without scripting."""
    uses = defaultdict(list)
    for key, html in pages.items():
        entry = entries[key]
        title = escape(entry["short"])

        def annotate(match):
            ref = match[1]
            anchor = "cite-" + str(len(uses[ref]) + 1) + "-" + ref[4:]
            uses[ref].append((key, title, anchor))
            return f'<a id="{anchor}" class="citation" href="references.html#{ref}"'

        pages[key] = re.sub(r'<a href="(?:\./)?references\.html#(bib-[\w-]+)"', annotate, html)

    def backlinks(match):
        targets = uses[match[2]]
        if not targets:
            raise ValueError("Uncited reference " + match[2])
        links = []
        for key, label, anchor in targets:
            number = sum(target[0] == key for target in targets)
            if number > 1:
                i = 1 + [a for k, _, a in targets if k == key].index(anchor)
                label += f" ({i})"
            links.append(f'<a href="{key}.html#{anchor}">{label}</a>')
        return match[1] + '<p class="cited-in">Cited in ' + " · ".join(links) + '</p></div>'

    pages["references"] = re.sub(r'(<div id="(bib-[\w-]+)" class="book-entry">.*?</p>)\s*</div>',
                                 backlinks, pages["references"], flags=re.S)


def search_pages(section, entries, pages, prefix):
    """Index a section or reference at a time, including table and figure destinations."""
    data = []
    for key, body in pages.items():
        title = TITLES[section] if key == "index" else entries[key]["title"]
        label = "Study" if section == "chapters" else section.upper()
        address = prefix + key + ".html"
        # Include the full introduction. Only truncate the displayed excerpt in the UI.
        anchors = re.split(r'<(?:section|div) id="([\w-]+)"[^>]*>', body)
        first = plain(anchors[0])
        data.append([label, title, "", address, first])
        for anchor, text in zip(anchors[1::2], anchors[2::2]):
            heading = re.search(r'<(?:h[23]|strong)[^>]*>(.*?)</(?:h[23]|strong)>', text, re.S)
            if anchor.startswith("bib-"):
                name = plain(text)[:65].rsplit(" ", 1)[0] + "…"
            elif anchor.startswith("about-the-"):
                name = "Overview"
            elif anchor in ("reporting-panel", "reporting-overlap"):
                name = "Year comparison" if anchor == "reporting-panel" else "Reporting overlap"
            elif heading:
                name = plain(heading[1])
            else:
                name = ""
            text = plain(text)
            if text.startswith(name):
                text = text[len(name):].lstrip()
            if text or name:
                data.append([label, title, name, address + "#" + anchor, text])
    return data


def document(path, title, layout, section, home, assets, standalone):
    landing = not section
    style = "home" if landing else "reader"
    extra = f'<link rel="stylesheet" href="{assets}{style}.css">'
    if section == "chapters":
        extra += f'\n  <link rel="stylesheet" href="{assets}studies.css">'
    desc = {
        "": ("Brandon J. Huynh, MPH, public health researcher and molecular laboratory scientist. "
             "Explore infectious disease research, essays and both Beyond the Bug books on antimicrobial resistance."),
        "ape": "Three synthetic examples of selecting, linking and displaying antimicrobial resistance observations.",
        "ile": "Follow seven fictional isolates from a laboratory report to a public health decision.",
        "chapters": "Explore reporting coverage and the interpretation of antimicrobial resistance indicators with public WHO data.",
    }[section]
    image = "web/brandon-huynh.jpg" if landing else f"{section}/cover.jpg"
    picture = ""
    if section != "chapters":
        alt = "Brandon J. Huynh, MPH" if landing else "Beyond the Bug · " + section.upper()
        picture = (f'\n  <meta property="og:image" content="{PUBLIC}{image}">'
                   f'\n  <meta property="og:image:alt" content="{alt}">')
    if landing:
        extra += f'\n  <link rel="canonical" href="{PUBLIC}">'
        extra += '\n  <meta property="og:type" content="profile">'
        extra += f'\n  <meta property="og:url" content="{PUBLIC}">'
    author = "Brandon J. Huynh, MPH" if landing else "Brandon Huynh"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)}</title>
  <meta name="author" content="{author}">
  <meta name="description" content="{escape(desc)}">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(desc)}">{picture}
  <link rel="icon" href="{assets}mark.svg" type="image/svg+xml">
  <link rel="preload" href="{assets}fonts/roman.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{assets}base.css">
  {extra}
  <script src="{assets}reader.js" defer></script>
</head>
<body id="top" class="{'reader ' + section if section else 'library'}" data-index="{assets}index.js">
{masthead(home, section)}
{layout}
{footer(landing)}
{dialogs(standalone)}
</body>
</html>
"""
    path.write_text(html, encoding="utf-8")


def home_index(html):
    """Build local search entries from the visible text and stable section anchors."""
    def entry(label, title, anchor, text):
        return [label, title, "", "index.html#" + anchor, text]

    intro = re.search(r'<header class="intro".*?</header>', html, re.S)[0]
    data = [entry("Profile", "Brandon J. Huynh, MPH", "about", plain(intro)),
            entry("Books", "Beyond the Bug", "books",
                  "Applied Practice Experience (APE) and Integrative Learning Experience (ILE). "
                  "Antimicrobial resistance surveillance. PDF and EPUB editions."),
            entry("Studies", "Interactive studies", "studies",
                  "Who contributed to the count? Can the direction change?")]
    for tag, body in re.findall(r"<article ([^>]*)>(.*?)</article>", html, re.S):
        group = re.search(r'data-collection="([^"]+)"', tag)
        if group is None:
            continue  # The book reader already indexes both volumes.
        anchor = re.search(r'id="([\w-]+)"', tag)[1]
        heading = re.search(r"<h3\b[^>]*>(.*?)</h3>", body, re.S)
        if not heading:
            raise ValueError("Missing search heading for " + anchor)
        title = plain(heading[1])
        text = body[:heading.start()] + body[heading.end():]
        if group[1] == "Writing":
            text = "Public Health Post · " + text
        data.append(entry(group[1], title, anchor, plain(text)))
    return data


def homepage(site):
    path = site / "index.html"
    main = content(path)
    start = main.index("<!--home:start-->") + len("<!--home:start-->")
    body = main[start:main.index("<!--home:end-->", start)].strip()
    body = re.sub(r' class="anchored"(?: data-anchor-id="library")?', "", body)
    for name in ("right", "external", "south"):
        body = body.replace("<!--" + name + "-->", icon(name))
    layout = '<main id="quarto-document-content" tabindex="-1">' + body + '</main>'
    document(path, "Brandon J. Huynh, MPH · Research, writing and Beyond the Bug", layout, "", "", "web/", False)
    return home_index(body)


def title_page(meta, section, first):
    published = date.fromisoformat(meta["date"])
    return f"""<header id="title-block-header" class="front">
      <p class="label">{escape(meta['volume-label'])}</p>
      <h1>Beyond <em>the</em> Bug</h1>
      <p class="subtitle">{escape(meta['subtitle'])}</p>
      <p class="byline">{escape(meta['author'])} <span>·</span>
        <time datetime="{published}">{published:%B} {published.day}, {published.year}</time></p>
      <div class="start"><a class="action" href="{first}.html">Start reading {icon('right')}</a>
        {formats(section)}</div>
    </header>"""


def article(html, section, key, entries, meta):
    study = section == "chapters"
    item = entries[key]
    if key == "index":
        header = title_page(meta, section, list(entries)[1])
        html = re.sub(r'<h1 class="unnumbered">(About the [^<]+)</h1>',
                      r'<p class="visually-hidden">\1</p>', html)
    else:
        h1 = re.search(r'<h1\b.*?</h1>', html, re.S)[0]
        kind = "Interactive studies" if study else section.upper()
        if item["group"]:
            kind += ' <span>/</span> ' + item["group"]
        header = f'<header id="title-block-header"><p class="label">{kind}</p>{h1}</header>'
    body = re.sub(r'^<header id="title-block-header".*?</header>', "", html, count=1, flags=re.S)
    if study:
        body = re.sub(r'<img src="([^"]+.svg)"[^>]*>', r'<a href="\1" class="lightbox">\g<0></a>', body)
    body = re.sub(r'(<a [^>]*class="lightbox"[^>]*><img [^>]+>)(</a>)',
                  lambda match: (match[1] + '<span class="magnify">' + icon("zoom")
                                 + ' Enlarge figure</span>' + match[2]), body)
    return header + "\n" + TABLE.sub(table, body.strip())


def render_section(site, section, standalone=False):
    meta, entries = catalog(section)
    prefix = "" if standalone else section + "/"
    here = site / prefix
    home = PUBLIC if standalone else "../"
    assets = "web/" if standalone else "../web/"
    pages = {key: article(content(here / (key + ".html")), section, key, entries, meta) for key in entries}
    index = search_pages(section, entries, pages, prefix)
    if section != "chapters":
        citation_links(pages, entries)
        for cover in ("cover.png", "cover.jpg"):
            shutil.copyfile(ROOT / "books" / section / cover, here / cover)

    for key, html in pages.items():
        items = [(anchor, plain(heading)) for anchor, heading in
                 re.findall(r'<h2 [^>]*data-anchor-id="([^"]+)"[^>]*>(.*?)</h2>', html, re.S)]
        if key == "references":
            refs = re.findall(r'<div id="(bib-[\w-]+)" class="book-entry">\s*<p>(.)', html)
            for start, end in ("AD", "EH", "IL", "MP", "QT", "UZ"):
                group = [ref for ref, initial in refs if start <= initial.upper() <= end]
                if group:
                    items.append((group[0], start + "–" + end))
        chapters = chapter_menu(section, key, entries, home)
        sections = section_menu(items)
        title = "Beyond the Bug · " + (section.upper() if section != "chapters" else "Studies")
        if key != "index":
            title = entries[key]["title"] + " – " + title
        layout = f"""{mobile(section, chapters, sections, bool(items))}
<div class="reading-grid">
  <aside id="quarto-sidebar" class="rail" aria-label="{'Study' if section == 'chapters' else section.upper()} navigation">
    {chapters}
  </aside>
  <div class="column">
    <main id="quarto-document-content" class="content" tabindex="-1">
      {html}
    </main>
    {pagination(entries, key, home, section)}
  </div>
  <aside class="section-links" id="TOC" aria-label="Section navigation">{sections}</aside>
</div>"""
        document(here / (key + ".html"), title, layout, section, home, assets, standalone)

    return index


def assemble(site, standalone=None):
    data = [] if standalone else homepage(site)
    for section in ([standalone] if standalone else TITLES):
        data.extend(render_section(site, section, bool(standalone)))
    web = site / "web"
    # Standalone readers do not need the homepage artwork or styles.
    skip = shutil.ignore_patterns("foothills.webp", "brandon-huynh.jpg", "home.css") if standalone else None
    shutil.copytree(ROOT / "web", web, dirs_exist_ok=True, ignore=skip)
    shutil.copyfile(ROOT / "books" / "reader.css", web / "reader.css")
    if not standalone:
        shutil.copyfile(ROOT / "styles.css", web / "studies.css")
    # Load on demand, including from a local file without a server.
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (web / "index.js").write_text("window.bookIndex = " + payload + ";\n", encoding="utf-8")
    # All pages now use the same self-contained styles, controls and search.
    for folder in ([site] if standalone else [site, site / "ape", site / "ile"]):
        unused = folder / "site_libs"
        if unused.is_dir() and not unused.is_symlink():
            shutil.rmtree(unused)


if __name__ == "__main__" and not os.environ.get("BTB_ASSEMBLING"):
    folder = Path.cwd()
    if folder in (ROOT / "books" / "ape", ROOT / "books" / "ile"):
        assemble(folder / "_book", folder.name)
