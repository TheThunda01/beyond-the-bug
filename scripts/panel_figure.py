"""Render the chapter 2 endpoint comparison from the same CSV as the exercise."""

from html import escape
from xml.etree import ElementTree

if __package__:
    from .reporting_panel import RESULTS, ROOT, check_rows
else:
    from reporting_panel import RESULTS, ROOT, check_rows

FILE = ROOT / "figures/reporter-comparison.svg"
TEAL, CLAY = "#115f5f", "#a74520"
INK, MUTED = "#16333e", "#445e65"


def draw(raw):
    rows = {
        d["indicator"]: d
        for d in check_rows(raw)
        if d["year_a"] == "2016" and d["year_b"] == "2024"
    }
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 524" role="img" aria-labelledby="title desc">',
        '<title id="title">Change in mean reported resistance, 2016 to 2024</title>',
        '<desc id="desc">Under four reporting rules, signed bars show percentage point changes. The MRSA mean increases across all reporters and decreases among the same reporters at both endpoints.</desc>',
        '<rect width="820" height="524" fill="white"/>',
        '<g font-family="Arial, Helvetica, sans-serif" style="font-variant-numeric:tabular-nums">',
    ]

    def label(x, y, s, size=16, fill=INK, weight=400, anchor="start"):
        svg.append(
            f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>'
        )

    label(26, 36, "Reported resistance in bloodstream infections", 26, INK, 700)
    label(
        26, 65, "Change in the mean country or territory percentage, 2016 to 2024", 18
    )
    for x, color, name in [(26, TEAL, "MRSA"), (152, CLAY, "Resistant E. coli")]:
        svg.append(
            f'<rect x="{x}" y="87" width="25" height="13" fill="{color}" rx="1.5"/>'
        )
        label(x + 34, 99, name, 16, color, 700)
    label(790, 99, "Percentage points", 16, MUTED, 400, "end")
    zero, scale = 310, 25
    for t in (-2, 0, 4, 8, 12, 16):
        x = zero + scale * t
        color = "#61757a" if t == 0 else "#d9e4e3"
        svg.append(f'<path d="M{x},143V458" stroke="{color}" stroke-width="1.25"/>')
        label(
            x, 132, (f"{t:+}" if t else "0").replace("-", "−"), 15, MUTED, 400, "middle"
        )
    for i, (name, subtitle, key) in enumerate(
        [
            ("All available", "Separate sets each year", "available"),
            ("Same reporters", "Both endpoint years", "paired"),
            ("Both indicators", "Both endpoint years", "joint"),
            ("Every year", "One indicator, nine years", "continuous"),
        ]
    ):
        y = 181 + 79 * i
        if i:
            svg.append(f'<path d="M26,{y - 40}H792" stroke="#e7eeed"/>')
        label(26, y - 3, name, 19, INK, 700)
        label(26, y + 18, subtitle, 15, MUTED)
        for series, offset, color in [("MRSA", -13, TEAL), ("ECOLI", 13, CLAY)]:
            value = float(rows[series][key + "_change"])
            x = zero + scale * min(0, value)
            width = scale * abs(value)
            if x < 250 or x + width > 711:
                raise ValueError("Reconsider the figure limits")
            svg.append(
                f'<rect x="{x:.3f}" y="{y + offset - 8}" width="{width:.3f}" '
                f'height="16" rx="1.5" fill="{color}"/>'
            )
            label(
                790,
                y + offset + 6,
                f"{value:+.3f}".replace("-", "−"),
                18,
                color,
                700,
                "end",
            )
    svg.append('<path d="M26,467H792" stroke="#b3c9c8"/>')
    label(
        26,
        490,
        "Each reporter has equal weight. The underlying percentages are specific to each organism.",
        15,
        MUTED,
    )
    label(
        26,
        511,
        "Source · WHO Global Health Observatory, SDG 3.d.2, accessed 21 December 2026.",
        15,
        MUTED,
    )
    text = "\n".join([*svg, "</g>", "</svg>", ""])
    ElementTree.fromstring(text)
    return text


if __name__ == "__main__":
    FILE.write_bytes(draw(RESULTS.read_bytes()).encode("utf-8"))
