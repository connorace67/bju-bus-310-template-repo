"""
charts.py
=========
BUS 310 Final Project - RideShare city revenue analysis

Presentation-quality charts (PNG, 200 dpi) for every section of the analysis.
analysis.py calls `make_all_charts(results, chart_dir)` after the statistics
are done - this file only DRAWS; it never computes a statistic.

Design rules followed (from the "dataviz" design skill):
  * One fixed colour per city, used in EVERY chart (colour follows the entity).
    The four city hues are categorical slots 1-4 of a validated palette and
    pass the colour-blind (CVD) separation checks for adjacent marks.
  * Text is never coloured with the series colour - labels use the text inks.
  * Thin marks, solid hairline gridlines, no dual axes, a title that states
    the finding, a subtitle that says what is plotted, units on every axis.
  * Scatter plots with 4 cities are faceted (small multiples) instead of
    putting 4 hues on one canvas, which the palette cannot separate safely.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # file output only - no display window needed
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

# -----------------------------------------------------------------------------
# Design tokens
# -----------------------------------------------------------------------------
CITY_COLORS = {                 # categorical slots 1-4 (validated palette)
    "Chicago": "#257de0",       # blue
    "Houston": "#f47230",       # orange
    "Los Angeles": "#00b894",   # aqua
    "New York": "#f2a600",      # yellow
}
INK = "#191919"            # primary text
INK_2 = "#666666"          # secondary text (subtitles, ticks, notes)
GRID = "#e7e7e7"           # hairline gridline
AXIS = "#c2c2c2"           # baseline / axis
SURFACE = "#ffffff"
VOLUME_COLOR = "#6a4ce2"   # violet  (slot 7) - "volume effect"
PERTRIP_COLOR = "#ee7fac"  # magenta (slot 5) - "per-trip effect"
MODEL_A_COLOR = "#9c9c9c"  # neutral grey  - Model A (city only)
MODEL_B_COLOR = INK        # near-black    - Model B (city + distance + surge)
DPI = 200
SOURCE_NOTE = ("Source: RideShare.db (read-only) | completed trips | "
               "collected revenue = successful payments only (failed/refunded = $0)")


def _setup_style() -> None:
    """Global matplotlib style: Inter font if installed, quiet chrome."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    family = "Inter" if "Inter" in installed else "DejaVu Sans"
    plt.rcParams.update({
        "font.family": family,
        "font.size": 10.5,
        "text.parse_math": False,   # treat "$" as a dollar sign, never as math mode
        "text.color": INK,
        "axes.labelcolor": INK_2,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 6,
        "ytick.major.pad": 6,
        "legend.frameon": False,
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
    })


def _dollars(x: float, _pos=None) -> str:
    """$ axis formatter: $0, $50K, $100K ... or $10, $20 for small values."""
    if abs(x) >= 1000:
        return f"${x / 1000:,.0f}K"
    return f"${x:,.0f}"


def _signed_k(x: float) -> str:
    """Signed $K label, e.g. +$14.1K / -$60.4K."""
    sign = "+" if x > 0 else "−" if x < 0 else ""
    return f"{sign}${abs(x) / 1000:,.1f}K"


def _signed_dollars(x: float, decimals: int = 2) -> str:
    """+$13.04 / \u2212$0.23 / $0 (sign before the dollar sign)."""
    if round(x, decimals) == 0:
        return "$0"
    sign = "+" if x > 0 else "\u2212"
    return f"{sign}${abs(x):,.{decimals}f}"


def _titles(fig, title: str, subtitle: str, note: str = SOURCE_NOTE) -> None:
    """Left-aligned title + subtitle at the top, source note at the bottom."""
    fig.text(0.035, 0.955, title, fontsize=15.5, fontweight="bold", color=INK,
             ha="left", va="top")
    fig.text(0.035, 0.895, subtitle, fontsize=10.5, color=INK_2, ha="left", va="top")
    fig.text(0.035, 0.025, note, fontsize=8, color=INK_2, ha="left", va="bottom")


def _save(fig, path: Path) -> str:
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return str(path)


