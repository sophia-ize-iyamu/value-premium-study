"""README figures and Table 1, drawn from results/ and hml_example_2026-10.csv.

Run from the project folder, after the notebook:
    python make_figures.py
"""
import csv
import json
from pathlib import Path

import paperfig as pf  # sets the Agg backend and the Computer Modern fonts

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Polygon, Rectangle
from matplotlib.ticker import FixedFormatter, FixedLocator, FuncFormatter, MultipleLocator, NullLocator

HERE = Path(__file__).resolve().parent
FIGURES = HERE / "figures"
RESULTS = json.loads((HERE / "results" / "results.json").read_text(encoding="utf-8"))
SERIES = pd.read_csv(HERE / "results" / "series.csv", parse_dates=["date"]).set_index("date")
END = f"{SERIES.index[-1]:%b %Y}"
FULL, EARLY, LATE = f"Jul 1963 to {END}", "Jul 1963 to Dec 1992", f"Jan 1993 to {END}"
INK, MID, PALE, SHADE = "#000000", "#6f6f6f", "#b4b4b4", "#c9c9c9"
W = 560

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["cmr10"], "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 10, "axes.labelsize": 9.5, "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.linewidth": 0.6,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.5, "ytick.minor.width": 0.5,
    "xtick.major.size": 3.5, "ytick.major.size": 3.5, "xtick.minor.size": 2, "ytick.minor.size": 2,
})
pf.set_salt("value-premium-study")


def num(value, places=1):
    """A number as text, with a TeX minus sign when it's negative."""
    text = f"{value:.{places}f}"
    return ("$" + text + "$", "m") if text.startswith("-") else (text, "r")


def axes(page, x, y, w, h):
    """Matplotlib axes placed on a Page, in points from the top left corner."""
    return page.fig.add_axes([x / page.w, 1 - (y + h) / page.h, w / page.w, h / page.h])


def signed_ticks(axis):
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"${v:g}$"))


def finish(page, label, text, name):
    lines = pf.caption_lines(label, [(text, "r")], page.w)
    page.caption(page.h - 12 - 12.5 * (len(lines) - 1), label, lines)
    page.save(str(FIGURES / name))


# ---------------------------------------------------------------- Figure 1: HML worked through for 1 month
def shop(ax, x, base, fill, edge):
    """A small firm: 1 floor with a pitched roof."""
    ax.add_patch(Rectangle((x, base - 8), 9, 8, facecolor=fill, edgecolor=edge, lw=0.6))
    ax.add_patch(Polygon([(x - 1.2, base - 8), (x + 4.5, base - 13), (x + 10.2, base - 8)], closed=True,
                         facecolor=fill, edgecolor=edge, lw=0.6, joinstyle="miter"))
    ax.add_patch(Rectangle((x + 3.4, base - 4.6), 2.2, 4.6, facecolor=edge, edgecolor="none"))


def tower(ax, x, base, fill, edge):
    """A big firm: 5 floors of windows over a door."""
    ax.add_patch(Rectangle((x, base - 36), 11.5, 36, facecolor=fill, edgecolor=edge, lw=0.6))
    for floor in range(5):
        for side in (2.2, 6.9):
            ax.add_patch(Rectangle((x + side, base - 33 + 5.6 * floor), 2.4, 3, facecolor=edge, edgecolor="none"))
    ax.add_patch(Rectangle((x + 4.4, base - 4.6), 2.7, 4.6, facecolor=edge, edgecolor="none"))


