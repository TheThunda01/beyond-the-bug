# Beyond the Bug

**Book preview · Chapter 1**

[Read the first chapter](https://thethunda01.github.io/beyond-the-bug/chapters/reporting.html) · [Open the GitHub reading copy](chapters/reporting.md)

In 2016, 25 countries reported to the World Health Organization’s antimicrobial resistance surveillance system. By 2023, 104 countries reported. What can that change tell us about the resistance estimates drawn from those reports?

In this preview of Brandon Huynh’s *Beyond the Bug*, follow the two counts from WHO’s publication to the figure below. More countries contributed reports. These counts alone cannot tell us whether resistance increased or decreased.

The Applied Learning Experience and Integrative Learning Experience manuscripts are planned for a later edition.

![Countries reporting to WHO GLASS. Horizontal bars show 25 in 2016 and 104 in 2023.](figures/glass-participation.svg)

[Two observations in CSV format](data/glass-participation.csv) · [Source and attribution](data/README.md) · [Figure script](scripts/participation_figure.py) · [Build the book](#build-the-book)

## Build the book

Install Python 3.9 or later and [Quarto](https://quarto.org/docs/get-started/). From the repository root, run `quarto render`. Quarto redraws the figure from the CSV before rendering. Open `_book/index.html` or run `quarto preview` to read the built edition locally.

To redraw just the figure, run `python3 scripts/participation_figure.py`.

To publish a new edition from a checked-out copy of `main`, run `quarto publish gh-pages`. GitHub Pages serves the rendered files from the `gh-pages` branch.
