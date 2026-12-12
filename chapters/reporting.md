# Who contributed to the count?

The World Health Organization (WHO) counted **25 reporting countries in 2016** and **104 in 2023** in its Global Antimicrobial Resistance and Use Surveillance System (GLASS). Both numbers describe participation. Neither tells us how many infections were resistant to an antibiotic. [WHO published the comparison on 13 October 2025.](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide)

<img src="../figures/glass-participation.svg" alt="Countries reporting to WHO GLASS increased from 25 in 2016 to 104 in 2023. Both bars start at zero.">

[Download the two counts as CSV](../data/glass-participation.csv) · [Open the chart as SVG](../figures/glass-participation.svg)

## Read the change

| Question | Math | Meaning |
| --- | ---: | --- |
| How many more countries reported? | 104 − 25 = 79 | The later count was higher by 79 countries. |
| How large was the later count relative to the earlier one? | 104 ÷ 25 = 4.16 | The 2023 count was 4.16 times the 2016 count. |

The increase of 79 is a **net change**. To count countries that began reporting between those years, we would need the membership lists. Some countries in the first list could be absent from the second. The two totals also leave the intervening years open.

## Before comparing resistance

In the same release, [WHO reported that 48% of countries supplied no GLASS data in 2023](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide). That percentage is a separate observation from WHO. The two counts in the chart do not supply its denominator.

A resistance proportion needs different information. For a given infection and antibiotic, check which specimens and reporting sites contributed results, how resistance was defined and how many results were tested. A change in who contributed can change the pooled proportion. The participation chart alone cannot tell us whether resistance increased or decreased.

## Check the source

1. Find the paragraph about country participation in the [WHO release](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide).
2. Compare each year and country count with the [two-row CSV](../data/glass-participation.csv).
3. Consult WHO’s [Global antibiotic resistance surveillance report 2025](https://www.who.int/publications/b/81385) for the scope of the surveillance data. Keep the reporting period separate from the publication year.

[How the chart was made](https://github.com/TheThunda01/beyond-the-bug/blob/main/data/README.md) · [View the figure script](https://github.com/TheThunda01/beyond-the-bug/blob/main/scripts/participation_figure.py)
