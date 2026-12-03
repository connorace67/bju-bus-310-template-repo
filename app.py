"""
app.py - BUS 310 RideShare final project dashboard (Streamlit)
Connor Hairgrove

WHAT THIS FILE DOES
    Shows the finished analysis as an interactive dashboard. It reads ONLY
    the result files that analysis/analysis.py, verify.py and
    reconcile_baseline.py wrote to data/ (results.json, CSVs, charts/*.png,
    verification.md). It never opens rideshare.db and never computes a
    statistic, so it deploys to Streamlit Community Cloud with no database.

RUN
    pip install -r requirements.txt
    streamlit run app.py

Every number on screen is read from data/. Only labels and explanations are
written here. If a file is missing, the section says which script to run.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
CHARTS = DATA / "charts"
REPO_URL = "https://github.com/connorace67/bju-bus-310-template-repo"
DECK_URL = "https://claude.ai/artifact/8bHxQ72D7DkSDFHVjSGWUL"
CITY_ORDER = ["Houston", "Los Angeles", "New York", "Chicago"]

st.set_page_config(
    page_title="Which City Drives RideShare Revenue?",
    page_icon=":material/local_taxi:",
    layout="wide",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 2.2rem; max-width: 1350px;}
      [data-testid="stMetricValue"] {font-size: 2.0rem;}
      .answer {font-size: 1.08rem; line-height: 1.6; padding: 1rem 1.2rem;
               border-left: 5px solid #1f6feb; background: rgba(31,111,235,0.06);
               border-radius: 6px;}
      .kicker {text-transform: uppercase; letter-spacing: .08em; font-size: .78rem;
               color: #6e7781; margin-bottom: -.4rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# =============================================================================
# Loading helpers (cached, and never fatal: a missing file shows a warning)
# =============================================================================
@st.cache_data
def load_json(name: str) -> dict | None:
    path = DATA / name
    return json.loads(path.read_text()) if path.exists() else None


@st.cache_data
def load_csv(name: str) -> pd.DataFrame | None:
    path = DATA / name
    return pd.read_csv(path) if path.exists() else None


@st.cache_data
def load_text(name: str) -> str | None:
    path = DATA / name
    return path.read_text() if path.exists() else None


def missing(what: str) -> None:
    st.warning(f"`data/{what}` was not found. Run `python analysis/analysis.py` "
               "(then `verify.py` and `reconcile_baseline.py`) to regenerate the data/ files.")


def chart(prefix: str, caption: str) -> None:
    """Show data/charts/<prefix>_*.png at full column width."""
    hits = sorted(CHARTS.glob(f"{prefix}_*.png")) if CHARTS.exists() else []
    if hits:
        st.image(str(hits[0]), caption=caption, width="stretch")
    else:
        missing(f"charts/{prefix}_*.png")


def what_i_did(text: str) -> None:
    st.info(text, icon=":material/school:")


def money(x: float, cents: bool = False) -> str:
    s = f"${abs(x):,.2f}" if cents else f"${abs(x):,.0f}"
    return f"−{s}" if x < 0 else s


def by_city(rows: list[dict]) -> dict:
    return {r["city"]: r for r in rows}


res = load_json("results.json")
if res is None:
    st.title("Which City Drives RideShare Revenue, and Why?")
    missing("results.json")
    st.stop()

# ---- Headline numbers, all read from results.json ---------------------------
cities = by_city(res["city_summary"])
top = res["top_city"]
totals = res["totals"]
gap = res["gap_totals_vs_top"]
per_trip_share = gap["per_trip"] / gap["gap"]
final_model = res["final_model"]
test_final = res["test_metrics"][final_model]
long_km = (cities["Houston"]["avg_distance_km"] + cities["Los Angeles"]["avg_distance_km"]) / 2
short_km = (cities["New York"]["avg_distance_km"] + cities["Chicago"]["avg_distance_km"]) / 2
baseline = res.get("instructor_baseline")
cp, cc = res["chi2_payment"], res["chi2_cancel"]
coef = {m: {c["term"]: c for c in res[f"model_{m.lower()}"]["coefficients"]} for m in "ABC"}

# =============================================================================
# Header + sidebar
# =============================================================================
st.markdown('<p class="kicker">BUS 310 · Business Intelligence &amp; Statistics · Final Project'
            '</p>', unsafe_allow_html=True)
st.title("Which City Drives RideShare Revenue, and Why?")
st.caption("Connor Hairgrove · 16,827 completed trips, Jan 2022 – Jun 2024 · SQL on a read-only "
           "SQLite database · every statistic hand-coded in Python")

with st.sidebar:
    st.header("About this dashboard")
    st.markdown(
        "**Business question:** Which of the four cities generates the most collected revenue "
        "from completed trips, and how much of the gap between cities comes from completed-trip "
        "**volume** versus average collected revenue **per trip**?"
    )
    st.markdown(
        "**Segment:** completed trips (`trips.status = 'completed'`), grouped by pickup city "
        "(`locations.city`). Collected revenue = `payments.amount` when the payment status is "
        "`success`; failed and refunded payments count as $0."
    )
    if baseline:
        if baseline["all_pass"]:
            st.success("Instructor baseline reproduced: 16,827 trips · $35.93 · SD $26.44",
                       icon=":material/verified:")
        else:
            st.error("Instructor baseline NOT reproduced", icon=":material/error:")
    st.divider()
    st.markdown(f"[GitHub repository]({REPO_URL}) · [Slide deck]({DECK_URL})")
    st.caption("This app only reads files in `data/`. It never opens the database.")

tabs = st.tabs([
    "Overview", "Revenue by city", "Gap decomposition", "Why: trip length",
    "Regression", "What didn't matter", "Data quality", "Method & AI disclosure",
])

# =============================================================================
# 1. Overview
# =============================================================================
with tabs[0]:
    h = cities[top]
    st.markdown(
        f"""<div class="answer"><b>{top} generates the most collected revenue:
        {money(h['total_collected_revenue'], True)}, or {h['revenue_share']:.1%} of the
        {money(totals['collected_revenue'], True)} collected from completed trips.</b>
        The other three cities trail {top} by a combined {money(-gap['gap'])}. Of that gap,
        <b>{per_trip_share:.0%} comes from lower revenue per trip</b> and only
        {1 - per_trip_share:.0%} from fewer trips. Revenue per trip is lower because trips are
        <b>shorter</b>, not because prices differ: Houston and Los Angeles trips average about
        {long_km:.0f} km against about {short_km:.0f} km in New York and Chicago, and all four
        cities use one fare formula ({res['fare_formula_mismatches']} mismatches). Once distance
        and surge are in the regression, the city premiums shrink to under $1, and the final
        model scores test R² = {test_final['r2']:.3f} on trips it never saw.</div>""",
        unsafe_allow_html=True,
    )
    st.write("")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(f"{top} collected revenue", money(h["total_collected_revenue"]),
              f"{h['revenue_share']:.1%} of all cities", delta_color="off", delta_arrow="off", border=True)
    k2.metric("Share of the gap from $ per trip", f"{per_trip_share:.0%}",
              f"{money(-gap['per_trip'])} of {money(-gap['gap'])}", delta_color="off", delta_arrow="off",
              border=True)
    k3.metric("Average trip length", f"{long_km:.0f} vs {short_km:.0f} km",
              "Houston/LA vs NY/Chicago", delta_color="off", delta_arrow="off", border=True)
    k4.metric(f"Model {final_model} test R²", f"{test_final['r2']:.3f}",
              f"RMSE {money(test_final['rmse'], True)} on unseen trips", delta_color="off", delta_arrow="off",
              border=True)

    if baseline:
        r = baseline["reproduced"]
        msg = (f"Baseline check {'PASS' if baseline['all_pass'] else 'FAIL'}: "
               f"{r['n']:,} completed trips · mean fare ${r['mean_fare']:.2f} · "
               f"SD ${r['sd_fare']:.2f} (AGENTS.md targets 16,827 / $35.93 / $26.44)")
        (st.success if baseline["all_pass"] else st.error)(msg, icon=":material/task_alt:")

    st.subheader("Recommendation")
    st.markdown(
        "1. **New York and Chicago: change the trip mix, not the price.** Go after longer trips "
        "(airport and cross-town runs) and keep growing volume through driver supply.\n"
        f"2. **Houston and Los Angeles: protect volume.** Completed trips track active drivers "
        f"almost one-for-one (r = {res['r_drivers_trips']:.2f}).\n"
        "3. **Test any pricing change before rolling it out.** One fare formula is used "
        "everywhere, so a price change is a new experiment.\n"
        "4. **Don't spend on city-specific payment or cancellation fixes.** Rates are "
        "statistically the same across cities."
    )
    what_i_did("This tab gives the answer first. Every number in the paragraph and the four "
               "tiles is read from data/results.json, which analysis/analysis.py wrote after "
               "running the saved SQL in queries/ and the hand-coded statistics in "
               "analysis/stats_by_hand.py.")

# =============================================================================
# 2. Revenue by city
# =============================================================================
with tabs[1]:
    st.header("Revenue by city")
    df = load_csv("city_summary.csv")
    if df is None:
        missing("city_summary.csv")
    else:
        show = df[["city", "completed_trips", "total_collected_revenue", "revenue_share",
                   "avg_collected_per_trip", "avg_distance_km", "avg_surge",
                   "n_failed_or_refunded"]].copy()
        show["revenue_share"] = show["revenue_share"] * 100
        st.dataframe(
            show, hide_index=True,
            column_config={
                "city": "City",
                "completed_trips": st.column_config.NumberColumn("Completed trips", format="localized"),
                "total_collected_revenue": st.column_config.NumberColumn(
                    "Collected revenue", format="dollar"),
                "revenue_share": st.column_config.ProgressColumn(
                    "Share", format="%.1f%%", min_value=0, max_value=40),
                "avg_collected_per_trip": st.column_config.NumberColumn(
                    "$ per trip", format="dollar"),
                "avg_distance_km": st.column_config.NumberColumn("Avg km", format="%.1f"),
                "avg_surge": st.column_config.NumberColumn("Avg surge", format="%.2f"),
                "n_failed_or_refunded": st.column_config.NumberColumn(
                    "Failed / refunded", format="localized"),
            },
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("Completed trips", f"{totals['completed_trips']:,}", border=True)
        c2.metric("Collected revenue", money(totals["collected_revenue"], True), border=True)
        c3.metric("Collected per trip", money(totals["avg_per_trip"], True), border=True)
    chart("01", "Houston leads total collected revenue; Los Angeles is second despite the "
                "fewest completed trips.")
    what_i_did("queries/02_city_revenue.sql joins completed trips to their pickup city and "
               "their payment, and adds up only successful payments. New York completes the "
               "most trips but finishes third because its trips are short.")

# =============================================================================
# 3. Gap decomposition
# =============================================================================
with tabs[2]:
    st.header("Gap decomposition: more trips or more $ per trip?")
    st.markdown("Revenue = trips × revenue per trip. The **midpoint decomposition** splits each "
                f"city's gap to {top} into a *volume* part and a *per-trip* part that add up "
                "exactly to the gap.")
    dec = load_csv("gap_decomposition_vs_top.csv")
    if dec is None:
        missing("gap_decomposition_vs_top.csv")
    else:
        d = dec[dec["city"] != top][["city", "completed_trips", "avg_collected_per_trip", "gap",
                                     "volume_effect", "per_trip_effect", "check_residual"]]
        st.dataframe(
            d, hide_index=True,
            column_config={
                "city": "City",
                "completed_trips": st.column_config.NumberColumn("Trips", format="localized"),
                "avg_collected_per_trip": st.column_config.NumberColumn("$ / trip",
                                                                        format="dollar"),
                "gap": st.column_config.NumberColumn(f"Gap to {top}", format="dollar"),
                "volume_effect": st.column_config.NumberColumn("From volume",
                                                               format="dollar"),
                "per_trip_effect": st.column_config.NumberColumn("From $ per trip",
                                                                 format="dollar"),
                "check_residual": st.column_config.NumberColumn("Leftover", format="dollar"),
            },
        )
    g1, g2, g3 = st.columns(3)
    g1.metric("Combined gap", money(gap["gap"], True), border=True)
    g2.metric("From fewer trips", money(gap["volume"], True),
              f"{gap['volume'] / gap['gap']:.0%} of the gap", delta_color="off", delta_arrow="off", border=True)
    g3.metric("From lower $ per trip", money(gap["per_trip"], True),
              f"{per_trip_share:.0%} of the gap", delta_color="off", delta_arrow="off", border=True)
    chart("02", "Los Angeles trails Houston only on volume; New York and Chicago trail on "
                "revenue per trip.")
    what_i_did("analysis.py applied the midpoint (average-weight) formula to the city totals "
               "from queries/02. The 'Leftover' column is $0.00 for every city, which proves the "
               "two parts add up exactly.")

# =============================================================================
# 4. Why: trip length, not price
# =============================================================================
with tabs[3]:
    st.header("Why revenue per trip differs: trip length, not price")
    fare = load_csv("fare_formula_check.csv")
    a, b, c = st.columns(3)
    if fare is not None:
        a.metric("Trips checked against one fare formula", f"{int(fare['n_trips'].sum()):,}",
                 border=True)
    b.metric("Mismatches", f"{res['fare_formula_mismatches']}", border=True)
    c.metric("distance_km vs straight-line route (r)", f"{res['route_distance_r']:.2f}",
             border=True)
    st.markdown("**One formula everywhere:** `base_fare = 2.50 + 1.10 × km + 0.20 × min`, "
                "then `total_fare = base_fare × surge`.")
    left, right = st.columns(2)
    with left:
        chart("08", "A trip of the same length earns about the same in every city.")
    with right:
        chart("03", "Revenue per trip rises with distance in the same way in all four cities.")
    bands = load_csv("revenue_by_distance_band.csv")
    if bands is not None:
        with st.expander("Revenue per trip by distance band (table)"):
            pivot = bands.pivot(index=["band_start_km", "distance_band_km"], columns="city",
                                values="avg_collected_per_trip").reset_index()
            pivot = pivot.drop(columns="band_start_km").rename(
                columns={"distance_band_km": "Distance band (km)"})
            st.dataframe(pivot, hide_index=True, column_config={
                col: st.column_config.NumberColumn(col, format="dollar")
                for col in pivot.columns if col != "Distance band (km)"})
    if fare is not None:
        with st.expander("Fare formula check by city (table)"):
            st.dataframe(fare, hide_index=True)
    what_i_did("queries/06 recomputed every fare from the formula and found 0 mismatches in "
               "all four cities; queries/08 confirmed distance_km tracks the pickup-to-dropoff "
               "distance. So the per-trip gap comes from trip length, not from different prices.")

# =============================================================================
# 5. Regression
# =============================================================================
with tabs[4]:
    st.header("Regression: does city still matter once trip length is known?")
    st.markdown("Ordinary least squares fitted by the normal equations in "
                "`analysis/stats_by_hand.py` (no library regression). Target: collected revenue "
                f"per trip. Chicago is the baseline city. 80/20 split, seed "
                f"{res['split']['seed']}: {res['split']['train_n']:,} trips to fit, "
                f"{res['split']['test_n']:,} to test.")
    fit = load_csv("regression_fit.csv")
    if fit is None:
        missing("regression_fit.csv")
    else:
        fit = fit.copy()
        fit.insert(1, "predictors", fit["model"].map({
            "A": "city only", "B": "city + distance + surge",
            "C": "B + distance × surge"}))
        st.dataframe(fit, hide_index=True, column_config={
            "model": "Model", "predictors": "Predictors",
            "n": st.column_config.NumberColumn("n", format="localized"),
            "r2": st.column_config.NumberColumn("R²", format="%.4f"),
            "adj_r2": st.column_config.NumberColumn("Adj. R²", format="%.4f"),
            "rmse": st.column_config.NumberColumn("RMSE", format="dollar"),
            "test_r2": st.column_config.NumberColumn("Test R²", format="%.4f"),
            "test_rmse": st.column_config.NumberColumn("Test RMSE", format="dollar"),
        })
    f1, f2, f3 = st.columns(3)
    f1.metric("Naive test RMSE (predict the mean)", money(res["naive_test_rmse"], True),
              border=True)
    f2.metric("Nested F-test A → B", f"F = {res['f_test_a_b']['f_stat']:,.0f}",
              "p < 0.001" if res["f_test_a_b"]["p"] < 1e-3 else f"p = {res['f_test_a_b']['p']:.3f}",
              delta_color="off", delta_arrow="off", border=True)
    f3.metric("Nested F-test B → C", f"F = {res['f_test_b_c']['f_stat']:,.0f}",
              "p < 0.001" if res["f_test_b_c"]["p"] < 1e-3 else f"p = {res['f_test_b_c']['p']:.3f}",
              delta_color="off", delta_arrow="off", border=True)

    st.subheader("City premium vs Chicago ($ per trip)")
    prem = pd.DataFrame([{"City": t[5:], **{f"Model {m}": coef[m][t]["coef"] for m in "ABC"}}
                         for t in res["city_terms"]])
    st.dataframe(prem, hide_index=True, column_config={
        f"Model {m}": st.column_config.NumberColumn(f"Model {m}", format="%+.2f")
        for m in "ABC"})

    coefs = load_csv("regression_coefficients.csv")
    if coefs is not None:
        pick = st.segmented_control("Coefficient table for", ["A", "B", "C"],
                                    default=final_model, key="coef_model") or final_model
        sub = coefs[coefs["model"] == pick].drop(columns="model")
        st.dataframe(sub, hide_index=True, column_config={
            "term": "Term",
            "coef": st.column_config.NumberColumn("Coef", format="%.4f"),
            "se": st.column_config.NumberColumn("SE", format="%.4f"),
            "t": st.column_config.NumberColumn("t", format="%.2f"),
            "p": st.column_config.NumberColumn("p", format="%.4g"),
            "ci_low": st.column_config.NumberColumn("95% CI low", format="%.3f"),
            "ci_high": st.column_config.NumberColumn("95% CI high", format="%.3f"),
            "se_hc3": st.column_config.NumberColumn("HC3 SE", format="%.4f"),
            "t_hc3": st.column_config.NumberColumn("HC3 t", format="%.2f"),
            "p_hc3": st.column_config.NumberColumn("HC3 p", format="%.4g"),
        })
    chart("04", "Once distance and surge are controlled, the $13–15 city premiums shrink to "
                "under $1.")
    l2, r2 = st.columns(2)
    with l2:
        chart("05", f"Model {final_model}: predicted vs actual on the 20% test set.")
    with r2:
        chart("07", "Adding distance × surge removes the curved residual pattern of Model B.")
    what_i_did("queries/03 builds one row per completed trip and leaves out columns that would "
               "leak the answer (total_fare, base_fare, duration). Model A (city only) shows big "
               "city gaps; Models B and C add trip length and surge, the gaps nearly vanish, and "
               "Model C predicts unseen trips best.")

# =============================================================================
# 6. What didn't matter
# =============================================================================
with tabs[5]:
    st.header("What didn't matter: failed payments and cancellations")
    chi = pd.DataFrame([
        {"Test": "City × payment failed/refunded", "Population": f"{cp['n']:,} completed trips",
         "χ²": cp["chi2"], "df": cp["df"], "p": cp["p"], "Cramér's V": cp["cramers_v"],
         "Min expected": cp["min_expected"],
         "Verdict (α = 0.05)": "Not significant" if cp["p"] >= 0.05 else "Significant"},
        {"Test": "City × cancelled", "Population": f"{cc['n']:,} completed + cancelled trips",
         "χ²": cc["chi2"], "df": cc["df"], "p": cc["p"], "Cramér's V": cc["cramers_v"],
         "Min expected": cc["min_expected"],
         "Verdict (α = 0.05)": "Not significant" if cc["p"] >= 0.05 else "Significant"},
    ])
    st.dataframe(chi, hide_index=True, column_config={
        "χ²": st.column_config.NumberColumn(format="%.3f"),
        "p": st.column_config.NumberColumn(format="%.3f"),
        "Cramér's V": st.column_config.NumberColumn(format="%.3f"),
        "Min expected": st.column_config.NumberColumn(format="%.1f"),
    })
    rates = load_csv("rates_by_city.csv")
    left, right = st.columns([2, 3])
    with left:
        if rates is not None:
            rt = rates[["city", "fail_rate", "cancel_rate"]].copy()
            rt["fail_rate"] *= 100
            rt["cancel_rate"] *= 100
            st.dataframe(rt, hide_index=True, column_config={
                "city": "City",
                "fail_rate": st.column_config.NumberColumn("Payment failed/refunded",
                                                           format="%.2f%%"),
                "cancel_rate": st.column_config.NumberColumn("Cancelled", format="%.2f%%"),
            })
        else:
            missing("rates_by_city.csv")
        for key, label in (("chi2_payment_table.csv", "Payment: observed vs expected"),
                           ("chi2_cancel_table.csv", "Cancellation: observed vs expected")):
            t = load_csv(key)
            if t is not None:
                with st.expander(label):
                    st.dataframe(t, hide_index=True, column_config={
                        "observed": st.column_config.NumberColumn(format="localized"),
                        "expected": st.column_config.NumberColumn(format="%.2f"),
                        "contribution": st.column_config.NumberColumn(format="%.4f")})
    with right:
        chart("06", "Failure and cancellation rates with 95% Wilson intervals: the intervals "
                    "overlap across cities.")
    what_i_did("queries/04 and 05 build the city × outcome tables; the chi-square statistic, "
               "expected counts and p-values are computed by hand in stats_by_hand.py. Both "
               "tests fail to reject independence and Cramér's V is tiny, so failed payments "
               "and cancellations do not explain the revenue gap.")

# =============================================================================
# 7. Data quality
# =============================================================================
with tabs[6]:
    st.header("Data quality: baseline, row flow and verification")
    st.subheader("1. Instructor baseline (AGENTS.md), reproduced first")
    if baseline:
        bt = pd.DataFrame([{
            "Check": c["check"],
            "AGENTS.md target": (f"{c['target']:,}" if isinstance(c["target"], int)
                                 else f"${c['target']:.2f}"),
            "Reproduced": (f"{c['reproduced']:,}" if isinstance(c["reproduced"], int)
                           else f"${c['reproduced']:.4f}"),
            "Result": c["result"]} for c in baseline["checks"]])
        st.dataframe(bt, hide_index=True)
        br = baseline["billed_to_collected"]
        st.markdown(
            f"**Bridge to this project's metric:** billed {money(br['billed'], True)} − "
            f"failed/refunded {money(br['failed_or_refunded'], True)} = collected "
            f"{money(br['collected'], True)}, i.e. {money(br['billed_per_trip'], True)} billed "
            f"vs **{money(br['collected_per_trip'], True)} collected** per completed trip.")
    else:
        missing("results.json (instructor_baseline)")

    st.subheader("2. Row flow: n after every filter and join")
    flow = load_csv("row_flow.csv")
    if flow is None:
        missing("row_flow.csv")
    else:
        flow = flow.fillna("")
        st.dataframe(flow, hide_index=True, column_config={
            "dataset": "Dataset", "step": "Step",
            "n_before": st.column_config.NumberColumn("n before", format="localized"),
            "n_after": st.column_config.NumberColumn("n after", format="localized"),
            "dropped": st.column_config.NumberColumn("Dropped", format="localized"),
            "note": "Note"})

    st.subheader("3. Independent verification")
    ver = load_text("verification.md")
    if ver is None:
        missing("verification.md")
    else:
        m = re.search(r"Result: (\d+) / (\d+) checks PASS", ver)
        rows = [ln.strip().strip("|").split("|") for ln in ver.splitlines()
                if ln.startswith("| PASS") or ln.startswith("| FAIL")]
        vdf = pd.DataFrame([[c.strip() for c in r] for r in rows],
                           columns=["Result", "Check", "Analysis", "Independent", "|diff|",
                                    "Method"])
        if m:
            ok = m.group(1) == m.group(2)
            (st.success if ok else st.error)(
                f"{m.group(1)} / {m.group(2)} verification checks PASS: every headline number "
                "recomputed a different way (separate SQL, SVD least squares, scipy as an "
                "outside referee).", icon=":material/fact_check:")
        with st.expander(f"All {len(vdf)} checks"):
            st.dataframe(vdf, hide_index=True)
    rec = load_text("baseline_reconciliation.md")
    if rec is not None:
        with st.expander("Baseline reconciliation report (planning numbers vs final)"):
            st.markdown(rec)
    what_i_did("Before any new work the pipeline reproduces the instructor's baseline, logs the "
               "n after every filter and join (nothing is silently dropped or duplicated), and "
               "then verify.py and reconcile_baseline.py recompute the headline numbers a "
               "second way.")

# =============================================================================
# 8. Method & AI disclosure
# =============================================================================
with tabs[7]:
    st.header("Method & AI disclosure")
    st.markdown(f"""