def figure_example():
    with open(HERE / "hml_example_2026-10.csv", encoding="utf-8") as f:
        rows = {r["portfolio"]: (float(r["return_pct"]), int(r["firms"])) for r in csv.DictReader(f)}
    value = (rows["Small value"][0] + rows["Big value"][0]) / 2
    growth = (rows["Small growth"][0] + rows["Big growth"][0]) / 2
    published = SERIES["hml"].loc["2026-10-01"]
    assert abs(value - growth - published) < 0.006, "the 6 portfolios don't match the published HML"

    p = pf.Page(W, 318)
    left, cell, gap = 116, 136, 6
    looks = {"growth": (SHADE, INK), "neutral": ("white", PALE), "value": ("white", INK)}
    heads = {"growth": ("Growth", "low book-to-market"), "neutral": ("Neutral", "middle book-to-market"),
             "value": ("Value", "high book-to-market")}
    for c, kind in enumerate(looks):
        x = left + c * (cell + gap)
        fill, edge = looks[kind]
        p.text(x + cell / 2, 20, [(heads[kind][0], "b")], 10.5, "center")
        p.text(x + cell / 2, 33, heads[kind][1], pf.SMALL, "center", color=pf.GREY)
        for size, top, height in (("Small", 42, 74), ("Big", 122, 76)):
            ret, firms = rows[f"{size} {kind}"]
            p.box(x, top, cell, height, dashed=kind == "neutral", color=MID if kind == "neutral" else INK)
            count = round(firms / 50)
            if size == "Small":
                for i in range(count):
                    row, col = divmod(i, 10)
                    shop(p.ax, x + 5.5 + 12.8 * col, top + 21 + 21 * row, fill, edge)
            else:
                for i in range(count):
                    tower(p.ax, x + 5.5 + 14.2 * i, top + 47, fill, edge)
            p.text(x + 6, top + height - 9, f"{firms} firms", pf.SMALL, color=pf.GREY)
            p.text(x + cell - 6, top + height - 9, [num(ret, 2), ("%", "r")], 11, "right")
    for name, note, y in (("Small firms", "below the NYSE", 74), ("Big firms", "above the NYSE", 154)):
        p.text(24, y, [(name, "b")], 10)
        p.text(24, y + 13, note, pf.SMALL, color=pf.GREY)
        p.text(24, y + 24, "median size", pf.SMALL, color=pf.GREY)

    mid = [left + c * (cell + gap) + cell / 2 for c in range(3)]
    for x, role in zip(mid, ("sold short", "left out", "bought")):
        p.text(x, 213, role, 9.5, "center")
    y = 247
    p.box(mid[1] - 88, y - 16, 176, 25, lw=0.8)
    p.text(mid[1], y, [("HML = ", "r"), (f"${value:.2f} - ({growth:.2f}) =$", "m"), (" ", "r"),
                       (f"{published:.2f}%", "b")], 10.5, "center")
    p.text(mid[0] - 18, y, [("average ", "r"), num(growth, 2), ("%", "r")], 10, "center")
    p.text(mid[2] + 18, y, [("average ", "r"), num(value, 2), ("%", "r")], 10, "center")
    p.arrow([(mid[0] + 32, y - 3.4), (mid[1] - 89, y - 3.4)])
    p.arrow([(mid[2] - 30, y - 3.4), (mid[1] + 89, y - 3.4)])
    finish(p, "Figure 1:", "HML for October 2026. Each building is about 50 firms. HML is the average return on the 2 "
                           "value portfolios minus the average return on the 2 growth portfolios. Stocks are sorted "
                           "every June, at the 30th and 70th NYSE percentiles of book-to-market.", "fig1_example.svg")


# ---------------------------------------------------------------- Table 1: average premium by period
def table_averages():
    p = pf.Page(W, 206)
    lines = pf.caption_lines("Table 1:", [("Average HML return by period, with Newey-West standard errors (12 lags). "
                                           "The last row is the average after 1992 minus the average up to 1992, in "
                                           "points a year.", "r")], W)
    p.caption(18, "Table 1:", lines)
    right = {"months": 262, "premium": 338, "interval": 452, "t": 532}
    y = 18 + 12.5 * len(lines) + 2
    p.line([24, W - 24], [y, y], lw=pf.HEAVY)
    y += 14
    p.text(28, y, [("Period", "b")])
    for key, head in (("months", "Months"), ("premium", "% a year"), ("interval", "95% interval"),
                      ("t", "t-statistic")):
        p.text(right[key], y, [(head, "b")], align="right")
    y += 6
    p.line([24, W - 24], [y, y], lw=pf.LIGHT)

    def row(name, r, months, y, indent=0):
        p.text(28 + indent, y, name)
        p.text(right["months"], y, str(months) if months else "", align="right")
        p.text(right["premium"], y, [num(r["premium"])], align="right")
        p.text(right["interval"], y, [num(r["low"]), (" to ", "r"), num(r["high"])], align="right")
        p.text(right["t"], y, [num(r["t"], 2)], align="right")

    y += 15
    for i, (name, r) in enumerate(RESULTS["averages"].items()):
        row(name, r, r["months"], y, 14 if i > 2 else 0)
        y += 21 if i in (0,) else 16
    y -= 7
    p.line([24, W - 24], [y, y], lw=pf.LIGHT)
    y += 14
    row("Change after 1992", RESULTS["change_after_1992"], None, y)
    y += 8
    p.line([24, W - 24], [y, y], lw=pf.HEAVY)
    assert y < p.h - 4, y
    p.save(str(FIGURES / "table1_averages.svg"))


