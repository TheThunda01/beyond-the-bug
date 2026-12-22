"""Shared controls for the Quarto library, books and companion studies."""
from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PROFILE = "https://github.com/TheThunda01"
REPO = PROFILE + "/beyond-the-bug"
PUBLIC = "https://thethunda01.github.io/beyond-the-bug/"
TITLES = {"ape": "Data integration", "ile": "Genomic epidemiology", "chapters": "Interactive studies"}
# Compact navigation labels only. Full titles, sequence and numbering come from
# the book manuscripts and Quarto manifests.
LABELS = {
    "ape": {
        "index": "Overview", "question": "Export contents", "methods": "Scope and methods",
        "selection": "Reconstructing an export", "observations": "Linking observations",
        "export": "Reviewing the export", "visualization": "Visualization",
        "release": "Sharing decisions", "evaluation": "Workflow evaluation",
        "discussion": "Discussion", "conclusion": "Conclusion", "references": "References",
    },
    "ile": {
        "index": "Overview", "case": "Opening case", "resistance": "Resistance findings",
        "comparison": "Comparing results", "relationships": "Trees and networks",
        "distance": "Genetic distance", "exposure": "Shared exposure", "records": "Defining a record",
        "reporting": "Reproducing a report", "display": "Sharing a display",
        "response": "Surveillance signals", "evaluation": "Program evaluation",
        "conclusion": "Conclusion", "references": "References",
    },
    "chapters": {"reporting": "Who contributed to the count?", "comparison": "Can the direction change?"},
}
GROUPS = {
    "ape": {"question": "Reading the data", "observations": "From source to release",
            "evaluation": "Evaluation", "references": ""},
    "ile": {"resistance": "Part I", "records": "Part II", "response": "Part III", "conclusion": ""},
    "chapters": {},
}
PATHS = {
    "book": "M2 4.5Q7 5 12 8.4Q17 5 22 4.5V18Q16.5 18 12 21Q7.5 18 2 18ZM12 8.4V21",
    "right": "M2.8 12H21M14 5l7 7-7 7",
    "left": "M21.2 12H3m7-7-7 7 7 7",
    "up": "M12 21V3m-7 7 7-7 7 7",
    "external": "M5 19 19 5M6 5h13v13",
    "search": "M16.3 16.3 22 22M18.5 10.5a8 8 0 1 1-16 0 8 8 0 0 1 16 0",
    "south": "M12 3v18m-7-7 7 7 7-7",
    "menu": "M2 5h20M2 12h20M2 19h20",
    "down": "m5 9 7 7 7-7",
    "close": "M5 5l14 14M19 5 5 19",
    "zoom": "M16.3 16.3 22 22M18.5 10.5a8 8 0 1 1-16 0 8 8 0 0 1 16 0M6.5 10.5h8M10.5 6.5v8",
}


def icon(name):
    return (f'<svg class="icon {name}" viewBox="0 0 24 24" width="24" height="24" '
            'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="{PATHS[name]}"/></svg>')


def top_link():
    return f'<a class="top-link" href="#top">Back to top {icon("up")}</a>'


def masthead(home, section):
    library = not section
    prefix = "" if library else home + "index.html"
    current = {"ape": "Books", "ile": "Books", "chapters": "Studies"}.get(section)

    def item(name):
        active = ' aria-current="location"' if name == current else ""
        return f'<a href="{prefix}#{name.lower()}"{active}>{name}</a>'

    links = "".join(item(name) for name in ("Books", "Studies", "Research", "Writing"))
    links += f'<a class="github" href="{PROFILE}">GitHub {icon("external")}</a>'
    return f"""<a href="#quarto-document-content" class="skip">Skip to content</a>
<header class="masthead">
  <div class="bar">
    <a class="brand" href="{home}index.html">{icon("book")}Brandon Huynh</a>
    <nav aria-label="Main">
      <div class="site-links">{links}</div>
      <button type="button" class="search-trigger" hidden aria-haspopup="dialog" aria-controls="search-dialog"
        aria-label="Search" aria-keyshortcuts="Control+k Meta+k">{icon("search")}<span>Search</span></button>
      <details class="site-menu">
        <summary>Menu {icon("menu")}{icon("close")}</summary>
        <div class="site-items">{links}</div>
      </details>
    </nav>
  </div>
  {'' if library else '<div class="progress" aria-hidden="true"></div>'}
</header>"""


def footer(landing):
    if not landing:
        return f"""<footer class="site-footer"><div class="bar">
  <a href="{PROFILE}">Brandon Huynh</a>{top_link()}
</div></footer>"""
    return f"""<footer class="contact" id="profile">
  <div class="wrap">
    <div class="credentials">
      <p class="name">Brandon J. Huynh, MPH</p>
      <div class="details">
        <p>Albuquerque, New Mexico</p>
        <p>MPH in epidemiology and biostatistics, Tufts University School of Medicine</p>
      </div>
      <nav aria-label="Profiles">
        <a href="{PROFILE}">GitHub {icon("external")}</a>
        <a href="https://orcid.org/0009-0005-5558-6621">ORCID {icon("external")}</a>
        <a href="https://www.linkedin.com/in/brandon-huynh-mph-0326b7319/">LinkedIn {icon("external")}</a>
      </nav>
    </div>
    <div class="bar">
      <a href="#books">{icon("book")}Beyond the Bug</a>{top_link()}
    </div>
  </div>
</footer>"""