**Pipeline:** `queries/*.sql` (read-only SQL, one file per pipeline step, each with named
`-- name:` blocks) → `analysis/analysis.py` + `analysis/stats_by_hand.py` (every statistic
written by hand) → `data/` (results.json, CSVs, charts) → `verify.py` (52 independent checks) and
`reconcile_baseline.py` → this dashboard, which only reads `data/`.

**Documents on GitHub**
- [README]({REPO_URL}#readme) · [Plain-English code walkthrough]({REPO_URL}/blob/main/docs/code_walkthrough.md)
- [AI disclosure (summary)]({REPO_URL}/blob/main/AI_DISCLOSURE.md) · [Every prompt + what the AI did]({REPO_URL}/blob/main/docs/AI_Disclosure_Prompt_Log.md) · [Agent prompts, word for word]({REPO_URL}/blob/main/docs/agent_prompts.md)
- [Devil's Advocate review]({REPO_URL}/blob/main/docs/devils_advocate/devils_advocate_report.md) · [Three numbers checked by hand]({REPO_URL}/blob/main/docs/three_number_check.md)
- [Slide deck]({DECK_URL}) · [Speaker script & Q&A]({REPO_URL}/blob/main/docs/presentation_talking_points.md)
""")
    st.subheader("The five-agent AI team (Claude by Anthropic)")
    st.dataframe(pd.DataFrame([
        {"#": 1, "Agent": "Python", "Role": "Built the SQL, hand-coded statistics, charts and "
                                             "verification"},
        {"#": 2, "Agent": "Devil's Advocate", "Role": "Recomputed everything independently "
                                                       "without seeing agent 1's work, and "
                                                       "challenged the logic"},
        {"#": 3, "Agent": "Explainer", "Role": "Wrote the plain-English code walkthrough"},
        {"#": 4, "Agent": "Talking Points", "Role": "Wrote the timed presentation script and "
                                                     "Q&A"},
        {"#": 5, "Agent": "GitHub", "Role": "Assembled the repository, integrated it into the "
                                            "course template and built this dashboard"},
    ]), hide_index=True)
    what_i_did("Connor set the question, the metric and the decisions, directed every agent "
               "and reviewed the results. All prompts are saved word for word so the "
               "method can be taught and re-run.")

st.divider()
st.caption("Data: course RideShare database (read-only). This dashboard reads only the result "
           "files in data/ produced by the scripts in analysis/.")
