"""Add table labels for narrow screens and name Quarto's navigation landmarks."""
from pathlib import Path
import re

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


def finish(path, short_title=None):
    """Changes are idempotent so that incremental renders can reuse old pages."""
    source = path.read_text(encoding="utf-8")
    page = source.replace('<nav id="quarto-sidebar" class=', '<nav id="quarto-sidebar" aria-label="Chapters" class=')
    page = page.replace('<nav class="page-navigation">', '<nav class="page-navigation" aria-label="Previous and next chapter">')
    page = page.replace('<nav class="quarto-secondary-nav">', '<nav class="quarto-secondary-nav" aria-label="Mobile navigation">')
    if path.name == "index.html" and short_title:
        page = page.replace("<title>Beyond the Bug</title>", "<title>Beyond the Bug · " + short_title + "</title>")
        # Quarto places both the book title and the introductory chapter at level one.
        page = re.sub(r'<h1 class="unnumbered">(About the [^<]+)</h1>',
                      r'<p class="visually-hidden">\1</p>', page)
    if short_title:
        page = TABLE.sub(table, page)
    if source != page:
        path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    here = Path.cwd()
    site = here / "_book"
    for file in site.glob("*.html"):
        finish(file, here.name.upper())
