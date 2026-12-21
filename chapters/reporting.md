# Who contributed to the count?

The World Health Organization (WHO) counted **25 reporting countries in 2016** and **104 in 2023** in its Global Antimicrobial Resistance and Use Surveillance System (GLASS). Both numbers describe participation. Neither tells us how many infections were resistant to an antibiotic. [WHO published the comparison on 13 October 2025.](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide)

<img src="../figures/glass-participation.svg" alt="Countries reporting to WHO GLASS increased from 25 in 2016 to 104 in 2023. Both bars start at zero.">

[Download the two counts as CSV](../data/glass-participation.csv) · [Open the chart as SVG](../figures/glass-participation.svg)

## Read the change

| Question | Math | Meaning |
| --- | ---: | --- |
| How many more countries reported? | 104 − 25 = 79 | The later count was higher by 79 countries. |
| How large was the later count relative to the earlier one? | 104 ÷ 25 = 4.16 | The 2023 count was 4.16 times the 2016 count. |

The increase of 79 is a **net change**. Some countries in the 2016 count could be absent from the 2023 count. A country that appears in 2023 could have started reporting years earlier.

## Who reported in both years?

WHO’s [2025 report overview](https://www.who.int/publications/i/item/9789240116337) gives another count. It describes **110 countries** that reported during 2016–2023. This period total covers eight years. Adding the annual totals would count repeat contributors more than once.

For this exercise, assume both annual counts use the same definition of a reporting country as the period total. Of those 110 countries, 104 reported in 2023. That leaves six outside the 2023 group. At most six of the 25 countries from 2016 could be among them. Under this assumption, **19 to 25 countries** could have reported in both years.

<div id="reporting-overlap" data-earlier="25" data-later="104" data-period="110"></div>

<script src="../scripts/overlap.js" defer></script>

Suppose 22 countries reported in both years. Three would appear in 2016 alone and 82 in 2023 alone when comparing the two endpoints. The other three would have reported only during 2017–2022. The net change would still be 82 − 3 = 79.

These are possible group sizes. To identify the countries in each group, we would need matching country lists. To check for continuous reporting or a first submission, we would also need each country’s reporting history.

## Before comparing resistance

In the same release, [WHO reported that 48% of countries supplied no GLASS data in 2023](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide). That percentage is a separate observation from WHO. The two counts in the chart do not supply its denominator.

A resistance proportion needs different information. WHO’s [surveillance report summary](https://www.who.int/publications/i/item/B09585) describes the infections and combinations of pathogens and antibiotics it examined. For a given infection and antibiotic, check which specimens and reporting sites contributed results, how resistance was defined and how many results were tested. A change in who contributed can change the pooled proportion. The participation chart alone cannot tell us whether resistance increased or decreased.

## Check the source

1. Find the paragraph about country participation in the [WHO release](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide).
2. Compare each year and country count with the [two-row CSV](../data/glass-participation.csv).
3. Consult WHO’s [Global antibiotic resistance surveillance report 2025](https://www.who.int/publications/i/item/9789240116337) for the scope of the surveillance data. Keep the reporting period separate from the publication year.

[How the chart was made](https://github.com/TheThunda01/beyond-the-bug/blob/main/data/README.md) · [View the figure script](https://github.com/TheThunda01/beyond-the-bug/blob/main/scripts/participation_figure.py)

[Continue to chapter 2 · Can the direction change?](comparison.md)