# -----------------------------------------------------------------------------
# Chart 1 - total collected revenue by city
# -----------------------------------------------------------------------------
def chart_revenue_by_city(city_rows: list[dict], path: Path) -> str:
    rows = sorted(city_rows, key=lambda r: r["total_collected_revenue"])  # top city at top
    cities = [r["city"] for r in rows]
    revenue = [r["total_collected_revenue"] for r in rows]
    top, second = rows[-1], rows[-2]
    lead = top["total_collected_revenue"] - second["total_collected_revenue"]

    fig = plt.figure(figsize=(10, 5.6))
    ax = fig.add_axes([0.16, 0.14, 0.76, 0.66])
    y = np.arange(len(cities))
    ax.barh(y, revenue, height=0.56, color=[CITY_COLORS[c] for c in cities], zorder=3)
    for yi, r in zip(y, rows):
        ax.text(r["total_collected_revenue"] + max(revenue) * 0.012, yi + 0.07,
                f"${r['total_collected_revenue']:,.0f}", va="center", ha="left",
                fontsize=11.5, fontweight="bold", color=INK)
        ax.text(r["total_collected_revenue"] + max(revenue) * 0.012, yi - 0.22,
                f"{r['completed_trips']:,} trips  x  ${r['avg_collected_per_trip']:.2f} per trip",
                va="center", ha="left", fontsize=8.8, color=INK_2)
    ax.set_yticks(y, cities, fontsize=11.5, color=INK)
    ax.set_xlim(0, max(revenue) * 1.32)
    ax.xaxis.set_major_formatter(FuncFormatter(_dollars))
    ax.set_xlabel("Total collected revenue, completed trips (US $)")
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    _titles(fig,
            f"{top['city']} collects the most revenue - ${lead / 1000:,.1f}K ahead of {second['city']}",
            "Total collected revenue from completed trips by pickup city, all periods (2022-2024)")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 2 - waterfall: volume vs per-trip effect, each city vs the top city
# -----------------------------------------------------------------------------
def chart_decomposition(city_rows: list[dict], decomp: list[dict], ref_city: str,
                        path: Path) -> str:
    by_city = {r["city"]: r for r in city_rows}
    others = [d for d in decomp if d["city"] != ref_city]
    others.sort(key=lambda d: d["gap"])          # biggest shortfall first
    ref_rev = by_city[ref_city]["total_collected_revenue"]

    fig = plt.figure(figsize=(13, 6.2))
    width = 0.27
    axes = [fig.add_axes([0.065 + i * 0.315, 0.2, width, 0.52]) for i in range(len(others))]
    ymax = ref_rev * 1.12
    for ax, d in zip(axes, others):
        city = d["city"]
        vol, per = d["volume_effect"], d["per_trip_effect"]
        level0 = ref_rev
        level1 = level0 + vol
        level2 = level1 + per          # == this city's revenue
        x = np.arange(4)
        # bars: start, floating effect, floating effect, end
        ax.bar(0, level0, width=0.62, color=CITY_COLORS[ref_city], zorder=3)
        ax.bar(1, vol, bottom=level0, width=0.62, color=VOLUME_COLOR, zorder=3)
        ax.bar(2, per, bottom=level1, width=0.62, color=PERTRIP_COLOR, zorder=3)
        ax.bar(3, level2, width=0.62, color=CITY_COLORS[city], zorder=3)
        # thin connectors between the running levels
        for xa, lv in ((0, level0), (1, level1), (2, level2)):
            ax.plot([xa + 0.31, xa + 0.69], [lv, lv], color=AXIS, lw=0.9, zorder=2)
        # labels: totals on top, effects beside the floating bar
        ax.text(0, level0 + ymax * 0.015, f"${level0 / 1000:,.1f}K", ha="center",
                va="bottom", fontsize=9.5, color=INK)
        ax.text(3, level2 + ymax * 0.015, f"${level2 / 1000:,.1f}K", ha="center",
                va="bottom", fontsize=9.5, color=INK)
        for xi, eff, base in ((1, vol, level0), (2, per, level1)):
            top_of_bar = max(base, base + eff)
            ax.text(xi, top_of_bar + ymax * 0.015, _signed_k(eff), ha="center",
                    va="bottom", fontsize=10, fontweight="bold", color=INK)
        ax.set_xticks(x, [f"{ref_city}", "Volume\neffect", "Per-trip\neffect", city],
                      fontsize=9.5, color=INK)
        ax.set_ylim(0, ymax)
        ax.yaxis.set_major_formatter(FuncFormatter(_dollars))
        ax.grid(axis="y", zorder=0)
        ax.spines["left"].set_visible(False)
        ax.set_title(f"{city}: gap {_signed_k(d['gap'])}", fontsize=12, fontweight="bold",
                     color=INK, loc="left", pad=26)
        ax.text(0, 1.035, f"{d['completed_trips']:,} trips x ${d['avg_collected_per_trip']:.2f} per trip"
                f"  ({ref_city}: {by_city[ref_city]['completed_trips']:,} x "
                f"${ref_rev / by_city[ref_city]['completed_trips']:.2f})",
                transform=ax.transAxes, fontsize=8.8, color=INK_2, ha="left", va="bottom")
    axes[0].set_ylabel("Collected revenue (US $)")
    # legend for the two effect colours
    handles = [plt.Rectangle((0, 0), 1, 1, color=VOLUME_COLOR),
               plt.Rectangle((0, 0), 1, 1, color=PERTRIP_COLOR)]
    fig.legend(handles, ["Volume effect = (trips gap) x (midpoint avg $/trip)",
                         "Per-trip effect = ($/trip gap) x (midpoint trips)"],
               loc="lower left", bbox_to_anchor=(0.03, 0.055), ncol=2, fontsize=9.5,
               handlelength=1.1, columnspacing=2.2)
    total_vol = sum(d["volume_effect"] for d in others)
    total_per = sum(d["per_trip_effect"] for d in others)
    _titles(fig,
            f"Revenue per trip, not trip volume, drives most of the gap to {ref_city}",
            f"Midpoint decomposition of each city's revenue gap vs. {ref_city}. "
            f"Summed over the three cities: volume {_signed_k(total_vol)}, "
            f"per-trip {_signed_k(total_per)}. Effects add up exactly to the gap.")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 3 - avg distance vs avg revenue per trip
