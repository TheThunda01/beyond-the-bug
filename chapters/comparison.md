# Can the direction change?

The mean reported percentage of methicillin-resistant *Staphylococcus aureus* (MRSA) rose from **24.37%** in 2016 to **39.55%** in 2024. Compare only the 18 countries and territories with a value in both years and it fell from **25.73%** to **25.26%**.

How can both statements be true? The first comparison gives equal weight to 19 reporters in 2016 and 96 in 2024. The second gives equal weight to the **same 18** each time. The two calculations answer different questions.

## What is being averaged?

A reporter here is a country or territory with a value for the selected indicator and year in the [WHO Global Health Observatory](https://www.who.int/data/gho/info/gho-odata-api). [Chapter 1](reporting.md) counts participation in GLASS more broadly. A country can contribute to surveillance without having a value for this particular measure.

The [UN metadata for indicator 3.d.2](https://unstats.un.org/sdgs/metadata/files/Metadata-03-0D-02.pdf#page=6) define two percentages for bloodstream infections. Each uses a different group of patients as its denominator.

- **[MRSA](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/sdg-3.d.2-amr-infect-mrsa).** Among patients whose blood samples grew *S. aureus*, what percentage had methicillin-resistant *S. aureus*?
- **[Resistant *E. coli*](https://www.who.int/data/gho/data/indicators/indicator-details/gho/sdg-3.d.2--proportion-of-bloodstream-infections-due-to-selected-antimicrobial-resistant-organisms--median-%28-%29).** Among patients whose blood samples grew *Escherichia coli*, what percentage had *E. coli* resistant to third-generation cephalosporins?

Each country or territory contributes one percentage. A reporter with fewer tested patients has the same weight as one with more. These means cannot tell us the share of all patients worldwide with resistant infections.

## Compare two years

Choose an indicator and a pair of years. Each cell compares the direction of change using all available reporters and then the same reporters at both endpoints. Select a cell for the counts and estimates.

<div id="reporting-panel">
<p>The worked example and downloadable CSV below are available without JavaScript.</p>
</div>

<script src="../scripts/panel-data.js" defer></script>
<script src="../scripts/panel.js" defer></script>

[Download all 72 comparisons (CSV)](../data/reporter-comparison.csv) · [Methods and literature search](https://github.com/TheThunda01/beyond-the-bug/tree/main/studies/reporting-panel) · [Data contributors](https://github.com/TheThunda01/beyond-the-bug/blob/main/studies/reporting-panel/contributors.md)

## Four ways to choose reporters

<img src="../figures/reporter-comparison.svg" alt="Changes from 2016 to 2024 in percentage points. Across all reporters the MRSA mean rose 15.177 and the resistant E. coli mean rose 15.349. With the same reporters in each year, MRSA fell 0.469 and resistant E. coli rose 2.191.">

1. **All available.** Use every value for the selected indicator in each year. This describes what was available at each endpoint.
2. **Same reporters.** Keep countries and territories with that indicator in both years. For 2016 and 2024, each indicator has 18 such reporters. Their membership differs.
3. **Both indicators.** Require both measures in both years. The 16 reporters that meet this rule show small increases in both means, 0.268 points for MRSA and 1.032 for resistant *E. coli*.
4. **Every year.** Keep only reporters with the selected indicator in all nine years, even for a shorter comparison. This leaves 15 for MRSA and 13 for resistant *E. coli*. Their 2016–2024 mean changes were −1.896 and +1.210 points, respectively.

All changes use the original numeric values before rounding. A rise from 20% to 25% would be five percentage points.

## How much does one reporter matter?

Start with the 18 MRSA reporters observed at both endpoints in 2016 and 2024. Omit one, recalculate the mean change among the remaining 17 and repeat until every reporter has been omitted once. The changes range from **−4.786 to +2.682 points**. Four of the 18 calculations show an increase. For resistant *E. coli*, all 18 calculations show an increase, ranging from **+1.385 to +3.061 points**. These ranges measure sensitivity to membership.

Changing the statistic also changes the question. Among the 18 MRSA reporters, subtracting the 2016 median from the 2024 median gives **+2.48 points**. Calculating each reporter’s change first and then taking the median gives **−0.88 points**. The reporters at the middle of the distribution can differ between years.

## What can we conclude?

In 7 of 36 MRSA comparisons and 13 of 36 resistant *E. coli* comparisons, the mean rose across all reporters and fell in the matched group. The pairs share years and reporters. Counting them describes this extract and cannot establish how often this would happen elsewhere.

Matching countries leaves open changes in the laboratories, tested patients, diagnostic access and sampling practices within each country. [An assessment of GLASS in the Eastern Mediterranean Region](https://doi.org/10.1016/j.mgmed.2025.100046) explains why representativeness requires separate evidence. Before interpreting a trend, ask which reporters, sites and patients contributed in each year.

The calculations use [WHO’s two indicator series](https://github.com/TheThunda01/beyond-the-bug/blob/main/studies/reporting-panel/contributors.md), accessed 21 December 2026. The [study record](https://github.com/TheThunda01/beyond-the-bug/tree/main/studies/reporting-panel) documents the analysis, exclusions, source fingerprints and limitations. The results describe the reporting groups selected here. No WHO endorsement is implied.
