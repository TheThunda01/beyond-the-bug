"""Draw the six teaching figures from their public inputs, using only Python."""
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "books"
INK, TEAL, RUST = "#142f3c", "#006864", "#953b20"
MUTED, LINE, WASH = "#385562", "#bdced1", "#edf5f3"


def data(name):
    with (ROOT / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class Drawing:
    def __init__(self, height, title, description):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 {height}" '
            f'width="580" height="{height}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(description)}</desc>',
            '<rect width="100%" height="100%" fill="#fff"/>',
            '<g font-family="Arial, Liberation Sans, DejaVu Sans, Libertinus Serif, sans-serif" fill="' + INK + '">',
        ]

    def text(self, x, y, label, size=16, bold=False, color=INK, anchor="start"):
        self.parts.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(label))}</text>'
        )

    def mid(self, x, y, label, size=16, bold=False, color=INK):
        self.text(x, y, label, size, bold, color, "middle")

    def line(self, x1, y1, x2, y2, color=LINE, w=1):
        self.parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"/>'
        )

    def dot(self, x, y, color=TEAL, open_mark=False, r=6):
        fill = "#fff" if open_mark else color
        self.parts.append(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="2"/>'
        )

    def box(self, x, y, w, h, color=WASH):
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def render(self):
        return "\n".join(self.parts + ["</g>", "</svg>", ""])


def choices(rows, column):
    groups = defaultdict(list)
    for row in rows:
        groups[row["person"], row["month"]].append(row)
    return [min(g, key=lambda r: (int(r[column]), r["record"]))["record"]
            for _, g in sorted(groups.items())]


def selection():
    rows = data("ape/data/investigations")
    a, b = (choices(rows, k + "_day") for k in ("collected", "reported"))
    groups = sorted({(r["person"], r["month"]) for r in rows})
    s = Drawing(236, "Two ways to select one record per person and month",
                "Six records under either rule. The choices differ for A in month 1 and B in month 2.")
    s.text(8, 24, "Person / month", 16, True)
    for j, label in enumerate(("First collected", "First reported")):
        s.text(8, 83 + 56*j, label, 16, True)
    for i, ((person, month), one, two) in enumerate(zip(groups, a, b)):
        x = 186 + 65*i
        s.mid(x, 24, f"{person} / {month}", 16, True, MUTED)
        match = one == two
        s.box(x-29, 44, 58, 113, WASH if match else "#faede4")
        for j, code in enumerate((one, two)):
            s.mid(x, 83 + 56*j, code, 18, True, TEAL if match else RUST)
        if not match:
            s.line(x-19, 101, x+19, 101, RUST, 2)
    s.text(8, 188, "6 groups in each summary", 17, True, TEAL)
    s.text(8, 217, "4 identical choices and 2 different choices (A / 1 and B / 2).")
    return s.render()


def join():
    rows = data("ape/data/results")
    s = Drawing(344, "Matching four observations to two isolates",
                "A1 and A2 belong to A. B1 and B2 belong to B. A match on person adds four false pairs.")
    for j, (key, label) in enumerate([("isolate", "Isolate"), ("person", "Person")]):
        y = 24 + 149*j
        s.text(8, y, f"Match on {label.lower()}", 18, True)
        for i, target in enumerate(rows):
            s.mid(256+81*i, y, target["observation"], 17, True)
        for k, sample in enumerate(sorted({r["isolate"] for r in rows})):
            row = next(r for r in rows if r["isolate"] == sample)
            cy = y+35+41*k
            s.box(6, cy-19, 565, 38, WASH if not k else "#f4f6f7")
            s.text(16, cy+6, "Isolate " + sample)
            for i, target in enumerate(rows):
                if row[key] == target[key]:
                    x = 256 + 81*i
                    if row["isolate"] == target["isolate"]:
                        s.dot(x, cy)
                    else:
                        for v in (-7, 7):
                            s.line(x-7, cy+v, x+7, cy-v, RUST, 3)
    s.dot(18, 316)
    s.text(38, 322, "Assigned correctly")
    for v in (-7, 7):
        s.line(264, 316+v, 278, 316-v, RUST, 3)
    s.text(294, 322, "Assigned to the wrong isolate")
    return s.render()


def targets():
    rows = data("ape/data/targets")
    s = Drawing(318, "KPC and NDM findings in six fictional isolates",
                "Each target is detected in three of four assessed isolates. Isolates 1 and 2 have both.")
    for x, label in [(10, "Isolate"), (133, "KPC"), (225, "NDM"), (315, "Status")]:
        s.text(x, 22, label, 16, True)
    for i, r in enumerate(rows):
        y = 52 + 36*i
        s.box(5, y-17, 570, 34, WASH if i < 4 else "#f3f2ee")
        s.text(28, y+6, r["isolate"])
        s.text(315, y+6, r["status"].replace("_", " ").capitalize())
        for x, key in [(150, "KPC"), (245, "NDM")]:
            if r[key]:
                s.dot(x, y, TEAL, r[key] == "not_detected")
            else:
                s.line(x-8, y, x+8, y, MUTED, 2)
    s.dot(18, 284)
    s.text(36, 290, "Detected")
    s.dot(175, 284, TEAL, True)
    s.text(192, 290, "Not detected")
    s.line(368, 284, 384, 284, MUTED, 2)
    s.text(394, 290, "No final result")
    return s.render()


