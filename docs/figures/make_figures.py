"""Draw the README / RESULTS figures as static SVGs (light and dark), from the 500-site study numbers.

The raw crawl output is not in the repository, so the aggregates below are copied from
docs/RESULTS.md. If the study is re-run, update them here and run:

    python docs/figures/make_figures.py

No dependencies beyond the standard library.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

OUT = Path(__file__).parent
FONT = 'system-ui, -apple-system, "Segoe UI", Helvetica, Arial, sans-serif'

# ---------------------------------------------------------------- data (docs/RESULTS.md)

# (key, label, sites) in stack order: tracking dropped -> no tracking -> did not drop -> unmeasured.
VERDICTS = [
    ("honors", "Honors: declares opt-out, tracking drops", 196),
    ("reduces", "Tracking drops, no opt-out declared", 71),
    ("none", "No tracking even with GPC off", 11),
    ("declares", "Declares opt-out, tracking does not drop", 47),
    ("ignores", "Ignores: no declaration, no drop", 39),
    ("inconclusive", "Inconclusive (blocked or failed)", 136),
]
SHORT = {"honors": "Honors", "reduces": "Reduces, no declaration", "none": "No tracking",
         "declares": "Declares only", "ignores": "Ignores", "inconclusive": "Inconclusive"}

TRACKING = [  # (measure, GPC off, GPC on): means over the 364 measured sites
    ("Tracker domains per site", 84.4, 44.0),
    ("Tracking cookies per site", 176.9, 60.3),
]

POLICY = [  # (what the policy says, tracking dropped, did not drop): 344 sites with both
    ("Policy commits to honoring GPC", 116, 25),
    ("No commitment in policy", 144, 59),
]

VENDORS = [  # (vendor, sites loading with GPC off, still loading with GPC on)
    ("Google", 347, 329), ("Amazon", 204, 151), ("Adobe", 216, 158), ("PubMatic", 192, 132),
    ("Magnite", 201, 134), ("The Trade Desk", 208, 137), ("Index Exchange", 199, 128),
    ("Microsoft", 256, 160), ("LiveRamp", 194, 120), ("Tapad", 195, 115), ("Meta", 187, 55),
]

# category: honors, reduces, none, declares, ignores, inconclusive (same order as VERDICTS)
CATEGORIES = [
    ("News", 70, 2, 0, 9, 1, 22), ("Retail", 13, 20, 5, 7, 12, 44),
    ("Entertainment", 19, 8, 2, 8, 7, 5), ("Lifestyle", 32, 3, 0, 4, 0, 3),
    ("Finance", 10, 11, 1, 8, 2, 8), ("Technology and telecom", 8, 12, 1, 0, 7, 9),
    ("Travel", 7, 3, 1, 2, 5, 16), ("Health", 16, 3, 0, 1, 1, 3), ("Food", 8, 2, 0, 1, 2, 5),
    ("Automotive", 3, 2, 0, 1, 0, 10), ("Sports", 6, 2, 1, 3, 0, 2),
    ("Jobs and education", 3, 1, 0, 2, 2, 3), ("Real estate", 1, 2, 0, 1, 0, 6),
]

# ---------------------------------------------------------------- theme

# Verdict colors validated as an adjacent set (CVD and normal-vision separation) in both modes.
THEMES = {
    "light": {
        "ink": "#191919", "ink2": "#666666", "grid": "#e7e7e7", "axis": "#c2c2c2", "surface": "#ffffff",
        "honors": "#257de0", "reduces": "#00b894", "none": "#f2a600", "declares": "#6a4ce2",
        "ignores": "#ec4647", "inconclusive": "#c2c2c2", "off": "#f47230", "on": "#257de0",
        "on_fill_ink": "#ffffff",
    },
    "dark": {
        "ink": "#efefef", "ink2": "#9c9c9c", "grid": "#303030", "axis": "#474747", "surface": "#0d1117",
        "honors": "#338ced", "reduces": "#00a888", "none": "#d28e05", "declares": "#9887ef",
        "ignores": "#eb6263", "inconclusive": "#5c5c5c", "off": "#e76624", "on": "#338ced",
        "on_fill_ink": "#ffffff",
    },
}


def text_width(s: str, size: float) -> float:
    """Rough rendered width of sans text, good enough to decide whether a label fits."""
    return len(s) * size * 0.56


# ---------------------------------------------------------------- SVG helpers


class Svg:
    def __init__(self, width: int, height: int, title: str, desc: str):
        self.w, self.h = width, height
        self.parts: list[str] = [f"<title>{escape(title)}</title>", f"<desc>{escape(desc)}</desc>"]

    def text(self, x, y, s, size=13, fill="#000", anchor="start", weight=400):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                          f'text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>')

    def line(self, x1, y1, x2, y2, stroke, width=1):
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                          f'stroke="{stroke}" stroke-width="{width}"/>')

    def rect(self, x, y, w, h, fill, r=0):
        if w <= 0:
            return
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"/>')

    def hbar(self, x, y, w, h, fill, r=4):
        """Horizontal bar: square at the baseline (left), 4px rounded data end (right)."""
        if w <= 0:
            return
        r = min(r, w, h / 2)
        self.parts.append(
            f'<path d="M{x:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} v{h - 2 * r:.1f} '
            f'a{r},{r} 0 0 1 -{r},{r} h-{w - r:.1f} z" fill="{fill}"/>')

    def swatch(self, x, y, fill):
        self.rect(x, y - 9, 10, 10, fill, r=2)

    def save(self, path: Path):
        body = "\n  ".join(self.parts)
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" font-family=\'{FONT}\' role="img">\n  {body}\n</svg>\n',
            encoding="utf-8")


def header(svg: Svg, t: dict, title: str, subtitle: str) -> None:
    svg.text(0, 20, title, size=16, fill=t["ink"], weight=600)
    svg.text(0, 40, subtitle, size=13, fill=t["ink2"])


def legend(svg: Svg, t: dict, x: float, y: float, items: list[tuple[str, str]]) -> float:
    """One row of swatch + label pairs, wrapping at the figure width. Returns the y after it."""
    x0 = x
    for key, label in items:
        w = 16 + len(label) * 12 * 0.5 + 20
        if x + w > svg.w and x > x0:
            x, y = x0, y + 20
        svg.swatch(x, y, t[key])
        svg.text(x + 16, y, label, size=12, fill=t["ink2"])
        x += w
    return y


# ---------------------------------------------------------------- figures


def fig_verdicts(t: dict) -> Svg:
    svg = Svg(760, 300, "GPC verdicts for 500 popular US sites",
              "Horizontal bars, sites per verdict: " + "; ".join(f"{lab} {n}" for _, lab, n in VERDICTS))
    header(svg, t, "What 500 popular US sites do when the browser sends GPC",
           "Sites per verdict, crawled from California, Nov 2026")
    left, top, bar, gap, maxw = 300, 70, 20, 14, 360
    total = sum(n for *_, n in VERDICTS)
    peak = max(n for *_, n in VERDICTS)
    for i, (key, label, n) in enumerate(VERDICTS):
        y = top + i * (bar + gap)
        svg.text(left - 12, y + 14.5, label, size=13, fill=t["ink"], anchor="end")
        w = n / peak * maxw
        svg.hbar(left, y, w, bar, t[key])
        svg.text(left + w + 8, y + 14.5, f"{n}", size=13, fill=t["ink"], weight=600)
        svg.text(left + w + 8 + text_width(str(n), 13) + 6, y + 14.5, f"{n / total:.0%}", size=13, fill=t["ink2"])
    base_y = top + len(VERDICTS) * (bar + gap) - gap + 6
    svg.line(left, top - 6, left, base_y, t["axis"])
    svg.text(0, base_y + 26, "364 of 500 sites could be measured; most inconclusive sites blocked the crawler.",
             size=12, fill=t["ink2"])
    return svg


def fig_tracking(t: dict) -> Svg:
    svg = Svg(760, 230, "Tracking with GPC off vs on",
              "Mean per measured site. " + "; ".join(f"{m}: {a} off, {b} on" for m, a, b in TRACKING))
    header(svg, t, "GPC cuts tracking roughly in half, but rarely stops it",
           "Mean per site across the 364 measured sites")
    legend(svg, t, 0, 66, [("off", "GPC off"), ("on", "GPC on")])
    panel_w, top = 360, 92
    for p, (measure, off, on) in enumerate(TRACKING):
        x0 = p * (panel_w + 40)
        svg.text(x0, top + 10, measure, size=13, fill=t["ink"], weight=600)
        drop = 1 - on / off
        svg.text(x0 + panel_w, top + 10, f"−{drop:.0%}", size=13, fill=t["ink"], anchor="end", weight=600)
        maxw = panel_w - 60
        for i, (key, v) in enumerate((("off", off), ("on", on))):
            y = top + 24 + i * 34
            w = v / off * maxw
            svg.hbar(x0, y, w, 22, t[key])
            svg.text(x0 + w + 8, y + 15.5, f"{v:.1f}", size=13, fill=t["ink"])
        svg.line(x0, top + 18, x0, top + 24 + 34 + 22 + 6, t["axis"])
    svg.text(0, 222, "Only 3 sites went from some trackers to none. Wilcoxon signed-rank p < 0.001 for both.",
             size=12, fill=t["ink2"])
    return svg


def fig_policy(t: dict) -> Svg:
    svg = Svg(760, 200, "Privacy policy claims vs measured behavior",
              "; ".join(f"{lab}: tracking dropped on {a}, did not drop on {b}" for lab, a, b in POLICY))
    header(svg, t, "Nearly 1 in 5 sites that promise to honor GPC showed no drop in tracking",
           "344 sites with both a readable policy and a measured verdict")
    legend(svg, t, 0, 66, [("on", "Tracking dropped with GPC"), ("off", "No drop beyond run-to-run noise")])
    left, top, bar, maxw = 230, 86, 26, 500
    peak = max(a + b for _, a, b in POLICY)
    for i, (label, a, b) in enumerate(POLICY):
        y = top + i * (bar + 18)
        svg.text(left - 12, y + 17.5, label, size=13, fill=t["ink"], anchor="end")
        wa, wb = a / peak * maxw, b / peak * maxw
        svg.rect(left, y, wa - 1, bar, t["on"])
        svg.hbar(left + wa + 1, y, wb - 1, bar, t["off"])
        for x, w, v in ((left, wa, a), (left + wa + 1, wb, b)):
            s = f"{v} ({v / (a + b):.0%})"
            if text_width(s, 12) + 16 < w:
                svg.text(x + 8, y + 17.5, s, size=12, fill=t["on_fill_ink"], weight=600)
            else:
                svg.text(left + wa + wb + 8, y + 17.5, s, size=12, fill=t["ink"], weight=600)
    svg.text(0, 192, "A policy match is keyword-based and no site was checked by hand.", size=12, fill=t["ink2"])
    return svg


def fig_vendors(t: dict) -> Svg:
    rows = sorted(VENDORS, key=lambda v: v[2] / v[1], reverse=True)
    svg = Svg(760, 90 + len(rows) * 26 + 30, "Vendor persistence with GPC on",
              "Share of sites where a vendor that loads with GPC off still loads with GPC on: "
              + "; ".join(f"{v} {b / a:.0%}" for v, a, b in rows))
    header(svg, t, "Most ad-tech vendors keep loading after the opt-out",
           "Of sites where the vendor loads with GPC off, share where it still loads with GPC on")
    left, top, bar, maxw = 150, 64, 16, 470
    for i, (vendor, a, b) in enumerate(rows):
        y = top + i * 26
        share = b / a
        svg.text(left - 12, y + 12.5, vendor, size=13, fill=t["ink"], anchor="end")
        svg.hbar(left, y, share * maxw, bar, t["on"])
        svg.text(left + share * maxw + 8, y + 12.5, f"{share:.0%}", size=13, fill=t["ink"], weight=600)
        svg.text(left + share * maxw + 8 + text_width(f"{share:.0%}", 13) + 6, y + 12.5,
                 f"{b} of {a} sites", size=12, fill=t["ink2"])
    bottom = top + len(rows) * 26 - 6
    for pct in (0, 0.5, 1.0):
        x = left + pct * maxw
        svg.line(x, top - 6, x, bottom, t["grid"] if pct else t["axis"])
        svg.text(x, bottom + 16, f"{pct:.0%}", size=11, fill=t["ink2"], anchor="middle")
    # keep the bars above the gridlines
    svg.parts = svg.parts[:2] + svg.parts[-6:] + svg.parts[2:-6]
    return svg


def fig_categories(t: dict) -> Svg:
    rows = sorted(CATEGORIES, key=lambda r: (r[1] + r[2]) / sum(r[1:]), reverse=True)
    svg = Svg(760, 120 + len(rows) * 26 + 10, "Verdicts by site category",
              "100% stacked bars per category: " + "; ".join(
                  f"{r[0]} ({sum(r[1:])} sites): " + ", ".join(f"{SHORT[k]} {v}" for (k, *_), v in zip(VERDICTS, r[1:]))
                  for r in rows))
    header(svg, t, "Publishers mostly comply; retail and travel are hard to measure",
           "Share of each category's sites by verdict, sorted by share where tracking drops")
    legend(svg, t, 0, 70, [(k, SHORT[k]) for k, *_ in VERDICTS])
    left, top, bar, width = 180, 96, 18, 520
    for i, (cat, *counts) in enumerate(rows):
        y = top + i * 26
        n = sum(counts)
        svg.text(left - 12, y + 13.5, cat, size=13, fill=t["ink"], anchor="end")
        x = left
        for j, ((key, *_), v) in enumerate(zip(VERDICTS, counts)):
            w = v / n * width
            if not w:
                continue
            last = all(c == 0 for c in counts[j + 1:])
            if last:
                svg.hbar(x, y, w, bar, t[key])
            else:
                svg.rect(x, y, w - 2, bar, t[key])
            x += w
        svg.text(left + width + 10, y + 13.5, f"{n}", size=12, fill=t["ink2"])
    svg.text(left + width + 10, top - 8, "sites", size=11, fill=t["ink2"])
    return svg


FIGURES = {
    "verdicts": fig_verdicts,
    "tracking": fig_tracking,
    "policy": fig_policy,
    "vendors": fig_vendors,
    "categories": fig_categories,
}


def main() -> None:
    for name, make in FIGURES.items():
        for mode, theme in THEMES.items():
            path = OUT / f"{name}-{mode}.svg"
            make(theme).save(path)
            print(f"wrote {path}")


if __name__ == "__main__":
    main()