# ---------------------------------------------------------------- Figure 2: the averages before and after 1992
def figure_change():
    p = pf.Page(W, 216)
    ax = axes(p, 156, 10, 262, 128)
    rows = [(EARLY, RESULTS["averages"][EARLY], 2.35), (LATE, RESULTS["averages"][LATE], 1.45),
            ("Change after 1992", RESULTS["change_after_1992"], 0.35)]
    ax.axvline(0, color=MID, lw=0.6, ls=(0, (4, 2.5)))
    ax.axhline(0.9, color=INK, lw=0.5)
    for name, r, y in rows:
        ax.plot([r["low"], r["high"]], [y, y], color=INK, lw=0.9, solid_capstyle="butt")
        for end in (r["low"], r["high"]):
            ax.plot([end, end], [y - 0.09, y + 0.09], color=INK, lw=0.9)
        ax.plot([r["premium"]], [y], "o", ms=6, mfc=INK if y > 1 else "white", mec=INK, mew=1)
        base = 10 + 128 * (1 - (y + 0.2) / 3.0)
        p.text(146, base + 3.3, name, 10, "right")
        p.text(W - 24, base + 3.3, [num(r["premium"]), (" (", "r"), num(r["low"]), (" to ", "r"), num(r["high"]),
                                    (")", "r")], 10, "right")
    ax.set_ylim(-0.2, 2.8)
    ax.set_xlim(-11, 11)
    ax.yaxis.set_major_locator(NullLocator())
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.xaxis.set_minor_locator(MultipleLocator(1))
    signed_ticks(ax.xaxis)
    ax.set_xlabel("HML return (% a year)")
    finish(p, "Figure 2:", "Average HML return up to 1992 and after it, with 95% intervals. The interval for the "
                           "change (open circle, in points a year) includes 0.", "fig2_change.svg")