# -----------------------------------------------------------------------------
LABEL_POS = {  # (dx km, dy $, horizontal alignment) for chart 3 labels
    "Los Angeles": (-1.2, 4.5, "right"),
    "Houston": (1.0, -5.0, "left"),
    "New York": (-0.6, 5.5, "right"),
    "Chicago": (1.0, -4.5, "left"),
}


def chart_distance_vs_revenue(city_rows: list[dict], slope: float, path: Path) -> str:
    fig = plt.figure(figsize=(10, 6))
    ax = fig.add_axes([0.1, 0.15, 0.84, 0.64])
    xs = [r["avg_distance_km"] for r in city_rows]
    ys = [r["avg_collected_per_trip"] for r in city_rows]
    max_trips = max(r["completed_trips"] for r in city_rows)
    for r in city_rows:
        size = 260 + 900 * (r["completed_trips"] / max_trips) ** 2
        ax.scatter(r["avg_distance_km"], r["avg_collected_per_trip"], s=size,
                   color=CITY_COLORS[r["city"]], edgecolor=SURFACE, linewidth=2, zorder=4)
        # Direct label (identity never relies on colour alone). The two city
        # pairs sit almost on top of each other, so each city gets its own
        # label position: one label to the upper-left, one to the lower-right.
        dx, dy, ha = LABEL_POS[r["city"]]
        x0, y0 = r["avg_distance_km"], r["avg_collected_per_trip"]
        ax.annotate("", xy=(x0, y0), xytext=(x0 + dx * 0.85, y0 + dy * 0.85),
                    arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.9), zorder=3)
        ax.text(x0 + dx, y0 + dy, r["city"], fontsize=11.5, fontweight="bold", color=INK,
                ha=ha, va="bottom")
        ax.text(x0 + dx, y0 + dy - 0.15,
                f"{r['avg_distance_km']:.1f} km  |  ${r['avg_collected_per_trip']:.2f}/trip"
                f"  |  {r['completed_trips']:,} trips", fontsize=8.8, color=INK_2, ha=ha, va="top")
    # reference line with the Model-B distance slope through the grand mean
    gx = np.mean(xs)
    gy = np.mean(ys)
    line_x = np.array([11, 25])
    ax.plot(line_x, gy + slope * (line_x - gx), color=AXIS, lw=1.2, zorder=2)
    ax.text(18.2, gy + slope * (18 - gx) - 1.6,
            f"Model B distance slope: +${slope:.2f} per km", fontsize=9, color=INK_2,
            ha="left", va="top")
    ax.set_xlim(8, 28)
    ax.set_ylim(18, 54)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"${v:,.0f}"))
    ax.set_xlabel("Average trip distance (km)")
    ax.set_ylabel("Average collected revenue per trip (US $)")
    ax.grid(axis="both", zorder=0)
    _titles(fig,
            "Longer average trips mean more revenue per trip",
            "City averages for completed trips. Bubble area = completed-trip volume. "
            "Grey line = Model B slope through the 4-city mean.")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 4 - city coefficients, Models A / B / C, with 95% CIs
