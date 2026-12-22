// The PDF and ebook share a single typeset cover. Art has no embedded type.
#let volume = [$volume-label$]
#let applied = "$volume-label$" == "Applied Practice Experience"
#let accent = if applied { rgb("#005c55") } else { rgb("#a23218") }
#let rule = if applied { rgb("#bbcfcc") } else { rgb("#d2c5bf") }
#let ink = rgb("#14282e")
#let cream = rgb("#fff3dd")
#set document(title: [Beyond the Bug — $subtitle$], author: "Brandon Huynh")
#set page(paper: "us-letter", margin: 0pt, background: image("art.jpg", width: 100%, height: 100%, fit: "cover"))
#set text(font: "Libertinus Serif", lang: "en", fill: cream, size: 11.5pt)
#place(top + left, dx: 54pt, dy: 37pt, block(width: 514pt)[
  #set text(weight: "bold", tracking: .21em, size: 21pt)
  BRANDON HUYNH #h(1fr) #if applied { "APE" } else { "ILE" }
])
#place(top + left, dx: 48pt, dy: 99pt)[
  #set text(size: 106pt, weight: "bold", tracking: -.039em)
  #set par(leading: .185em)
  Beyond \
  the Bug
]
#place(top + left, dx: 54pt, dy: 295pt, block(width: 522pt)[
  #set text(size: 27.5pt, tracking: -.008em)
  #set par(leading: .46em)
  #let title = "$subtitle$"
  #let breaks = if applied { (" for ", " Data ") } else { (" for ", " Evidence, ") }
  #for word in breaks {
    let pair = title.split(word)
    assert(pair.len() == 2, message: "Review the cover line breaks for this subtitle")
    pair.first() + " " + word.trim()
    linebreak()
    title = pair.last()
  }
  #title
])
#pagebreak()
#set text(fill: ink)
#set par(justify: false, leading: 0.59em, spacing: 0.80em)
#show link: set text(fill: accent)
#let bar = line(length: 100%, stroke: 0.65pt + rule)
#set page(
  background: none,
  margin: (left: 0.86in, right: 0.86in, top: 0.86in, bottom: 0.81in),
  header: [
    #set text(size: 9.8pt, fill: accent)
    *Beyond the Bug* #h(1fr) #volume
    #v(-5pt)
    #bar
  ],
  footer: [
    #set text(size: 9.5pt, fill: ink)
    Brandon Huynh #h(1fr) #context if counter(page).get().first() == 2 [Public edition · December 2026 #h(1fr)] #context counter(page).display()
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
  fill: (x, y) => if y == 0 { if applied { rgb("#e5f1ee") } else { rgb("#f9ede6") } },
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
