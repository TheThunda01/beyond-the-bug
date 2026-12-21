# When the reporting group changes

[Open the interactive chapter](https://thethunda01.github.io/beyond-the-bug/chapters/comparison.html#reporting-panel) · [Download the 72 comparisons](../../data/reporter-comparison.csv) · [Analysis script](../../scripts/reporting_panel.py) · [Contributors and sources](contributors.md)

**Question.** How often does the mean reported resistance percentage rise in one comparison and fall in another when we restrict each year to the same reporters?

For MRSA between 2016 and 2024 the mean rose by **15.177 percentage points** across available reporters and fell by **0.469 points** across the 18 matched reporters. The sign of the matched result changes under two sensitivity checks. Restrict the group to those reporting both indicators, or omit certain members one at a time, and the change can be positive.

![Change from 2016 to 2024 under four reporting rules for MRSA and third-generation cephalosporin-resistant E. coli. Exact values are tabulated below.](../../figures/reporter-comparison.svg)

## What this study adds

- [Gagliotti and colleagues (2021)](https://doi.org/10.2807/1560-7917.ES.2021.26.46.2002094) examined a fixed group of laboratories in European bloodstream surveillance from 2005 to 2018. A fixed group of countries can still contain a changing group of laboratories.
- [Sarhan and colleagues (2025)](https://doi.org/10.1016/j.mgmed.2025.100046) found differences in representativeness and completeness across countries in the Eastern Mediterranean Region. Those findings warrant caution about interpretation. They cannot quantify bias in this particular comparison.
- [Değerli and colleagues (2026)](https://doi.org/10.3390/antibiotics15121238) examined WHO GLASS bloodstream resistance over 2018–2023 using an ecological sample of 48 countries or territories and multiple pathogen–antibiotic combinations. Their analysis addresses heterogeneity and persistence with longitudinal models.

These precedents motivate a narrower question for readers of two public WHO series. Can they identify the exact reporting groups behind a change, compare every year pair, and see how the conclusion depends on the group, summary statistic and individual contributors? The exercise supplies a direct calculation for these data. It does not claim that matching reporters is a new method or reproduce a WHO trend estimate.

## Measurement and eligibility

[WHO’s Global Health Observatory](https://www.who.int/data/gho/info/gho-odata-api) supplies percentages by country or territory. The [SDG metadata, sections 4.b–4.f](https://unstats.un.org/sdgs/metadata/files/Metadata-03-0D-02.pdf#page=6), specify distinct denominators. For MRSA, the numerator counts patients with methicillin-resistant *Staphylococcus aureus* and the denominator counts patients whose blood specimens grew *S. aureus*. For the second indicator, the numerator counts patients with *E. coli* resistant to third-generation cephalosporins and the denominator counts patients whose blood specimens grew *E. coli*. Consult the [MRSA](https://www.who.int/data/gho/data/indicators/indicator-details/GHO/sdg-3.d.2-amr-infect-mrsa) and [*E. coli*](https://www.who.int/data/gho/data/indicators/indicator-details/gho/sdg-3.d.2--proportion-of-bloodstream-infections-due-to-selected-antimicrobial-resistant-organisms--median-%28-%29) pages for indicator scope.

This analysis uses the two complete OData responses retrieved 21 December 2026. Each has one unstratified percentage per available reporter and year. A reporter is a WHO `SpatialDim` code with `SpatialDimType` equal to `COUNTRY`. A code may represent a country or territory. We use `TimeDim` and `NumericValue` and retain numerical zeros. An absent record contributes no value. The [source checks](../../scripts/reporting_panel.py) reject duplicated keys, additional strata, nonnumeric values, out-of-range percentages, unexpected years and pagination.

| Series | Reporter-years | Distinct reporters | 2016 | 2024 | Both endpoints | All nine years |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [MRSA](https://ghoapi.azureedge.net/api/AMR_INFECT_MRSA) | 614 | 107 | 19 | 96 | 18 | 15 |
| [Resistant *E. coli*](https://ghoapi.azureedge.net/api/AMR_INFECT_ECOLI) | 617 | 105 | 18 | 96 | 18 | 13 |

The [110 contributors](contributors.md) form the union across both series and all nine years. The number 110 also appears in [chapter 1](../../chapters/reporting.md) for GLASS participation over **2016–2023**. The time spans and inclusion rules differ. Numeric equality cannot establish common membership. Neither series provides the tested patient counts needed to pool these percentages across reporters.

## Method

For each indicator, form all 36 chronological pairs of years from 2016 through 2024. Let A and B be the available sets of reporters in the earlier and later years and M their intersection. Each reporter gets equal weight within its group.

1. **All available.** Compute the mean of percentages in B minus the mean in A. Both the composition and size of the group can change.
2. **Same reporters.** Compute both means over M. Their difference is exactly the mean of individual reporter changes. Report a strict reversal when the product of this difference and the all-available change is negative. Ties do not qualify.
3. **Both indicators.** Require a value for both indicators at both endpoints. This imposes the same membership across the two series in that year pair.
4. **Every year.** Require a value in all nine years for the selected indicator. This rule uses records outside the endpoints, including later records for earlier comparisons. It is a retrospective sensitivity check.
5. **Medians.** Repeat steps 1 and 2 using the difference between the two endpoint medians. Separately take the median of the individual changes on M. The latter preserves each reporter’s pairing.
6. **One omission at a time.** For each member of M, remove its change from the sum and divide by the remaining count. Report the minimum, maximum and counts with an increase or decrease. The range describes influence within the observed group. It carries no confidence level.

An exact identity checks the difference between steps 1 and 2. Subtract the matched mean from the available mean at each endpoint. The later offset minus the earlier offset must equal the available change minus the matched change.

For MRSA, the 2016 offset was −1.354 points and the 2024 offset was +14.291 points. Their difference was +15.645 points. This reconciles the two headline calculations using unrounded data. It does not identify a causal effect of a change in participation.

## Results

### 2016 to 2024

| Group | MRSA reporters | MRSA change | *E. coli* reporters | *E. coli* change |
| --- | ---: | ---: | ---: | ---: |
| All available | 19 → 96 | +15.177 | 18 → 96 | +15.349 |
| Same reporters | 18 | −0.469 | 18 | +2.191 |
| Both indicators | 16 | +0.268 | 16 | +1.032 |
| Every year | 15 | −1.896 | 13 | +1.210 |

Changes are percentage points. Select the [MRSA example](https://thethunda01.github.io/beyond-the-bug/chapters/comparison.html?indicator=MRSA&years=2016-2024#reporting-panel) or the [*E. coli* example](https://thethunda01.github.io/beyond-the-bug/chapters/comparison.html?indicator=ECOLI&years=2016-2024#reporting-panel) for the endpoint means.

| Check on the same 18 reporters within each indicator | MRSA | Resistant *E. coli* |
| --- | ---: | ---: |
| Increase / decrease / tie | 7 / 11 / 0 | 13 / 5 / 0 |
| Change of endpoint medians | +2.480 | +3.055 |
| Median of reporter changes | −0.880 | +1.490 |
| Range of mean changes with one reporter removed | −4.786 to +2.682 | +1.385 to +3.061 |
| Positive means after omission | 4 / 18 | 18 / 18 |

Each indicator has 18 matched reporters, only 16 of which are common to both. The matched MRSA decrease is sensitive to membership. The matched *E. coli* mean increases in every one-reporter omission. These results apply to this year pair and statistic.

### All 36 pairs per indicator

| Comparison against the all-available rule | MRSA | Resistant *E. coli* |
| --- | ---: | ---: |
| Mean, same reporters, opposite direction | 7 / 36 | 13 / 36 |
| Of those reversals, still opposite after every single omission | 2 / 7 | 5 / 13 |
| Endpoint medians, same reporters, opposite direction | 8 / 36 | 12 / 36 |
| Mean, both indicators, opposite direction | 10 / 36 | 17 / 36 |
| Mean, every year, opposite direction | 27 / 36 | 20 / 36 |

For each median comparison the baseline is the difference between **available endpoint medians**. All other rows use the available mean difference. In all 20 original mean reversals the available mean increased and the paired mean decreased. Some changes are small. The [2017–2018 comparison](https://thethunda01.github.io/beyond-the-bug/chapters/comparison.html?indicator=MRSA&years=2017-2018#reporting-panel) reverses for both indicators and retains its direction after each omission within the two matched groups.

## Interpretation and limits

The choice of reporters can change the sign of a descriptive comparison. Requiring longer reporting histories makes the panel more selective. This can be seen in the difference between 96 available reporters in 2024 for each indicator and the 15 and 13 reporters with observations every year.

These comparisons overlap in time and membership. We do not treat 72 pairs as independent observations or estimate a global burden, an individual probability of resistance or a causal effect. Matching the geographic code leaves changes in tested populations, laboratories, diagnostic capacity and sampling unresolved. No patient or site weights are available from these responses. The [WHO surveillance report](https://www.who.int/publications/i/item/9789240116337) describes a broader analysis with its own eligibility rules and methodology.

## Reproduce the study

Run from the [repository root](../../README.md) using Python 3.9 or later. The first two commands are offline. The last fetches the two original WHO data responses and the country code list into memory.

```sh
python3 -m unittest discover -s tests
python3 scripts/reporting_panel.py
python3 scripts/reporting_panel.py --download
```

For a local source snapshot, use `--directory PATH` with files `MRSA.json`, `ECOLI.json` and `gapi.json`. The [source manifest](sources.json) lists URLs and SHA-256 values. The response hashes identify the downloaded bytes. The verification command compares the analytical inputs separately so that differences in row order or unrelated API metadata do not invalidate the calculation.

The canonical input for each indicator is sorted by year and code. Each line contains the year, code and exact percentage as a reduced numerator/denominator, separated by tabs and terminated with LF. Parsing decimals as fractions keeps the arithmetic exact. Classifications use full precision, the CSV uses six decimals with ties rounded to even, and the chapter rounds changes to three places for display.

A changed set of observations stops verification. The repository contains the author’s calculations and source fingerprints. A fingerprint cannot restore a previous API release. If the source changes, the original responses are needed for full recalculation. The offline check verifies the saved summary, algebra, sign flags and chart using [tests](../../tests/test_reporting_panel.py) and the manifest.

### CSV fields

- `indicator`, `year_a`, `year_b` identify the series and earlier and later years.
- `n_a`, `n_b`, `n_paired`, `n_joint`, `n_continuous` count reporters.
- `available`, `paired`, `joint` and `continuous` prefix the four rules. Suffixes `_a` and `_b` give mean percentages. `_change` gives later minus earlier in percentage points.
- `difference_of_changes` is the available change minus the paired change. `opposite_means` and `opposite_medians` are 1 for strict reversals and 0 otherwise.
- `available_medians_change` and `paired_medians_change` compare endpoint medians. `median_paired_change` summarizes individual changes.
- `n_up`, `n_down` and `n_tied` count individual paired directions. `omitted_min`, `omitted_max`, `omitted_up` and `omitted_down` summarize the means after a single omission.

## Attribution and evidence

WHO, Global Health Observatory, SDG 3.d.2 bloodstream infection indicators, 2026. Accessed 21 December 2026. [Dataset titles and contributing countries and territories](contributors.md) · [Terms of use](https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions). Comparisons and graphics by Brandon Huynh. No WHO endorsement is implied.

### Search record

On 21 December 2026 a targeted [PubMed](https://pubmed.ncbi.nlm.nih.gov/) search returned 27 records across 3 queries, or **27 distinct PubMed IDs** after deduplication. All returned titles were screened. Abstracts were read selectively for relevance to antimicrobial resistance surveillance, reporter participation and longitudinal comparisons. The sources discussed above include additional material located by checking references, official documentation and publisher pages. This focused review cannot establish priority or exclude other work on the same question.

<details>
<summary>Queries and returned IDs</summary>

**4 records**

```text
(GLASS[tiab] AND antimicrobial resistance[tiab]) AND (representativeness[tiab] OR surveillance bias[tiab] OR missing data[tiab] OR reporting coverage[tiab])
```

PMIDs 41425906, 30352643, 41189390, 39372841.

**19 records**

```text
("antimicrobial resistance"[tiab] OR "antibiotic resistance"[tiab]) AND (surveillance[tiab] OR GLASS[tiab]) AND ("continuous reporting"[tiab] OR "consistent reporting"[tiab] OR "consistently reporting"[tiab] OR "reporting countries"[tiab] OR "selection bias"[tiab])
```

PMIDs 41015046, 14645353, 33520560, 35290866, 31033041, 36862577, 35575046, 33566383, 34794536, 35544082, 35507535, 25685719, 34894245, 38389102, 23001269, 42220569, 42555404, 42504220, 42150687.

**4 records**

```text
(GLASS[tiab] AND (MRSA[tiab] OR "bloodstream"[tiab]) AND (cross-country[tiab] OR global[tiab] OR international[tiab])) AND (trend*[tiab] OR missing[tiab] OR panel[tiab] OR heterogeneity[tiab])
```

PMIDs 42114525, 38757091, 39766600, 42725358.

</details>