# -----------------------------------------------------------------------------
def chart_coefficients(models: list[tuple[str, dict]], city_terms: list[str],
                       path: Path) -> str:
    """models = [(label, model_dict), ...] drawn top-to-bottom within each city."""
    styles = [  # (line colour, face colour)  - neutral inks, never city colours
        (MODEL_A_COLOR, SURFACE),
        ("#666666", "#666666"),
        (MODEL_B_COLOR, MODEL_B_COLOR),
    ]

    def lookup(model, term):
        return next(c for c in model["coefficients"] if c["term"] == term)

    fig = plt.figure(figsize=(10.5, 6.4))
    ax = fig.add_axes([0.15, 0.2, 0.8, 0.6])
    y = np.arange(len(city_terms))[::-1] * 1.25
    offsets = np.linspace(0.3, -0.3, len(models))
    for yi, term in zip(y, city_terms):
        for (label, m), off, (lc, fc) in zip(models, offsets, styles):
            c = lookup(m, term)
            ax.plot([c["ci_low"], c["ci_high"]], [yi + off] * 2, color=lc, lw=2,
                    solid_capstyle="round", zorder=3)
            ax.scatter(c["coef"], yi + off, s=80, facecolor=fc, edgecolor=lc if fc == SURFACE
                       else SURFACE, linewidth=2, zorder=4)
            ax.text(max(c["ci_high"], c["coef"]) + 0.45, yi + off,
                    f"{_signed_dollars(c['coef'])}  (p {fmt_p(c['p'])})", ha="left", va="center",
                    fontsize=8.8, color=INK if lc == MODEL_B_COLOR else INK_2)
    ax.axvline(0, color=AXIS, lw=1, zorder=1)
    labels = [t.replace("city_", "") for t in city_terms]
    ax.set_yticks(y, labels, fontsize=11.5, color=INK)
    ax.set_ylim(y.min() - 0.6, y.max() + 0.6)
    ax.set_xlim(-3, 21)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: _signed_dollars(v, 0)))
    ax.set_xlabel("Difference in collected revenue per trip vs. Chicago (US $), 95% CI")
    ax.grid(axis="x", zorder=0)
    ax.spines["left"].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", color=lc, markerfacecolor=fc,
                          markeredgewidth=2, markersize=8, lw=2) for lc, fc in styles[:len(models)]]
    fig.legend(handles, [f"{label}  (R\u00b2 = {m['r2']:.3f})" for label, m in models],
               loc="lower left", bbox_to_anchor=(0.03, 0.06), ncol=len(models), fontsize=9.3,
               columnspacing=1.6)
    _titles(fig,
            "Once distance and surge are controlled, city premiums almost disappear",
            "OLS city coefficients (Chicago = baseline). Whiskers = 95% confidence intervals "
            "(hand-computed, classical SE).",
            note="Source: RideShare.db | n = "
                 f"{models[0][1]['n']:,} completed trips | OLS fitted by normal equations, "
                 "t-based p-values computed by hand")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 5 - predicted vs actual on the held-out 20% test set (faceted by city)
