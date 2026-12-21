# ILE teaching data and published estimates

Brandon Huynh · *Beyond the Bug* · [Read the handbook](https://thethunda01.github.io/beyond-the-bug/ile/)

## Fictional hospital

The inventory, analysis history, stays, and distances are invented. The case is designed to explore what an observation can support. No patient, device, or facility in these files represents a real investigation.

| File | Unit and identifiers | Interpretation |
| --- | --- | --- |
| [Isolate inventory](isolates.csv) | One row per `isolate_id`. Each `source_id` is a person or a device. | `collection_day` is relative to the start of the case. The stated `finding` does not supply a complete susceptibility result. K01 and K05 came from P01 at different times. |
| [Analysis history](analyses.csv) | One analysis attempt and its read set per row. Join on `isolate_id`. | K03 has a failed attempt and an accepted repeat. Eight attempts refer to seven isolates. Acceptance is distinct from inclusion in the illustrative matrix. |
| [Care intervals](stays.csv) | One recorded stay per source and location in this example. | Include `start_day` and exclude `end_day`. P01 left Unit A as the stay in Unit B began. Device D has only a specimen date, so there is no device row in this file. |
| [Distance matrix](distances.csv) | A square symmetric matrix of constructed pairwise differences. Row and column labels are isolate IDs. | Five isolates appear in this comparison. E01 belongs to another species. K05 is omitted for space. An omitted distance is unknown. A zero for K02 and ENV01 cannot establish direction of transmission. |

In the three tables with a `synthetic` column, every value is true. The matrix is also entirely synthetic. [Case inventory](https://thethunda01.github.io/beyond-the-bug/ile/case.html#table-sources) · [Pairwise comparison](https://thethunda01.github.io/beyond-the-bug/ile/relationships.html#table-matrix) · [Timeline](https://thethunda01.github.io/beyond-the-bug/ile/response.html#diagram-timeline)

## Separate network example

[Network](network.csv) gives one undirected pair per row. The three letters are independent of the hospital case. Only pairs with at most two differences receive an edge in [Figure 2](https://thethunda01.github.io/beyond-the-bug/ile/distance.html#diagram-network). The cutoff illustrates a mathematical property of a path and has no clinical interpretation.

## Published global estimates

[Mortality](mortality.csv) contains three estimates from the Findings section of [GBD 2021 Antimicrobial Resistance Collaborators (2024)](https://doi.org/10.1016/S0140-6736(24)01867-1). The estimates and both limits of each 95% uncertainty interval are in millions of deaths in the indicated year. These values are independent of the fictional exercises.

The 2021 attributable and associated estimates use different comparisons for the same resistant infections. Do not add them. The 2050 attributable value is a reference-scenario forecast. [Figure 1 and interpretation](https://thethunda01.github.io/beyond-the-bug/ile/resistance.html#diagram-mortality) · [Figure code](../../../scripts/book_figures.py) · [Independent calculations](../../../tests/test_books.py)
