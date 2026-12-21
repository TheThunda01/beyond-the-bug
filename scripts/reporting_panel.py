"""Compare WHO country/territory percentages on changing and matched sets.

Default: check published summaries without network access. Recompute with
--download or --directory DIR (MRSA.json, ECOLI.json and gapi.json).
"""

import argparse
import csv
import hashlib
import io
import itertools
import json
import re
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import median
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "studies/reporting-panel"
RESULTS = ROOT / "data/reporter-comparison.csv"
SOURCES = STUDY / "sources.json"
CREDITS = STUDY / "contributors.md"
YEARS = tuple(range(2016, 2025))
PAIRS = tuple(itertools.combinations(YEARS, 2))
INDICATORS = ("MRSA", "ECOLI")
GROUPS = ("available", "paired", "joint", "continuous")
BASE = "https://ghoapi.azureedge.net/api/"
URLS = {
    "MRSA": BASE + "AMR_INFECT_MRSA",
    "ECOLI": BASE + "AMR_INFECT_ECOLI",
    "gapi": BASE + "DIMENSION/COUNTRY/DimensionValues",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_export(raw):
    obj = json.loads(raw, parse_float=Decimal)
    if not isinstance(obj, dict) or "@odata.nextLink" in obj or not obj.get("value"):
        raise ValueError("Expected one complete OData response")
    return obj["value"]


def annual(raw, series):
    """Require one unstratified percentage per code and year. Retain zero."""
    data = {y: {} for y in YEARS}
    for r in read_export(raw):
        code, year = r["SpatialDim"], r["TimeDim"]
        if (
            r["IndicatorCode"] != "AMR_INFECT_" + series
            or r["SpatialDimType"] != "COUNTRY"
            or r["TimeDimType"] != "YEAR"
            or type(year) is not int
            or year not in data
            or not isinstance(code, str)
            or not re.fullmatch("[A-Z]{3}", code)
            or any(r[k] is not None for k in ("Dim1", "Dim2", "Dim3", "DataSourceDim"))
            or code in data[year]
        ):
            raise ValueError(
                f"Unexpected or duplicate observation for {series} {code} {year}"
            )
        value = r["NumericValue"]
        if type(value) not in (Decimal, int) or not 0 <= value <= 100:
            raise ValueError("Expected a percentage from 0 to 100")
        data[year][code] = Fraction(value)
    if not all(data.values()):
        raise ValueError("At least one year has no values")
    return data


def fingerprint(data):
    lines = [
        f"{year}\t{code}\t{value.numerator}/{value.denominator}\n"
        for year in YEARS
        for code, value in sorted(data[year].items())
    ]
    return sha("".join(lines).encode("ascii"))


def mean(values):
    values = list(values)
    if not values:
        raise ValueError("No observations in group")
    return sum(values, Fraction(0)) / len(values)


def opposite(a, b):
    return int(a * b < 0)


def comparison(data, series, earlier, later):
    """Each code contributes once. All arithmetic precedes display rounding."""
    annual_data = data[series]
    a, b = annual_data[earlier], annual_data[later]
    paired = set(a) & set(b)
    continuous = set.intersection(*(set(group) for group in annual_data.values()))
    joint = set.intersection(
        *(set(d[y]) for d in data.values() for y in (earlier, later))
    )
    if len(paired) < 2 or not joint or not continuous:
        raise ValueError("Insufficient records for sensitivity comparisons")
    result = {
        "indicator": series,
        "year_a": earlier,
        "year_b": later,
        "n_a": len(a),
        "n_b": len(b),
        "n_paired": len(paired),
        "n_joint": len(joint),
        "n_continuous": len(continuous),
    }
    for label, group_a, group_b in (
        ("available", a, b),
        ("paired", paired, paired),
        ("joint", joint, joint),
        ("continuous", continuous, continuous),
    ):
        ma = mean(a[c] for c in group_a)
        mb = mean(b[c] for c in group_b)
        result[label + "_a"] = ma
        result[label + "_b"] = mb
        result[label + "_change"] = mb - ma

    full = result["available_change"]
    same = result["paired_change"]
    shifts = [b[c] - a[c] for c in sorted(paired)]
    if mean(shifts) != same:
        raise ArithmeticError("Paired mean identity failed")
    earlier_offset = result["available_a"] - result["paired_a"]
    later_offset = result["available_b"] - result["paired_b"]
    if full - same != later_offset - earlier_offset:
        raise ArithmeticError("Endpoint decomposition failed")
    leave_one_out = [(sum(shifts) - v) / (len(shifts) - 1) for v in shifts]
    med_available = median(b.values()) - median(a.values())
    med_paired = median([b[c] for c in paired]) - median([a[c] for c in paired])
    result.update(
        difference_of_changes=full - same,
        opposite_means=opposite(full, same),
        available_medians_change=med_available,
        paired_medians_change=med_paired,
        opposite_medians=opposite(med_available, med_paired),
        median_paired_change=median(shifts),
        n_up=sum(v > 0 for v in shifts),
        n_down=sum(v < 0 for v in shifts),
        n_tied=shifts.count(0),
        omitted_min=min(leave_one_out),
        omitted_max=max(leave_one_out),
        omitted_up=sum(v > 0 for v in leave_one_out),
        omitted_down=sum(v < 0 for v in leave_one_out),
    )
    return result


def six(value):
    """Round exact fractions to six decimals, ties to even."""
    if isinstance(value, Fraction):
        n = round(value * 1_000_000)
        sign = "-" if n < 0 else ""
        return f"{sign}{abs(n) // 1_000_000}.{abs(n) % 1_000_000:06d}"
    return value


def render(data):
    rows = [comparison(data, series, a, b) for series in INDICATORS for a, b in PAIRS]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: six(v) for k, v in row.items()})
    return stream.getvalue().encode("ascii")


