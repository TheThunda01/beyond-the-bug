# Beyond the Bug

Book preview · Chapter 1

[Read the first chapter](https://thethunda01.github.io/beyond-the-bug/chapters/reporting.html) · [Open the GitHub reading copy](chapters/reporting.md)

**What does an increase of 79 reporting countries tell us about antibiotic resistance?**

The [World Health Organization (WHO)](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide) counted 25 countries reporting to GLASS in 2016 and 104 in 2023. Chapter 1 of Brandon Huynh’s *Beyond the Bug* follows those counts from source to chart. It explains what changed in reporting coverage and what a reader would still need to compare resistance over time.

This preview contains one chapter. The two longer manuscripts are outside this edition.

![Countries reporting to WHO GLASS. Horizontal bars show 25 in 2016 and 104 in 2023.](figures/glass-participation.svg)

[Two observations in CSV format](data/glass-participation.csv) · [Source and attribution](data/README.md) · [Figure script](scripts/participation_figure.py) · [Build the book](#build-the-book)

## Build the book

Install Python 3.9 or later and [Quarto](https://quarto.org/docs/get-started/). From the repository root, run `quarto render`. Quarto redraws the figure from the CSV before rendering. Open `_book/index.html` or run `quarto preview` to read the built edition locally.

To redraw just the figure, run `python3 scripts/participation_figure.py`.

The [render workflow](.github/workflows/render-book.yml) checks the chart and the downloadable files. It creates a build artifact. Publication is a separate step. After reviewing the rendered pages, publish from an up-to-date checkout of `main` with [`quarto publish gh-pages`](https://quarto.org/docs/publishing/github-pages.html). GitHub Pages serves the rendered files from `gh-pages`.