# -----------------------------------------------------------------------------
def chart_pred_vs_actual(test_city: np.ndarray, y_true: np.ndarray, y_pred: np.ndarray,
                         metrics: dict, cities: list[str], model_name: str, path: Path) -> str:
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 8.6), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.09, right=0.97, top=0.82, bottom=0.11, hspace=0.28, wspace=0.1)
    lim = max(y_true.max(), y_pred.max()) * 1.03
    for ax, city in zip(axes.ravel(), cities):
        m = test_city == city
        yt, yp = y_true[m], y_pred[m]
        ax.plot([0, lim], [0, lim], color=AXIS, lw=1.1, zorder=2)
        ax.scatter(yp, yt, s=9, color=CITY_COLORS[city], alpha=0.45, linewidth=0, zorder=3)
        rmse = float(np.sqrt(np.mean((yt - yp) ** 2)))
        ax.set_title(f"{city}", loc="left", fontsize=12, fontweight="bold", color=INK)
        ax.text(0.03, 0.95, f"n = {m.sum():,}\nRMSE = ${rmse:.2f}", transform=ax.transAxes,
                va="top", fontsize=9, color=INK_2)
        n_zero = int((yt == 0).sum())
        if n_zero:
            zx = float(np.median(yp[yt == 0]))      # point at the middle of the $0 row
            ax.annotate(f"{n_zero} failed/refunded payments\ncollected $0", xy=(zx, 0),
                        xytext=(lim * 0.45, lim * 0.2), fontsize=8.5, color=INK_2,
                        arrowprops=dict(arrowstyle="-", color=AXIS, lw=0.9))
        ax.set_xlim(-3, lim)
        ax.set_ylim(-3, lim)
        ax.grid(zorder=0)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"${v:,.0f}"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"${v:,.0f}"))
    fig.supxlabel(f"Predicted collected revenue, Model {model_name} (US $)", color=INK_2, fontsize=10.5,
                  y=0.055)
    fig.supylabel("Actual collected revenue (US $)", color=INK_2, fontsize=10.5, x=0.015)
    _titles(fig,
            f"Model {model_name} predicts unseen trips with test R² = {metrics['r2']:.3f}",
            f"Held-out 20% test set (n = {metrics['n']:,}, seed 42). "
            f"Test RMSE = ${metrics['rmse']:.2f}. Grey line = perfect prediction.")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 6 - payment-failure and cancellation rates with 95% CIs
# -----------------------------------------------------------------------------
def chart_rates(rates: list[dict], chi_pay: dict, chi_can: dict, path: Path) -> str:
    fig = plt.figure(figsize=(12, 5.8))
    panels = [
        ("fail_rate", "fail_ci", "Payment failed or refunded", chi_pay,
         "% of completed trips"),
        ("cancel_rate", "cancel_ci", "Trip cancelled", chi_can,
         "% of completed + cancelled trips"),
    ]
    order = sorted(rates, key=lambda r: r["city"], reverse=True)  # Chicago on top
    for i, (key, ci_key, label, chi, xlabel) in enumerate(panels):
        ax = fig.add_axes([0.12 + i * 0.46, 0.2, 0.36, 0.55])
        y = np.arange(len(order))
        vals = [r[key] * 100 for r in order]
        overall = chi["col_totals"][1] / chi["n"] * 100
        ax.axvline(overall, color=AXIS, lw=1.1, zorder=1)
        ax.text(overall, len(order) - 0.45, f"all cities {overall:.1f}%", fontsize=8.5,
                color=INK_2, ha="center", va="bottom")
        for yi, r, v in zip(y, order, vals):
            lo, hi = r[ci_key][0] * 100, r[ci_key][1] * 100
            ax.plot([lo, hi], [yi, yi], color=CITY_COLORS[r["city"]], lw=2.4,
                    solid_capstyle="round", zorder=3)
            ax.scatter(v, yi, s=90, color=CITY_COLORS[r["city"]], edgecolor=SURFACE,
                       linewidth=2, zorder=4)
            ax.text(hi + 0.08 * (1 if key == "fail_rate" else 2.2), yi, f"{v:.1f}%",
                    va="center", fontsize=9.5, color=INK)
        ax.set_yticks(y, [r["city"] for r in order] if i == 0 else [""] * len(order),
                      fontsize=11, color=INK)
        ax.set_ylim(-0.6, len(order) - 0.1)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"{v:.1f}%"))
        ax.set_xlabel(f"{xlabel}, 95% Wilson CI")
        ax.grid(axis="x", zorder=0)
        ax.spines["left"].set_visible(False)
        verdict = "significant" if chi["p"] < 0.05 else "not significant"
        ax.set_title(label, loc="left", fontsize=12, fontweight="bold", color=INK, pad=24)
        ax.text(0, 1.03, f"Cramér's V = {chi['cramers_v']:.3f}  |  χ² = {chi['chi2']:.2f}, "
                f"df = {chi['df']}, p = {chi['p']:.3f} ({verdict} at α = 0.05)",
                transform=ax.transAxes, fontsize=9, color=INK_2, va="bottom")
        lo_all = min(r[ci_key][0] for r in order) * 100
        hi_all = max(r[ci_key][1] for r in order) * 100
        pad = (hi_all - lo_all) * 0.25
        ax.set_xlim(lo_all - pad, hi_all + pad * 1.6)
    both_ns = chi_pay["p"] >= 0.05 and chi_can["p"] >= 0.05
    title = ("Payment failures and cancellations look similar across cities"
             if both_ns else
             "Payment-failure and cancellation rates by city")
    _titles(fig, title,
            "Rates with hand-computed 95% Wilson intervals; chi-square tests of independence "
            "(city x outcome). Grey line = all-city rate.",
            note="Source: RideShare.db (read-only) | left: completed trips | right: completed + "
                 "cancelled trips (in_progress excluded)")
    return _save(fig, path)


