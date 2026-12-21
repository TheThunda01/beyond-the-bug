// PDF edition. Keep text, links, tables and vector diagrams selectable.
#let ink = rgb("#142f3c")
#let accent = rgb("#006864")
#let rule = rgb("#bbcfcc")
#let rust = rgb("#963e22")
#let volume = [$volume-label$]
#set document(title: [Beyond the Bug — $subtitle$], author: "Brandon Huynh")
#set page(paper: "us-letter", margin: (left: 0.86in, right: 0.86in, top: 0.86in, bottom: 0.81in))
#set text(font: "Libertinus Serif", lang: "en", fill: ink, size: 11.5pt)
#set par(justify: false, leading: 0.59em, spacing: 0.80em)
#show link: set text(fill: accent)
#let bar = line(length: 100%, stroke: 0.65pt + rule)

#let applied = "$volume-label$" == "Applied Practice Experience"
#let band = if applied { accent } else { rust }
#text(size: 14pt, weight: "bold", fill: band, tracking: .055em)[BRANDON HUYNH]
#h(1fr)
#text(size: 14pt, weight: "bold", fill: band, tracking: .08em)[#if applied { "APE" } else { "ILE" }]
#v(1.1in)
#text(size: 54pt, weight: "bold", tracking: -.022em)[Beyond the Bug]
#v(8pt)
#block(width: 94%)[#text(size: 23pt, fill: band, weight: "regular")[$subtitle$]]
#v(1fr)
#block(height: 1.7in, width: 100%)[
  #for n in range(7) {
    let level-y = (10 + 14 * n) * 1pt
    let x = (55, 176, 114, 290, 207, 363, 320).at(n) * 1pt
    place(top + left, dy: level-y, line(length: 100%, stroke: 0.45pt + rule))
    place(top + left, dy: level-y, dx: x - 29pt, line(length: 58pt, stroke: 2pt + band))
    place(top + left, dy: level-y - 4.5pt, dx: x - 4.5pt, circle(radius: 4.5pt, fill: if n == 4 { ink } else { band }, stroke: white + 1pt))
  }
]
#v(0.29in)
#bar
#v(4pt)
#text(size: 14pt, weight: "bold", fill: ink)[#volume]
#v(3pt)
#text(size: 12pt)[Public edition · December 2026]
#pagebreak()
#set page(
  header: [
    #set text(size: 9.8pt, fill: accent)
    *Beyond the Bug* #h(1fr) #volume
    #v(-5pt)
    #bar
  ],
  footer: [
    #set text(size: 9.5pt, fill: ink)
    Brandon Huynh #h(1fr) #context counter(page).display()
  ]
)
#show outline.entry: set text(size: 12pt)
#outline(title: [Contents], depth: 1, indent: auto)
#set heading(numbering: none)
#show heading.where(level: 1): it => {
  pagebreak(weak: true)
  block(above: 2pt, below: 18pt, sticky: true)[
    #set par(leading: 0.45em)
    #text(size: 23pt, fill: ink, weight: "bold")[#it.body]
  ]
}
#show heading.where(level: 2): it => block(above: 15pt, below: 7pt, sticky: true)[#text(fill: accent, size: 15.5pt, weight: "bold")[#it.body]]
#show heading.where(level: 3): it => block(above: 13pt, below: 6pt, sticky: true)[#text(fill: ink, size: 12.1pt, weight: "bold")[#it.body]]
#show table: set text(size: 10.1pt)
#show table: set par(leading: 0.48em)
#set table(
  stroke: (x, y) => (bottom: .55pt + rule),
  fill: (x, y) => if y == 0 { rgb("#e5f1ee") },
  inset: (x: 5pt, y: 5pt)
)
#show table.cell.where(y: 0): set text(weight: "bold", fill: ink)
#show quote.where(block: true): it => block(breakable: false, inset: (left: 13pt), stroke: (left: 2pt + accent))[#it.body]
#show block: it => {
  if it.has("label") and (repr(it.label).starts-with("<bib-") or repr(it.label).starts-with("<diagram-") or repr(it.label).starts-with("<table-")) {
    if repr(it.label).starts-with("<bib-") {
      set text(size: 10.5pt)
      set par(leading: 0.54em)
      block(breakable: false, above: 10pt, below: 10pt, it.body)
    } else {
      block(breakable: false, above: 12pt, below: 12pt, it.body)
    }
  } else { it }
}

$body$
