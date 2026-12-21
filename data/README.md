# Source of the example

`glass-participation.csv` transcribes two country counts from WHO’s description of GLASS participation. The unit is a country reporting to GLASS in the specified year. The source gives the endpoints of the comparison. No intermediate observations are supplied here.

WHO published the values on 13 October 2025. See the paragraph beginning “Country participation in GLASS” in the [WHO release](https://www.who.int/news/item/13-10-2025-who-warns-of-widespread-resistance-to-common-antibiotics-worldwide). For WHO publication reuse terms, see [WHO copyright and licensing](https://www.who.int/about/policies/publishing/copyright).

The [2025 surveillance report](https://www.who.int/publications/i/item/9789240116337) also gives the 2023 count. The net difference (104 − 25 = 79) and the ratio (104 ÷ 25 = 4.16) are calculations from the two CSV rows. The 48% nonreporting figure comes directly from the release and cannot be recovered from the two rows alone.

## How to check the overlap exercise

WHO’s [report overview](https://www.who.int/publications/i/item/9789240116337) gives a period total of 110 reporting countries for 2016–2023. The [summary](https://www.who.int/publications/i/item/B09585) gives the same figure. This aggregate has a different time span from the two annual observations and stays out of the chart CSV.

The exercise assumes that the annual groups are subsets of those 110 countries and that all three counts use the same reporting definition. Let **b** be the number in both endpoint years. Then 25 − b appear only at the earlier endpoint, 104 − b only at the later endpoint, and 110 − (25 + 104 − b) at neither endpoint. The last group includes countries that reported exclusively in the intervening years. Requiring all counts to be nonnegative gives 19 ≤ b ≤ 25. The two endpoint groups can include countries that also reported in the intervening years.

The [interactive example](../scripts/overlap.js) starts at b = 22 for illustration. WHO did not supply a value of b in the two linked overviews.

The book’s figure is drawn from the transcribed values using the Python standard library. No WHO artwork or manuscript text is reproduced.