def fmt_p(p: float) -> str:
    """Readable p-value: '<0.0001' for tiny values, otherwise 4 decimals."""
    return "< 0.0001" if p < 1e-4 else f"= {p:.4f}"


# -----------------------------------------------------------------------------
# Chart 7 - residuals vs fitted, Model B vs Model C
# -----------------------------------------------------------------------------
def _binned_mean(x: np.ndarray, y: np.ndarray, n_bins: int = 30):
    """Mean of y within equal-count bins of x (a simple trend line for residuals)."""
    order = np.argsort(x)
    chunks = np.array_split(order, n_bins)
    return (np.array([x[c].mean() for c in chunks]), np.array([y[c].mean() for c in chunks]))


def chart_residuals(resid: dict, r2: dict, path: Path) -> str:
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.9), sharey=True)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.76, bottom=0.2, wspace=0.08)
    for ax, key, title in ((axes[0], "B", "Model B: straight-line distance + surge"),
                           (axes[1], "C", "Model C: + distance \u00d7 surge interaction")):
        fitted, res = resid[key]
        ax.scatter(fitted, res, s=5, color="#9c9c9c", alpha=0.25, linewidth=0, zorder=2)
        bx, by = _binned_mean(fitted, res)
        ax.plot(bx, by, color=INK, lw=2, solid_capstyle="round", zorder=4)
        ax.axhline(0, color=AXIS, lw=1.1, zorder=3)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK, pad=22)
        ax.text(0, 1.025, f"R\u00b2 = {r2[key]:.3f}  |  residual SD ${res.std():.2f}",
                transform=ax.transAxes, fontsize=9, color=INK_2, va="bottom")
        ax.set_xlabel("Fitted collected revenue (US $)")
        ax.grid(zorder=0)
        ax.set_ylim(-110, 110)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"${v:,.0f}"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: _signed_dollars(v, 0)))
    axes[0].set_ylabel("Residual = actual \u2212 fitted (US $)")
    handles = [plt.Line2D([], [], marker="o", lw=0, color="#9c9c9c", markersize=5),
               plt.Line2D([], [], color=INK, lw=2)]
    fig.legend(handles, ["One completed trip", "Average residual (30 equal-size bins)"],
               loc="lower left", bbox_to_anchor=(0.03, 0.065), ncol=2, fontsize=9.5)
    _titles(fig,
            "Adding the distance \u00d7 surge interaction removes the curved residual pattern",
            "Surge multiplies the whole fare, so a straight-line model under-predicts long, surged "
            "trips. The diagonal streak = failed/refunded payments (actual $0, so residual = \u2212fitted).")
    return _save(fig, path)


# -----------------------------------------------------------------------------
# Chart 8 - revenue per trip by distance band, per city
# -----------------------------------------------------------------------------
MIN_BAND_N = 30  # hide distance-band cells with too few trips to give a stable average