def contributor_list(raw, data):
    codes = {
        code
        for d in data.values()
        for annual_values in d.values()
        for code in annual_values
    }
    titles = {}
    for r in read_export(raw):
        if r["Code"] in codes:
            if r["Code"] in titles or r["Dimension"] != "COUNTRY" or not r["Title"]:
                raise ValueError("Invalid contributor lookup")
            titles[r["Code"]] = r["Title"]
    if titles.keys() != codes:
        raise ValueError("Missing country or territory title")
    return "\n".join(
        f"- {titles[code]} ({code})" for code in sorted(codes, key=lambda c: titles[c])
    )


def verified_sources(raw, source):
    data = {k: annual(raw[k], k) for k in INDICATORS}
    for k in INDICATORS:
        if fingerprint(data[k]) != source["exports"][k]["values_sha256"]:
            raise ValueError(
                f"{k} changed. Retain the published comparison and review the source."
            )
    if contributor_list(raw["gapi"], data) not in CREDITS.read_text(encoding="utf-8"):
        raise ValueError("Review country and territory acknowledgements")
    return data


def check_rows(raw):
    """Reconcile published counts, changes and classification without the API."""
    rows = list(csv.DictReader(io.StringIO(raw.decode("ascii")), strict=True))
    keys = [(r["indicator"], int(r["year_a"]), int(r["year_b"])) for r in rows]
    if keys != [(s, a, b) for s in INDICATORS for a, b in PAIRS]:
        raise ValueError("Expected the 72 ordered indicator and year selections")
    for r in rows:
        if None in r or None in r.values():
            raise ValueError("Malformed row")
        n = int(r["n_paired"])
        if not (
            0 < int(r["n_joint"]) <= n <= min(int(r["n_a"]), int(r["n_b"]))
            and 0 < int(r["n_continuous"]) <= n
            and sum(int(r[k]) for k in ("n_up", "n_down", "n_tied")) == n
            and int(r["omitted_up"]) + int(r["omitted_down"]) <= n
        ):
            raise ValueError("Inconsistent coverage or direction counts")
        for group in GROUPS:
            a, b, change = (Decimal(r[group + "_" + k]) for k in ("a", "b", "change"))
            if not (
                0 <= a <= 100
                and 0 <= b <= 100
                and abs(b - a - change) <= Decimal("0.000001")
            ):
                raise ValueError("Inconsistent means")
        delta = Decimal(r["available_change"]) - Decimal(r["paired_change"])
        if abs(delta - Decimal(r["difference_of_changes"])) > Decimal("0.000001"):
            raise ValueError("Inconsistent difference of changes")
        for rule, field in (("means", "change"), ("medians", "medians_change")):
            flag = opposite(
                Decimal(r["available_" + field]), Decimal(r["paired_" + field])
            )
            if int(r["opposite_" + rule]) != flag:
                raise ValueError("Inconsistent change classification")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--download", action="store_true")
    source.add_argument("--directory", type=Path)
    parser.add_argument(
        "--site", action="store_true", help="Generate a local copy for the chapter"
    )
    args = parser.parse_args()
    expected = json.loads(SOURCES.read_text(encoding="utf-8"))
    saved = RESULTS.read_bytes()
    if sha(saved) != expected["results_sha256"]:
        raise ValueError("Published CSV fingerprint changed")
    rows = check_rows(saved)
    if args.download or args.directory:
        raw = {}
        for name, url in URLS.items():
            if args.directory:
                raw[name] = (args.directory / (name + ".json")).read_bytes()
            else:
                with urlopen(url, timeout=120) as response:
                    raw[name] = response.read()
        data = verified_sources(raw, expected)
        if render(data) != saved:
            raise ValueError("Recomputed comparisons differ from the published results")
        print("Both complete WHO series reproduced all 72 comparisons.")
    if args.site:
        # Data travel with the book. No server, external script or API call at reading time.
        payload = json.dumps(rows, ensure_ascii=True, separators=(",", ":"))
        (ROOT / "scripts/panel-data.js").write_text(
            "window.reporterComparisons = " + payload + ";\n", encoding="utf-8"
        )
    print(f"Verified {len(rows)} comparisons and the CSV fingerprint.")


if __name__ == "__main__":
    main()