def dialogs(standalone):
    scope = "Search this volume" if standalone else "Search this site"
    hint = "Chapter, topic or author" if standalone else "Book, study, project or essay"
    return f"""<dialog id="search-dialog" aria-labelledby="search-title">
  <div class="dialog-header"><h2 id="search-title">{scope}</h2>
    <button type="button" class="dismiss" aria-label="Close search">{icon("close")}</button></div>
  <label class="search-field">{icon("search")}
    <input id="query" type="search" autocomplete="off" aria-label="{scope}"
      placeholder="{hint}" maxlength="150" autofocus>
  </label>
  <p role="status" id="search-status"></p>
  <ol id="results"></ol>
</dialog>
<dialog id="zoom-dialog" aria-labelledby="zoom-title">
  <div class="dialog-header"><h2 id="zoom-title">Figure</h2>
    <button type="button" id="enlarge">Zoom in</button>
    <button type="button" class="dismiss" aria-label="Close figure" autofocus>{icon("close")}</button></div>
  <div class="full-figure"></div>
</dialog>"""


def catalog(section):
    folder = ROOT if section == "chapters" else ROOT / "books" / section
    config = (folder / "_quarto.yml").read_text(encoding="utf-8")
    keys = re.findall(r"^    - (?:chapters/)?([a-z]+)\.(?:md|qmd)$", config, re.M)
    if section == "chapters":
        keys.remove("index")
    if set(keys) != LABELS[section].keys() or len(keys) != len(set(keys)):
        raise ValueError("Update the navigation labels for " + section)
    metadata = dict(re.findall(r'^ *(volume-label|subtitle|date|author): "([^"]+)"$', config, re.M))
    entries = {}
    group = ""
    for n, key in enumerate(keys, 1):
        group = GROUPS[section].get(key, group)
        source = folder / "chapters" / (key + ".md") if section == "chapters" else folder / (key + ".qmd")
        heading = re.search(r"^# (.+?)(?: \{[^}]+\})?$", source.read_text(encoding="utf-8"), re.M)[1]
        number = re.match(r"^(\d+)\. ", heading)
        entries[key] = {
            "short": LABELS[section][key], "title": heading, "group": group,
            "number": str(n) if section == "chapters" else number[1] if number else "",
        }
    return metadata, entries


def formats(section):
    return '<div class="formats">' + "".join(
        f'<a href="beyond-the-bug-{section}.{kind}" aria-label="{section.upper()} as {kind.upper()}">'
        f'{kind.upper()}</a>' for kind in ("pdf", "epub")) + '</div>'


def chapter_menu(section, current, entries, home):
    if section == "chapters":
        intro = f'<a class="study-home" href="{home}index.html#studies">Interactive studies</a>'
        extra = f"""<div class="data-links">
          <h3>Study data</h3>
          <a href="../data/glass-participation.csv">Reporting counts (CSV)</a>
          <a href="../data/reporter-comparison.csv">Year comparisons (CSV)</a>
          <a href="{REPO}/blob/main/studies/reporting-panel/contributors.md">Contributors {icon("external")}</a>
        </div>"""
        other = f'<a class="explore" href="{home}index.html#books">{icon("left")} Both books</a>'
    else:
        intro = f"""<div class="book-id">
          <a class="binding" href="index.html">
            <img src="cover.jpg" width="952" height="1232" alt="Beyond the Bug · {section.upper()} overview">
          </a>
          <div><a class="volume-title" href="index.html">{TITLES[section]}</a>
            <p>{section.upper()}</p>{formats(section)}</div>
        </div>"""
        extra = ""
        alt = "ile" if section == "ape" else "ape"
        other = f'<a class="explore" href="{home}{alt}/index.html">{icon("right")} Explore the {alt.upper()}</a>'
    items = []
    for key, item in entries.items():
        if GROUPS[section].get(key):
            items.append(f'<li class="group">{item["group"]}</li>')
        active = ' aria-current="page"' if key == current else ""
        number = f'<span>{item["number"]}</span> ' if item["number"] else ""
        items.append(f'<li><a href="{key}.html"{active} title="{escape(item["title"])}">'
                     f'{number}{escape(item["short"])}</a></li>')
    return f"""{intro}
      <nav class="chapters" aria-label="Chapters">
        <h2>Contents</h2><ul>{''.join(items)}</ul>
      </nav>{extra}{other}"""


def section_menu(items):
    if not items:
        return top_link()
    links = "".join(f'<li><a href="#{anchor}">{escape(name)}</a></li>' for anchor, name in items)
    return f'<nav aria-label="On this page"><h2>On this page</h2><ul>{links}</ul></nav>{top_link()}'


def mobile(section, chapters, sections, has_sections):
    def drawer(name, content):
        return (f'<details name="reader-menu"><summary>{name} {icon("down")}</summary>'
                f'<div class="drawer">{content}</div></details>')
    label = "Contents" if section == "chapters" else section.upper() + " contents"
    return ('<div class="mobile-nav" role="region" aria-label="Reading tools">' + drawer(label, chapters)
            + (drawer("On this page", sections) if has_sections else top_link()) + '</div>')


def pagination(entries, current, home, section):
    keys = list(entries)
    index = keys.index(current)

    def link(offset):
        i = index + offset
        prev = offset == -1
        if i not in range(len(keys)):
            anchor, title = ("studies", "Interactive studies") if section == "chapters" else ("books", "Both books")
            href = home + "index.html#" + anchor
        else:
            href, title = keys[i] + ".html", entries[keys[i]]["title"]
        label = icon("left") + " Previous" if prev else "Next " + icon("right")
        return (f'<a href="{href}" rel="{"prev" if prev else "next"}">'
                f'<span>{label}</span>{escape(title)}</a>')
    return f'<nav class="pagination" aria-label="Previous and next chapter">{link(-1)}{link(1)}</nav>'
