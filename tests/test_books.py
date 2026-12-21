"""Recalculate the worked examples from the public inputs, independently of the diagrams."""
from __future__ import annotations

import csv
import itertools
import re
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from fractions import Fraction
from pathlib import Path

from scripts import book_figures

BOOKS = Path(__file__).resolve().parents[1] / "books"


def rows(volume, table):
    with (BOOKS / volume / "data" / (table + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def chapter(volume, name):
    return (BOOKS / volume / (name + ".qmd")).read_text(encoding="utf-8")


def printed_rows(volume, name):
    return [[s.strip() for s in line.strip("|").split("|")]
            for line in chapter(volume, name).splitlines() if line.startswith("| ")][2:]


class SelectionAndLinkage(unittest.TestCase):
    def test_manifest_and_two_summaries(self):
        records = rows("ape", "investigations")
        self.assertEqual(len({r["record"] for r in records}), 8)
        self.assertEqual(len(records), 8)
        selected = [r for r in records if r["lab_link"] == "yes"]
        self.assertEqual(len(selected), 4)
        self.assertEqual({r["person"] for r in records}, set("ABCD"))
        self.assertEqual({r["person"] for r in selected}, set("ABC"))
        self.assertEqual(printed_rows("ape", "selection"),
                         [list(r.values())[:-1] + [r["lab_link"].title()] for r in records])

        expected = {"collected_day": "R01 R03 R04 R05 R07 R08",
                    "reported_day": "R02 R03 R04 R06 R07 R08"}
        for field, ids in expected.items():
            # Sorting then taking the first row per key gives an independent check
            # of the minimum-with-tiebreak used in the figure.
            for candidates in (records, records[::-1]):
                winners = {}
                for r in sorted(candidates, key=lambda r: (int(r[field]), r["record"])):
                    winners.setdefault((r["person"], r["month"]), r)
                summary = [winners[k] for k in sorted(winners)]
                self.assertEqual([r["record"] for r in summary], ids.split())
                self.assertEqual(sum(r in selected for r in summary), 3)
                self.assertEqual(book_figures.choices(candidates, field), ids.split())
                self.assertIn(", ".join(ids.split()[:-1]) + ", and R08", chapter("ape", "selection"))
        a, b = (set(val.split()) for val in expected.values())
        self.assertEqual(a ^ b, {"R01", "R02", "R05", "R06"})

    def test_observation_ownership(self):
        results = rows("ape", "results")
        isolates = {(r["person"], r["isolate"]) for r in results}
        self.assertEqual(isolates, {("X", "A"), ("X", "B")})
        true_links = {(r["isolate"], r["observation"]) for r in results}
        self.assertEqual(true_links, {("A", "A1"), ("A", "A2"), ("B", "B1"), ("B", "B2")})
        joined = [(i, r["observation"]) for p, i in isolates for r in results if p == r["person"]]
        self.assertEqual((len(joined), len(set(joined) - true_links)), (8, 4))
        self.assertEqual({i for i, obs in joined}, {i for i, obs in true_links})

    def test_denominators_after_filtering(self):
        by_id = {r["isolate"]: r for r in rows("ape", "targets")}
        self.assertEqual(set(by_id), set("123456"))
        self.assertEqual([r["status"] for r in by_id.values()],
                         ["interpretable"] * 4 + ["not_performed", "pending"])
        for field in ("KPC", "NDM"):
            for ids, expected in [("123456", (3, 4)), ("34", (1, 2)), ("56", (0, 0))]:
                results = [by_id[i][field] for i in ids]
                assessed = [v for v in results if v in ("detected", "not_detected")]
                self.assertEqual((assessed.count("detected"), len(assessed)), expected)
                # For the empty denominator there is no detection percentage.
                ratio = Fraction(expected[0], len(assessed)) if assessed else None
                self.assertEqual(ratio, {"123456": Fraction(3, 4), "34": Fraction(1, 2),
                                         "56": None}[ids])
        self.assertEqual([k for k, r in by_id.items() if r["KPC"] == r["NDM"] == "detected"],
                         ["1", "2"])
        self.assertIn("150%", chapter("ape", "visualization"))


class HospitalCase(unittest.TestCase):
    def setUp(self):
        self.isolates = {r["isolate_id"]: r for r in rows("ile", "isolates")}

    def test_inventory_and_attempts(self):
        data = rows("ile", "isolates")
        self.assertEqual((len(data), len(self.isolates)), (7, 7))
        hospital = [r for r in data if r["source_type"] == "human"]
        self.assertEqual(Counter(r["source_id"] for r in hospital),
                         {"P01": 2, "P02": 1, "P03": 1, "P04": 1, "P05": 1})
        self.assertEqual(self.isolates["ENV01"]["source_id"], "Device D")
        self.assertEqual(self.isolates["E01"]["organism"], "Escherichia coli")
        self.assertEqual(self.isolates["K05"]["source_id"], "P01")
        attempts = rows("ile", "analyses")
        self.assertTrue(all(r["synthetic"] == "True" for r in data + attempts + rows("ile", "stays")))
        self.assertEqual(len(attempts), 8)
        self.assertEqual(len({r["analysis_id"] for r in attempts}), 8)
        passed = [r["isolate_id"] for r in attempts if r["status"] == "accepted"]
        self.assertCountEqual(passed, list(self.isolates))
        self.assertEqual([(r["analysis_id"], r["status"]) for r in attempts if r["isolate_id"] == "K03"],
                         [("AN03", "failed_for_comparison"), ("AN04", "accepted")])
        self.assertEqual([row[:4] for row in printed_rows("ile", "case")],
                         [[i, r["source_id"] + ", " + r["collection_purpose"],
                           r["collection_day"], r["location"]] for i, r in self.isolates.items()])

    def test_stays_and_collection_dates(self):
        spans = {(r["source_id"], r["location"]): set(range(int(r["start_day"]), int(r["end_day"])))
                 for r in rows("ile", "stays")}
        self.assertEqual(len(spans), 6)
        for r in self.isolates.values():
            key = r["source_id"], r["location"]
            if r["source_type"] == "human":
                self.assertIn(int(r["collection_day"]), spans[key])
            else:
                self.assertFalse(any(k[0] == key[0] for k in spans))
        overlaps = {(a, b, u): spans[a, u] & spans[b, v]
                    for (a, u), (b, v) in itertools.combinations(sorted(spans), 2)
                    if u == v and spans[a, u] & spans[b, v]}
        self.assertEqual(overlaps, {("P01", "P02", "Unit A"): {4},
                                    ("P01", "P03", "Unit B"): set(range(8, 15)),
                                    ("P02", "P04", "Unit A"): set(range(7, 11))})
        self.assertFalse(spans["P01", "Unit A"] & spans["P01", "Unit B"])
        days = {k: int(r["collection_day"]) for k, r in self.isolates.items()}
        self.assertEqual(days["ENV01"] - days["K02"], 6)

    def test_pairwise_comparison(self):
        data = rows("ile", "distances")
        self.assertEqual(printed_rows("ile", "relationships"), [list(r.values()) for r in data])
        matrix = {r["isolate_id"]: {k: int(v) for k, v in r.items() if k != "isolate_id"}
                  for r in data}
        self.assertEqual(set(matrix), set(self.isolates) - {"K05", "E01"})
        self.assertEqual(len(matrix), 5)
        for a in matrix:
            self.assertEqual(set(matrix[a]), set(matrix))
            self.assertEqual(matrix[a][a], 0)
            for b in matrix:
                self.assertEqual(matrix[a][b], matrix[b][a])
        close = sorted(set(matrix) - {"K04"})
        self.assertEqual(sorted(matrix[a][b] for a, b in itertools.combinations(close, 2)),
                         [0, 1, 1, 1, 1, 2])
        self.assertEqual(matrix["ENV01"]["K02"], 0)
        self.assertEqual(sorted(matrix[a]["K04"] for a in close), [24, 25, 25, 26])

    def test_separate_network_and_counting_examples(self):
        distances = {(r["first"], r["second"]): int(r["differences"]) for r in rows("ile", "network")}
        self.assertEqual(distances, {("A", "B"): 2, ("A", "C"): 4, ("B", "C"): 2})
        self.assertEqual({pair for pair, d in distances.items() if d <= 2}, {("A", "B"), ("B", "C")})
        self.assertEqual((5 / 100, 12 / 400), (0.05, 0.03))
        self.assertIn("5% to 3%", chapter("ile", "response"))


class PublishedEvidence(unittest.TestCase):
    def test_burden_and_forecast(self):
        # GBD 2021 Antimicrobial Resistance Collaborators (2024), Findings.
        data = rows("ile", "mortality")
        self.assertEqual({r["doi"] for r in data}, {"10.1016/S0140-6736(24)01867-1"})
        self.assertEqual([tuple(r.values())[:-1] for r in data], [
            ("2021", "attributable", "historical estimate", "1.14", "1.00", "1.28"),
            ("2021", "associated", "historical estimate", "4.71", "4.23", "5.19"),
            ("2050", "attributable", "reference scenario", "1.91", "1.56", "2.26")])
        self.assertIn(data[0]["doi"], chapter("ile", "references"))
        for r in data:
            for label in (r["millions"], r["lower_95_ui"] + "–" + r["upper_95_ui"]):
                self.assertIn(label, chapter("ile", "resistance"))
                self.assertIn(label, book_figures.mortality())

    def test_reported_denominators(self):
        text = chapter("ile", "evaluation")
        for n, total, reported in [(476, 3921, 12.1), (292, 476, 61.3), (644, 4498, 14.3), (357, 5657, 6.3)]:
            self.assertEqual(round(n * 100 / total, 1), reported)
            for value in (f"{n:,}", f"{total:,}", f"{reported}%"):
                self.assertIn(value, text)
        self.assertNotEqual(round(644 * 100 / 5199, 1), 14.3)
        self.assertIn("5,199", text)

    def test_references_and_exhibits(self):
        for volume, count, tables in (("ape", 39, 6), ("ile", 65, 4)):
            folder = BOOKS / volume
            names = re.findall(r"^    - ([a-z]+)\.qmd$", (folder / "_quarto.yml").read_text(encoding="utf-8"), re.M)
            self.assertCountEqual(names, [p.stem for p in folder.glob("*.qmd")])
            body = "\n".join(chapter(volume, name) for name in names[:-1])
            refs = chapter(volume, "references")
            ids = re.findall(r"\{#(bib-[\w-]+) \.book-entry\}", refs)
            self.assertEqual(len(set(ids)), count)
            self.assertEqual(len(ids), count)
            self.assertEqual(set(ids), set(re.findall(r"\(references\.qmd#(bib-[\w-]+)\)", body)))
            for label, url in re.findall(r"\[doi:([^]]+)\]\(https://doi.org/(.+?)\)(?= ·|$)", refs, re.M):
                self.assertEqual(label, url)
            for kind, n in (("Table", tables), ("Figure", 3)):
                self.assertEqual(re.findall(r"^\*\*" + kind + r" (\d+)\.", body, re.M),
                                 [str(i) for i in range(1, n + 1)])
            self.assertEqual(body.count("*Note.*"), tables + 3)
            self.assertEqual(len(re.findall(r'fig-alt="[^"]{40,}"', body)), 3)

    def test_shared_publications_have_one_citation(self):
        entries = {}
        for volume in ("ape", "ile"):
            references = chapter(volume, "references")
            for line in references.splitlines():
                if "[doi:" not in line:
                    continue
                doi = re.search(r"\[doi:([^]]+)\]", line)[1]
                self.assertIn(f"(https://doi.org/{doi})", line)
                self.assertEqual(entries.setdefault(doi.lower(), line), line)
        self.assertEqual(len(entries), 56)

    def test_figures_match_source_data(self):
        for volume, builders in book_figures.FIGURES.items():
            for make in builders:
                with self.subTest(figure=make.__name__):
                    saved = (BOOKS / volume / "figures" / (make.__name__ + ".svg")).read_bytes()
                    self.assertEqual(saved, make().encode("utf-8"))
                    svg = ET.fromstring(saved)
                    for tag in ("title", "desc"):
                        self.assertTrue(svg.find("{http://www.w3.org/2000/svg}" + tag).text)


if __name__ == "__main__":
    unittest.main()