# ---------------------------------------------------------------- Figure 3: premium over time
def figure_history():
    p = pf.Page(W, 470)
    x, w, h, tops = 56, 480, 120, (10, 140, 270)
    panels = [axes(p, x, top, w, h) for top in tops]
    start, stop = pd.Timestamp("1962-07-01"), pd.Timestamp("2027-06-01")
    split, band = pd.Timestamp("1993-01-01"), (pd.Timestamp("2007-01-01"), pd.Timestamp("2020-12-31"))
    for i, ax in enumerate(panels):
        ax.axvspan(*band, color="#ececec", lw=0, zorder=0)
        ax.axvline(split, color=MID, lw=0.7, ls=(0, (1, 1.8)), zorder=1)
        ax.set_xlim(start, stop)
        ax.xaxis.set_major_locator(mdates.YearLocator(10))
        ax.xaxis.set_minor_locator(mdates.YearLocator(5))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y") if i == 2 else FixedFormatter([]))
        ax.yaxis.set_label_coords(-0.068, 0.5)
    a, b, c = panels
    line = {"color": INK, "lw": 0.9, "zorder": 3}
    dot = {"ls": "none", "marker": "o", "ms": 4.2, "mfc": "white", "mec": INK, "mew": 0.9, "zorder": 4}

    growth, months = SERIES["growth"], SERIES.index
    a.plot(months, growth, **line)
    a.set_yscale("log")
    a.set_ylim(0.8, 17)
    a.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10]))
    a.yaxis.set_major_formatter(FixedFormatter(["1", "2", "5", "10"]))
    a.yaxis.set_minor_locator(NullLocator())
    a.set_ylabel(r"Growth of \$1")
    peak = growth.idxmax()
    a.plot([peak], [growth.max()], **dot)
    a.annotate(rf"{peak:%b %Y}, \${growth.max():.2f}", (peak, growth.max()), xytext=(-7, 4),
               textcoords="offset points", ha="right", fontsize=9)
    a.text(split + pd.DateOffset(months=5), 0.92, "after 1992", fontsize=9, color=pf.GREY)

    rolling = SERIES["rolling_10y"]
    full = RESULTS["averages"][FULL]["premium"]
    b.axhline(0, color=MID, lw=0.6, ls=(0, (4, 2.5)), zorder=1)
    b.axhline(full, color=MID, lw=0.7, ls=(0, (1, 1.8)), zorder=1)
    b.plot(months, rolling, **line)
    b.set_ylim(-8, 11.5)
    b.yaxis.set_major_locator(MultipleLocator(5))
    b.yaxis.set_minor_locator(MultipleLocator(1))
    signed_ticks(b.yaxis)
    b.set_ylabel("10-year average (%)")
    b.text(pd.Timestamp("1963-06-01"), full + 0.5, f"full sample, {full:.1f}%", fontsize=9, color=pf.GREY)

    drawdown = SERIES["drawdown"]
    trough = drawdown.idxmin()
    c.fill_between(months, drawdown, 0, color="#d5d5d5", lw=0, zorder=2)
    c.plot(months, drawdown, **line)
    c.set_ylim(-68, 4)
    c.yaxis.set_major_locator(MultipleLocator(20))
    c.yaxis.set_minor_locator(MultipleLocator(5))
    signed_ticks(c.yaxis)
    c.set_ylabel("Drawdown (%)")
    c.plot([trough], [drawdown.min()], **dot)
    c.annotate(f"{trough:%b %Y}, $-{abs(drawdown.min()):.0f}$%", (trough, drawdown.min()), xytext=(-8, -3),
               textcoords="offset points", ha="right", fontsize=9)
    finish(p, "Figure 3:", "HML since July 1963. The top panel is $1 compounded at the HML return, on a log scale. The "
                           "middle panel is the average of the last 120 months, in % a year. The bottom panel is the "
                           "loss from the highest past value of the top panel. The grey band is 2007 to 2020.",
           "fig3_history.svg")


# ---------------------------------------------------------------- Figure 4: files and steps
def figure_pipeline():
    p = pf.Page(W, 112)
    boxes = [
        ("Data library", [[("monthly factors", "r")], [("from July 1926", "r")]]),
        ("Snapshot", [[("ff_factors.csv", "t")], [(f"{len(pd.read_csv(HERE / 'ff_factors.csv')):,} months", "r")]]),
        ("Notebook", [[("value_premium_study.ipynb", "t")], [("averages and change test", "r")]]),
        ("Figures", [[("make_figures.py", "t")], [("SVG files for this page", "r")]]),
    ]
    bw, bh, gap, top = 98, 28, 40, 14
    x0 = (W - 4 * bw - 3 * gap) / 2
    for i, (label, notes) in enumerate(boxes):
        cx = x0 + i * (bw + gap) + bw / 2
        p.label_box(cx, top, bw, bh, [(label, "r")])
        for j, note in enumerate(notes):
            p.text(cx, top + bh + 15 + 12 * j, note, 8.2, "center", color=pf.GREY)
        if i < 3:
            p.arrow([(cx + bw / 2, top + bh / 2), (cx + bw / 2 + gap, top + bh / 2)])
    finish(p, "Figure 4:", "Files and steps. The notebook's numbers are saved in results/ for the figures.",
           "fig4_pipeline.svg")


if __name__ == "__main__":
    figure_example()
    table_averages()
    figure_change()
    figure_history()
    figure_pipeline()
    print("Wrote", ", ".join(sorted(f.name for f in FIGURES.glob("*.svg"))))
