"""Offline tests for the chapter 2 study. No external packages or network."""

import copy
import json
import unittest
from fractions import Fraction
from statistics import mean

from scripts import panel_figure
from scripts import reporting_panel as panel


def entry(value=0):
    return {
        "IndicatorCode": "AMR_INFECT_MRSA",
        "SpatialDimType": "COUNTRY",
        "SpatialDim": "AAA",
        "TimeDimType": "YEAR",
        "TimeDim": 2016,
        "Dim1": None,
        "Dim2": None,
        "Dim3": None,
        "DataSourceDim": None,
        "Value": "display only",
        "NumericValue": value,
    }


def package(records, **kw):
    return json.dumps({"value": records, **kw}).encode("utf-8")


def fixture():
    return [dict(entry(), TimeDim=y) for y in panel.YEARS]


def example():
    # Synthetic percentages for arithmetic tests only.
    data = {y: {"AAA": 10, "BBB": 30} for y in panel.YEARS}
    data[2016]["CCC"] = 8
    data[2017].update(AAA=8, BBB=26, CCC=8, DDD=90)
    second = {y: {"AAA": 50, "BBB": 20} for y in panel.YEARS}
    return {"MRSA": data, "ECOLI": second}


class InputTests(unittest.TestCase):
    def test_keeps_zeroes_and_numeric_precision(self):
        rows = fixture()
        rows[0]["NumericValue"] = 1.25
        parsed = panel.annual(package(rows), "MRSA")
        self.assertEqual(parsed[2016]["AAA"], Fraction(5, 4))
        self.assertEqual(parsed[2024]["AAA"], 0)
        other = panel.annual(package(list(reversed(rows))), "MRSA")
        self.assertEqual(panel.fingerprint(parsed), panel.fingerprint(other))
        other[2024]["AAA"] = 1
        self.assertNotEqual(panel.fingerprint(parsed), panel.fingerprint(other))

    def test_rejects_ambiguous_rows(self):
        for change in (
            {"TimeDim": 2000},
            {"SpatialDimType": "REGION"},
            {"SpatialDim": "123"},
            {"Dim1": "SUBSET"},
            {"NumericValue": -1},
            {"NumericValue": 101},
            {"NumericValue": None},
            {"NumericValue": True},
            {"NumericValue": "0"},
            {"IndicatorCode": "AMR_INFECT_ECOLI"},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                panel.annual(package([dict(entry(), **change), *fixture()[1:]]), "MRSA")

    def test_no_duplicate_strata_missing_years_or_truncation(self):
        for raw in (
            package(fixture() + [entry()]),
            package(fixture()[:-1]),
            package(fixture(), **{"@odata.nextLink": "next"}),
        ):
            with self.assertRaises(ValueError):
                panel.annual(raw, "MRSA")


class StudyTests(unittest.TestCase):
    def test_new_contributor_can_change_sign(self):
        r = panel.comparison(example(), "MRSA", 2016, 2017)
        self.assertEqual(
            [r[k] for k in ("n_a", "n_b", "n_paired", "n_joint", "n_continuous")],
            [3, 4, 3, 2, 2],
        )
        self.assertEqual(r["available_change"], 17)
        self.assertEqual(r["paired_change"], -2)
        self.assertEqual(r["joint_change"], -3)
        self.assertEqual(r["difference_of_changes"], 19)
        self.assertEqual(r["opposite_means"], 1)
        self.assertEqual((r["n_down"], r["n_tied"], r["n_up"]), (2, 1, 0))
        self.assertEqual((r["omitted_min"], r["omitted_max"]), (-3, -1))

    def test_median_of_changes_differs_from_change_of_medians(self):
        d = example()
        d["MRSA"][2017].update(AAA=25, BBB=10, CCC=8)
        r = panel.comparison(d, "MRSA", 2016, 2017)
        self.assertEqual(r["paired_medians_change"], 0)
        self.assertEqual(r["median_paired_change"], 0)
        d["MRSA"][2017]["CCC"] = 9
        r = panel.comparison(d, "MRSA", 2016, 2017)
        self.assertEqual(r["paired_medians_change"], 0)
        self.assertEqual(r["median_paired_change"], 1)

    def test_omissions_agree_with_refitting_means(self):
        data = example()
        shifts = [-2, -4, 0]
        estimates = [mean(shifts[:i] + shifts[i + 1 :]) for i in range(3)]
        r = panel.comparison(data, "MRSA", 2016, 2017)
        self.assertEqual(
            (min(estimates), max(estimates)), (r["omitted_min"], r["omitted_max"])
        )

    def test_no_joint_contributors_is_an_error(self):
        data = copy.deepcopy(example())
        data["ECOLI"][2016] = {"ZZZ": 86}
        with self.assertRaises(ValueError):
            panel.comparison(data, "MRSA", 2016, 2017)

    def test_rounding_is_not_used_for_direction(self):
        value = Fraction(1, 10_000_000)
        self.assertEqual(panel.six(-value), "0.000000")
        self.assertEqual(panel.opposite(value, -value), 1)
        self.assertEqual(panel.opposite(0, value), 0)

    def test_endpoint_figure_is_current(self):
        expected = panel_figure.draw(panel.RESULTS.read_bytes())
        self.assertEqual(expected, panel_figure.FILE.read_text(encoding="utf-8"))
        self.assertIn("−0.469", expected)
        self.assertIn("+15.349", expected)

    def test_published_results(self):
        supplied = panel.RESULTS.read_bytes()
        self.assertEqual(
            panel.sha(supplied), json.loads(panel.SOURCES.read_text())["results_sha256"]
        )
        rows = panel.check_rows(supplied)
        self.assertEqual(len(rows), 72)
        for k, expected in zip(panel.INDICATORS, [(7, 8, 2, 4), (13, 12, 5, 18)]):
            subset = [x for x in rows if x["indicator"] == k]
            reversed_rows = [r for r in subset if int(r["opposite_means"])]
            self.assertEqual(len(reversed_rows), expected[0])
            self.assertEqual(
                sum(int(r["opposite_medians"]) for r in subset), expected[1]
            )
            self.assertEqual(
                sum(float(r["omitted_max"]) < 0 for r in reversed_rows), expected[2]
            )
            endpoints = next(
                r for r in subset if (r["year_a"], r["year_b"]) == ("2016", "2024")
            )
            self.assertEqual(
                (endpoints["n_paired"], endpoints["n_joint"]), ("18", "16")
            )
            self.assertEqual(int(endpoints["omitted_up"]), expected[3])

    def test_missing_or_tampered_result_rejected(self):
        raw = panel.RESULTS.read_bytes()
        for damaged in (
            raw.rsplit(b"\n", 2)[0],
            raw.replace(b"15.176546", b"14.176546", 1),
        ):
            with self.assertRaises(ValueError):
                panel.check_rows(damaged)