def chart_distance_bands(bands: list[dict], path: Path) -> str:
    hidden = [b for b in bands if b["completed_trips"] < MIN_BAND_N]
    bands = [b for b in bands if b["completed_trips"] >= MIN_BAND_N]
    fig = plt.figure(figsize=(11, 6.2))
    ax = fig.add_axes([0.09, 0.2, 0.86, 0.6])
    cities = sorted({b["city"] for b in bands})
    labels = sorted({(b["band_start_km"], b["distance_band_km"]) for b in bands})
    pos = {start: i for i, (start, _lab) in enumerate(labels)}
    for city in cities:
        rows = sorted((b for b in bands if b["city"] == city), key=lambda b: b["band_start_km"])
        x = [pos[b["band_start_km"]] for b in rows]
        yv = [b["avg_collected_per_trip"] for b in rows]
        ax.plot(x, yv, color=CITY_COLORS[city], lw=2, solid_capstyle="round", zorder=3,
                label=city)
        ax.scatter(x, yv, s=42, color=CITY_COLORS[city], edgecolor=SURFACE, linewidth=1.6,
                   zorder=4)
    ax.set_xticks(range(len(labels)), [lab for _s, lab in labels], fontsize=10, color=INK)
    ax.set_xlabel("Trip distance band (km)")
    ax.set_ylabel("Average collected revenue per trip (US $)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _p: f"${v:,.0f}"))
    ax.set_ylim(0, None)
    ax.grid(axis="y", zorder=0)
    ax.spines["left"].set_visible(False)
    fig.legend(*ax.get_legend_handles_labels(), loc="lower left", bbox_to_anchor=(0.03, 0.065),
               ncol=4, fontsize=10)
    _titles(fig,
            "A trip of the same length earns about the same in every city",
            "Average collected revenue per completed trip within 5 km distance bands. "
            "The four city lines overlap: one fare formula, different trip-length mix.",
            note=SOURCE_NOTE + (f" | cells with < {MIN_BAND_N} trips hidden: "
                                + ", ".join(f"{b['city']} {b['distance_band_km']} km "
                                            f"(n = {b['completed_trips']})" for b in hidden)
                                if hidden else ""))
    return _save(fig, path)


def make_all_charts(res: dict, chart_dir: Path) -> list[str]:
    """Draw every chart from the results dictionary built in analysis.py."""
    _setup_style()
    chart_dir.mkdir(parents=True, exist_ok=True)
    cities = [r["city"] for r in sorted(res["city_summary"], key=lambda r: r["city"])]
    slope = next(c["coef"] for c in res["model_b"]["coefficients"] if c["term"] == "distance_km")
    final = res["final_model"]
    models = [("Model A: city only", res["model_a"]),
              ("Model B: + distance + surge", res["model_b"]),
              ("Model C: + distance \u00d7 surge", res["model_c"])]
    paths = [
        chart_revenue_by_city(res["city_summary"], chart_dir / "01_revenue_by_city.png"),
        chart_decomposition(res["city_summary"], res["decomposition_vs_top"],
                            res["top_city"], chart_dir / "02_gap_decomposition.png"),
        chart_distance_vs_revenue(res["city_summary"], slope,
                                  chart_dir / "03_distance_vs_revenue_per_trip.png"),
        chart_coefficients(models, res["city_terms"],
                           chart_dir / "04_city_coefficients_by_model.png"),
        chart_pred_vs_actual(res["_test"]["city"], res["_test"]["y_true"],
                             res["_test"]["y_pred"], res["test_metrics"][final], cities, final,
                             chart_dir / "05_predicted_vs_actual_test.png"),
        chart_rates(res["rates"], res["chi2_payment"], res["chi2_cancel"],
                    chart_dir / "06_failure_and_cancellation_rates.png"),
        chart_residuals(res["_resid"], {"B": res["model_b"]["r2"], "C": res["model_c"]["r2"]},
                        chart_dir / "07_residuals_model_b_vs_c.png"),
        chart_distance_bands(res["distance_bands"], chart_dir / "08_revenue_by_distance_band.png"),
    ]
    return paths