def mortality():
    rows = data("ile/data/mortality")
    s = Drawing(348, "Global deaths attributable to or associated with bacterial resistance",
                "Deaths in millions. Values for 2021 are historical estimates. The 2050 value is a forecast.")
    s.text(10, 23, "Global deaths in millions", 17, True)
    s.text(560, 23, "Estimate (95% UI)", 16, True, MUTED, "end")
    def at(x):
        return round(28 + 87 * float(x), 2)
    for tick in range(7):
        x = at(tick)
        s.mid(x, 55, tick, 15, False, MUTED)
    for i, row in enumerate(rows):
        y = 111 + 76*i
        future = row["type"] == "reference scenario"
        color = RUST if future else TEAL
        label = row["year"] + "  " + row["measure"].capitalize()
        s.text(10, y-26, label + (" forecast" if future else ""), 17, True, color)
        lo, hi = row["lower_95_ui"], row["upper_95_ui"]
        s.text(560, y-26, f'{row["millions"]} ({lo}–{hi})', 16, True, INK, "end")
        s.line(at(0), y, at(6), y)
        for tick in range(7):
            s.line(at(tick), y-6, at(tick), y+6)
        s.line(at(lo), y, at(hi), y, color, 4)
        for end in (lo, hi):
            s.line(at(end), y-9, at(end), y+9, color, 2)
        s.dot(at(row["millions"]), y, color, future)
    s.text(10, 304, "UI = uncertainty interval. The open circle marks the", 16, False, MUTED)
    s.text(10, 327, "2050 reference scenario. Do not add the two 2021 counts.", 16, False, MUTED)
    return s.render()


def network():
    rows = data("ile/data/network")
    s = Drawing(209, "A connected path with two qualifying pairs",
                "A and B differ by 2, B and C by 2, and A and C by 4. A and C have no direct edge.")
    coords = {"A": 50, "B": 290, "C": 530}
    s.text(10, 23, "Draw an edge for two differences or fewer", 17, True)
    for row in rows:
        x, y = coords[row["first"]], coords[row["second"]]
        if int(row["differences"]) <= 2:
            s.line(x, 92, y, 92, TEAL, 4)
            s.mid((x+y)//2, 75, row["differences"]+" differences", 16, True)
        else:
            for v in (x, y):
                s.line(v, 130, v, 148, RUST, 2)
            s.line(x, 148, y, 148, RUST, 2)
            s.mid(290, 183, row["differences"]+" differences between A and C", 17, True, RUST)
    for name, x in coords.items():
        s.dot(x, 92, TEAL, True, 24)
        s.mid(x, 99, name, 19, True)
    return s.render()


def timeline():
    isolates = data("ile/data/isolates")
    stays = data("ile/data/stays")
    s = Drawing(411, "Care intervals and specimen times",
                "P01 moved from A to B on day 5. Device D has only a sample on day 14 and no recorded use interval.")
    s.text(8, 21, "Source / unit", 16, True)
    s.mid(352, 21, "Day of the fictional investigation", 16, True)
    def at(d):
        return 163 + 22*int(d)
    for tick in range(0, 19, 2):
        x = at(tick)
        s.mid(x, 52, tick, 15, False, MUTED)
        s.line(x, 62, x, 356)
    for i, r in enumerate(stays+[{"source_id":"Device D", "location":"Shared equipment service"}]):
        y = 81+43*i
        sid = r["source_id"]
        iso, = (v for v in isolates if (v["source_id"], v["location"]) == (sid, r["location"]))
        if "start_day" in r:
            s.text(8, y+6, sid+" / "+r["location"], 16, True)
            x, end = at(r["start_day"]), at(r["end_day"])
            s.line(x, y, end, y, TEAL, 5)
            for v in (x, end):
                s.line(v, y-8, v, y+8, TEAL, 2)
        else:
            s.text(8, y+6, sid, 16, True)
        x = at(iso["collection_day"])
        s.dot(x, y, "#fff", False, 8)
        s.dot(x, y, RUST)
        dx = -16 if x > 490 else 16
        s.text(x+dx, y-10, iso["isolate_id"], 15, True, INK, "end" if dx<0 else "start")
    s.line(9, 388, 41, 388, TEAL, 5)
    s.text(55, 394, "Recorded stay")
    s.dot(278, 388, RUST)
    s.text(295, 394, "Specimen collection")
    return s.render()


FIGURES = {"ape": [selection, join, targets], "ile": [mortality, network, timeline]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing files.")
    args = parser.parse_args()
    for book, builders in FIGURES.items():
        for build in builders:
            name = ROOT / book / "figures" / (build.__name__ + ".svg")
            raw = build().encode()
            if args.check:
                if raw != name.read_bytes():
                    raise SystemExit(f"Regenerate {name.name}")
            else:
                name.write_bytes(raw)


if __name__ == "__main__":
    main()
