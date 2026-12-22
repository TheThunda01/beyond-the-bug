# Beyond the Bug

Research and writing by [Brandon J. Huynh, MPH](https://github.com/TheThunda01). The two *Beyond the Bug* books use synthetic exercises and a fictional hospital investigation to teach antimicrobial resistance surveillance.

[Research website](https://thethunda01.github.io/beyond-the-bug/) · [Books](https://thethunda01.github.io/beyond-the-bug/#books) · [Interactive studies](https://thethunda01.github.io/beyond-the-bug/#studies) · [Selected research](https://thethunda01.github.io/beyond-the-bug/#research) · [Writing](https://thethunda01.github.io/beyond-the-bug/#writing)

<p align="center">
  <a href="https://thethunda01.github.io/beyond-the-bug/ape/"><img src="books/ape/cover.jpg" width="36%" alt="Read Beyond the Bug — Applied Practice Experience (APE) on data integration"></a>&nbsp;&nbsp;&nbsp;&nbsp;
  <a href="https://thethunda01.github.io/beyond-the-bug/ile/"><img src="books/ile/cover.jpg" width="36%" alt="Read Beyond the Bug — Integrative Learning Experience (ILE) on genomic epidemiology"></a>
</p>

## Applied Practice Experience

### A Reproducible Framework for Antimicrobial Resistance Data Integration and Genomic Visualization

Two summaries each keep six records and three laboratory links. Which observations changed? Work through three synthetic examples of record selection, linkage, and overlapping results. The proposed checks can be done on paper. The examples cannot establish how a deployed system performs.

[Read the APE](https://thethunda01.github.io/beyond-the-bug/ape/) · [PDF](https://thethunda01.github.io/beyond-the-bug/ape/beyond-the-bug-ape.pdf) · [EPUB](https://thethunda01.github.io/beyond-the-bug/ape/beyond-the-bug-ape.epub) · [Chapters and references](books/ape) · [Synthetic data](books/ape/data)

## Integrative Learning Experience

### Genomic Epidemiology for Antimicrobial Resistance: Evidence, Workflows, and Public Health Practice

A fictional hospital reviews seven isolates from five people and a device. The ten sections follow a team from interpreting a laboratory finding to deciding whether to investigate a shared exposure. Compare the stays and the collection dates with the distance matrix. The evidence leaves the source and direction of transmission open.

[Read the ILE](https://thethunda01.github.io/beyond-the-bug/ile/) · [PDF](https://thethunda01.github.io/beyond-the-bug/ile/beyond-the-bug-ile.pdf) · [EPUB](https://thethunda01.github.io/beyond-the-bug/ile/beyond-the-bug-ile.epub) · [Chapters and references](books/ile) · [Teaching data and published estimates](books/ile/data)

## Interactive studies

These two chapters use public WHO data. The [methods and literature](studies/reporting-panel) explain the reporting groups, indicators, and limitations.

### Can the direction change?

From 2016 to 2024, the mean reported percentage of methicillin-resistant *Staphylococcus aureus* (MRSA) in bloodstream infections rose by 15.177 percentage points across all available reporters. Among the same 18 reporters at both endpoints, it fell by 0.469 points. Requiring both indicators in both years changes the MRSA result again.

![Four reporting rules and their effects on changes in the mean reported MRSA and resistant E. coli percentages, 2016 to 2024.](figures/reporter-comparison.svg)

[Chapter 2](chapters/comparison.md) compares the means for two WHO indicators across all 36 pairs of years from 2016 through 2024. Each reporting country or territory has equal weight. The comparisons cannot establish a global patient-level trend. [Check the calculations](data/reporter-comparison.csv) · [WHO sources and contributors](studies/reporting-panel/contributors.md)

### Who contributed to the count?

[Read the first chapter](https://thethunda01.github.io/beyond-the-bug/chapters/reporting.html) · [Open the GitHub reading copy](chapters/reporting.md)

**What does an increase of 79 reporting countries tell us about antibiotic resistance?**

The [World Health Organization (WHO)](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide) counted 25 countries reporting to GLASS in 2016 and 104 in 2023. Chapter 1 of Brandon Huynh’s *Beyond the Bug* follows those counts from source to chart. It explains what changed in reporting coverage and what a reader would still need to compare resistance over time.

[Try the overlap exercise](https://thethunda01.github.io/beyond-the-bug/chapters/reporting.html#reporting-overlap). WHO also gives a [total for 2016–2023](https://www.who.int/publications/i/item/9789240116337). See how different groups of countries can produce the same net increase, and why the totals alone cannot identify first-time reporters.

![Countries reporting to WHO GLASS. Horizontal bars show 25 in 2016 and 104 in 2023.](figures/glass-participation.svg)

[Two observations in CSV format](data/glass-participation.csv) · [Source and attribution](data/README.md) · [Figure script](scripts/participation_figure.py) · [Build the books](#build-the-books)

## Research and writing

Each project on the [homepage](index.qmd) links to a study or calculation. Use these sources to check the findings.

| Project | What to compare |
| --- | --- |
| [Colombia Dengue Atlas](https://thethunda01.github.io/colombia-dengue-atlas/weeks.html) | Annual totals and weeks 1–52 for dengue in Putumayo in 2020 and 2021. [Week totals](https://github.com/TheThunda01/colombia-dengue-atlas/blob/main/site/data/week-pairs.tsv) |
| [Surveillance data quality](https://github.com/TheThunda01/surveillance-data-quality) | Positive tests divided by all reported tests for human metapneumovirus across 41 weeks and the first 38. [Counts and calculation](https://github.com/TheThunda01/surveillance-data-quality/blob/main/docs/denominator-visualization.md#check-the-hmpv-calculation) |
| [Molecular solubility](https://github.com/TheThunda01/molecular-solubility-benchmark/tree/main/studies/scaffold-exchange) | Mean absolute error on the same test structures with and without related structures in training. [Results by scaffold](https://github.com/TheThunda01/molecular-solubility-benchmark/blob/main/studies/scaffold-exchange/by-scaffold.csv) |
| [GFP active learning](https://thethunda01.github.io/gfp-active-learning/) | Prediction error for the combined rule and diversity alone at 384 labels in each archived run. [Run comparisons](https://github.com/TheThunda01/gfp-active-learning/blob/main/experiments/shortlist_review/results/seed_comparison.csv) |
| [Pasilla expression QC](https://github.com/TheThunda01/pasilla-expression-qc) | Archive and package totals after matching the seven libraries by gene expression. [Sample matches and read counts](https://github.com/TheThunda01/pasilla-expression-qc/blob/main/docs/sample-reconciliation.md) |

The [author page at *Public Health Post*](https://publichealthpost.org/authors/brandon-huynh/) gives my background. [Writing](https://thethunda01.github.io/beyond-the-bug/#writing) links to the original articles. The [project guide](https://github.com/TheThunda01/TheThunda01/blob/main/PROJECT_GUIDE.md) covers the full portfolio.

## Build the books

Install Python 3.9 or later and [Quarto](https://quarto.org/docs/get-started/). The workflow uses Quarto 1.9.37, including its bundled Typst compiler. No additional Python packages are required. From the repository root run `quarto render`. It builds the companion chapters and then the two [standalone books](books). Each book has its own contents, references, PDF, and EPUB. Site search includes both books, the interactive studies, the five featured projects and the essay titles.

Open `_book/index.html` to visit the homepage. Select **Search** or press `Ctrl+K` (on a Mac, `⌘K`) to find a topic, figure or author. The index loads on demand and works from a local copy. On narrow screens, **Menu** opens the site sections. The contents menu switches chapters within a book. A source in either bibliography links back to every passage citing it.

To build just one volume, run `quarto render` inside `books/ape` or `books/ile`. This also builds a local search index limited to that volume. Its library links open the published site.

### Cover and type

Both covers use the [same Typst template](books/layout.typ) as the PDFs. The JPEG displayed here is also the cover inside the corresponding EPUB. After changing a subtitle, cover layout or illustration, run `python3 ../../scripts/edition_styles.py --refresh-cover` from each affected volume directory with [ImageMagick](https://imagemagick.org/) installed. Commit the updated `cover.jpg` alongside its sources. The render checks that the JPEG matches the current cover inputs.

The homepage uses my [public GitHub portrait](https://github.com/TheThunda01) and a decorative illustration of the foothills. The website serves [Source Serif 4](https://github.com/adobe-fonts/source-serif) locally. The [font license](web/fonts/OFL.txt) accompanies the roman and italic files.

### Check the books

```sh
python3 -m unittest discover -s tests
python3 scripts/book_figures.py --check
python3 scripts/check_editions.py
```

The [example checks](tests/test_books.py) recalculate the counts, overlaps, and denominators. The [figure script](scripts/book_figures.py) reads the public tables. Run it without `--check` to redraw the six figures. The final command requires a rendered site. It checks links, citations, tables, figure descriptions, and the presence of both PDF and EPUB files. The render includes these checks. For ebook conformance, validate each EPUB separately with [EPUBCheck](https://www.w3.org/publishing/epubcheck/).

Both the [overlap exercise](scripts/overlap.js) and [year comparison](scripts/panel.js) run locally in the browser. The chapters include worked examples and downloads for readers without JavaScript.

### Check the studies

```sh
python3 -m unittest discover -s tests
python3 scripts/reporting_panel.py
python3 scripts/reporting_panel.py --download
```

The first two commands work offline. The third recalculates chapter 2 using the two WHO series, checks the country and territory names against the [acknowledgements](studies/reporting-panel/contributors.md) and verifies that all 72 rows reproduce the [saved comparison](data/reporter-comparison.csv). An updated source can change the results. See the [reproduction notes](studies/reporting-panel#reproduce-the-study) for the distinction between a new response and a change in the observations.

Regenerate the two charts with `python3 scripts/participation_figure.py` and `python3 scripts/panel_figure.py`.

The [render workflow](.github/workflows/render-book.yml) checks the studies and the assembled site. It creates a build artifact. Publication is a separate step. After reviewing the rendered pages, publish from an up-to-date checkout of `main` with [`quarto publish gh-pages`](https://quarto.org/docs/publishing/github-pages.html). GitHub Pages serves the rendered files from `gh-pages`.
