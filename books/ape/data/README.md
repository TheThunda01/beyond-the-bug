# APE teaching data

Brandon Huynh · *Beyond the Bug* · [Read the public guide](https://thethunda01.github.io/beyond-the-bug/ape/)

These three exercises are synthetic and independent. A letter or number reused in one of the other files identifies a different teaching example. The files contain no observations from a surveillance program.

## Selecting a record

[Eight investigations](investigations.csv) · [Chapter 3](https://thethunda01.github.io/beyond-the-bug/ape/selection.html)

Each row has a unique `record`. Group by `person` and relative `month`. Both day values are positions within that month. Compare the record with the smallest `collected_day` against the one with the smallest `reported_day`. Break ties using the alphabetically first record ID.

A `lab_link` value of `yes` means that a laboratory counterpart exists in the example. It makes no claim about the content of a test. Compare the linked investigations (4/8), the people with at least one link (3/4), and the selected records with links (3/6 under each rule). Check groups A in month 1 and B in month 2 to see why equal totals can hide different records.

## Matching observations

[Four observations](results.csv) · [Chapter 4](https://thethunda01.github.io/beyond-the-bug/ape/observations.html)

Each `observation` belongs to a known `isolate`. Create a list of distinct person–isolate pairs and join the observations to it. Matching on isolate returns the four intended pairs. Matching on `person` alone creates eight pairs. Compare with the original assignments to identify the four errors.

## Choosing a denominator

[Six isolates](targets.csv) · [Chapter 6](https://thethunda01.github.io/beyond-the-bug/ape/visualization.html)

Each row represents one `isolate`. Classify KPC and NDM separately. A target result of `detected` or `not_detected` counts toward that target’s denominator. The empty cells have a recorded reason in `status`, either `not_performed` or `pending`.

Each target is detected in 3 of the 4 assessed isolates. Two isolates have both findings. Restricting the example to isolates 5 and 6 leaves zero eligible results and an undefined percentage.

[Figure code](../../../scripts/book_figures.py) · [Independent calculations](../../../tests/test_books.py)
