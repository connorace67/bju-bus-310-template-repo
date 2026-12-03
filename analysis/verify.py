"""
verify.py
=========
BUS 310 Final Project - RideShare city revenue analysis

INDEPENDENT VERIFICATION of the headline numbers produced by analysis.py.
Each check recomputes a number a DIFFERENT way (different SQL, a different
algorithm, or an outside library) and compares it with data/results.json.

  (a) Houston total collected revenue  -> a separately written SQL query
                                          (sub-queries instead of JOINs)
  (b) Regression coefficients A/B/C    -> np.linalg.lstsq (SVD-based least
                                          squares, not the normal equations)
      SE / p-value machinery           -> scipy.stats.linregress on a simple
                                          one-predictor regression
      HC3 leverages                    -> QR decomposition instead of (X'X)^-1
  (c) Chi-square tests                 -> scipy.stats.chi2_contingency
  (d) One expected count               -> worked out by hand, step by step
  (e) Extra: hand p-value functions    -> scipy.stats distributions
      Extra: decomposition adds up     -> volume + per-trip == gap

scipy is used HERE ONLY, as an outside referee. The analysis itself
(analysis.py / stats_by_hand.py) never calls it.

RUN (after analysis.py):
    python -I analysis/verify.py [--db /path/to/rideshare.db]
OUTPUT: a PASS/FAIL table on screen and data/verification.md
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from scipy import stats  # outside tool - verification only

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stats_by_hand as sbh  # noqa: E402

PROJECT = HERE.parent
DEFAULT_DB = str(PROJECT / "rideshare.db")  # course DB committed at the repo root (read-only)

checks: list[dict] = []


def check(name: str, method: str, ours: float, theirs: float, tol: float) -> None:
    """Record one comparison. PASS if |ours - theirs| <= tol."""
    diff = abs(ours - theirs)
    checks.append({"check": name, "method": method, "analysis": ours, "independent": theirs,
                   "abs_diff": diff, "tol": tol, "result": "PASS" if diff <= tol else "FAIL"})


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DEFAULT_DB)
    args = ap.parse_args()

    res_path = PROJECT / "data" / "results.json"
    if not res_path.exists():
        sys.exit("Run analysis/analysis.py first (data/results.json is missing).")
    res = json.loads(res_path.read_text())

    conn = sqlite3.connect(f"{Path(args.db).resolve().as_uri()}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only = ON")

    # ------------------------------------------------------------------ (a)
    # Independent SQL: no JOINs, nested IN-subqueries, filter on payment
    # status first. Written separately from queries/02_city_revenue.sql.
    houston_sql = """
        SELECT SUM(amount)
        FROM   payments
        WHERE  status = 'success'
          AND  trip_id IN (SELECT trip_id FROM trips
                           WHERE  status = 'completed'
                             AND  pickup_location_id IN
                                  (SELECT location_id FROM locations WHERE city = 'Houston'))
    """
    houston_indep = conn.execute(houston_sql).fetchone()[0]
    houston_ours = next(r["total_collected_revenue"] for r in res["city_summary"]
                        if r["city"] == "Houston")
    check("Houston total collected revenue ($)", "separate SQL (sub-queries, no JOIN)",
          houston_ours, round(houston_indep, 2), 0.005)

    all_cities_indep = conn.execute("""
        SELECT SUM(p.amount) FROM payments p
        WHERE p.status = 'success'
          AND (SELECT status FROM trips t WHERE t.trip_id = p.trip_id) = 'completed'
    """).fetchone()[0]
    check("Total collected revenue, 4 cities ($)", "separate SQL (correlated sub-query)",
          res["totals"]["collected_revenue"], all_cities_indep, 0.01)

    # ------------------------------------------------------------------ (b)
    rows = conn.execute((PROJECT / "queries" / "03_regression_dataset.sql").read_text()
                        .split("-- name: regression_dataset")[1]).fetchall()
    city = np.array([r[1] for r in rows])
    dist = np.array([r[2] for r in rows], float)
    surge = np.array([r[3] for r in rows], float)
    y = np.array([r[4] for r in rows], float)
    dummies = [(city == c).astype(float) for c in ("Houston", "Los Angeles", "New York")]
    designs = {
        "A": np.column_stack([np.ones(len(y)), *dummies]),
        "B": np.column_stack([np.ones(len(y)), *dummies, dist, surge]),
        "C": np.column_stack([np.ones(len(y)), *dummies, dist, surge, dist * surge]),
    }
    for m, X in designs.items():
        beta_lstsq, *_ = np.linalg.lstsq(X, y, rcond=None)
        ours = res[f"model_{m.lower()}"]["coefficients"]
        for j, c in enumerate(ours):
            check(f"Model {m} coef: {c['term']}", "np.linalg.lstsq (SVD)", c["coef"],
                  float(beta_lstsq[j]), 1e-6)
        # R^2 via the squared correlation of y and y_hat (a different formula)
        r2_alt = float(np.corrcoef(y, X @ beta_lstsq)[0, 1] ** 2)
        check(f"Model {m} R^2", "corr(y, y_hat)^2", res[f"model_{m.lower()}"]["r2"], r2_alt, 1e-9)

    # SE and p-value machinery: simple regression y ~ distance with scipy.linregress
    lr = stats.linregress(dist, y)
    simple = sbh.ols(np.column_stack([np.ones(len(y)), dist]), y, ["intercept", "distance_km"])
    check("Simple OLS slope (y ~ distance)", "scipy.stats.linregress",
          simple["coefficients"][1]["coef"], lr.slope, 1e-9)
    check("Simple OLS slope SE", "scipy.stats.linregress", simple["coefficients"][1]["se"],
          lr.stderr, 1e-9)
    check("Simple OLS intercept SE", "scipy.stats.linregress", simple["coefficients"][0]["se"],
          lr.intercept_stderr, 1e-9)

    # Hand p-values for every Model B coefficient vs scipy's t distribution
    mb = res["model_b"]
    for c in mb["coefficients"]:
        check(f"Model B p-value: {c['term']}", "scipy.stats.t.sf",
              c["p"], float(2 * stats.t.sf(abs(c["t"]), mb["df_resid"])), 1e-9)

    # HC3 standard errors via a QR decomposition (leverage = row norms of Q^2)
    Xb = designs["B"]
    beta_b = np.linalg.lstsq(Xb, y, rcond=None)[0]
    e = y - Xb @ beta_b
    Q, R = np.linalg.qr(Xb)
    h = (Q ** 2).sum(axis=1)
    Rinv = np.linalg.inv(R)
    A = Rinv @ Q.T                       # = (X'X)^-1 X'
    V = (A * ((e / (1 - h)) ** 2)) @ A.T
    for j, c in enumerate(mb["coefficients"]):
        check(f"Model B HC3 SE: {c['term']}", "QR-based sandwich", c["se_hc3"],
              float(np.sqrt(V[j, j])), 1e-8)

    # ------------------------------------------------------------------ (c)
    for key, label in (("chi2_payment", "payment failure"), ("chi2_cancel", "cancellation")):
        obs = np.array(res[key]["observed"])
        chi2, p, dof, expected = stats.chi2_contingency(obs, correction=False)
        check(f"Chi-square stat ({label})", "scipy.stats.chi2_contingency", res[key]["chi2"],
              float(chi2), 1e-9)
        check(f"Chi-square p ({label})", "scipy.stats.chi2_contingency", res[key]["p"],
              float(p), 1e-9)
        check(f"Chi-square df ({label})", "scipy.stats.chi2_contingency", res[key]["df"],
              float(dof), 0)
        check(f"Min expected ({label})", "scipy.stats.chi2_contingency",
              res[key]["min_expected"], float(expected.min()), 1e-9)

    # ------------------------------------------------------------------ (d)
    # Expected count, Houston x Failed/refunded, BY HAND:
    #   E = (Houston completed trips) x (all failed/refunded) / (all completed)
    houston_n = conn.execute("""SELECT COUNT(*) FROM trips t JOIN locations l
        ON l.location_id = t.pickup_location_id
        WHERE t.status = 'completed' AND l.city = 'Houston'""").fetchone()[0]
    failed_n = conn.execute("""SELECT COUNT(*) FROM payments p JOIN trips t ON t.trip_id = p.trip_id
        WHERE t.status = 'completed' AND p.status IN ('failed','refunded')""").fetchone()[0]
    total_n = conn.execute("SELECT COUNT(*) FROM trips WHERE status = 'completed'").fetchone()[0]
    e_hand = houston_n * failed_n / total_n
    hand_text = f"{houston_n:,} x {failed_n:,} / {total_n:,} = {e_hand:.4f}"
    cities = [r["city"] for r in res["payment_rows"]]
    e_ours = res["chi2_payment"]["expected"][cities.index("Houston")][1]
    check("Expected count Houston x failed/refunded", f"by hand: {hand_text}", e_ours, e_hand, 1e-9)

    # ------------------------------------------------------------------ (e)
    check("Cramer's V (payment)", "sqrt(chi2 / n) from scipy chi2",
          res["chi2_payment"]["cramers_v"],
          float(np.sqrt(stats.chi2_contingency(np.array(res["chi2_payment"]["observed"]),
                                               correction=False)[0]
                        / res["chi2_payment"]["n"])), 1e-12)
    check("Nested F-test B->C p", "scipy.stats.f.sf", res["f_test_b_c"]["p"],
          float(stats.f.sf(res["f_test_b_c"]["f_stat"], res["f_test_b_c"]["df1"],
                           res["f_test_b_c"]["df2"])), 1e-12)
    for d in res["decomposition_vs_top"]:
        check(f"Decomposition adds up: {d['city']}", "volume + per-trip vs gap",
              d["volume_effect"] + d["per_trip_effect"], d["gap"], 1e-6)

    conn.close()

    # ------------------------------------------------------------------ report
    n_pass = sum(c["result"] == "PASS" for c in checks)
    width = max(len(c["check"]) for c in checks)
    print("=" * 100)
    print("  VERIFICATION - every headline number recomputed a different way")
    print("=" * 100)
    for c in checks:
        print(f"  [{c['result']}] {c['check']:<{width}}  ours={c['analysis']:<14.6g} "
              f"indep={c['independent']:<14.6g} |diff|={c['abs_diff']:.1e}   ({c['method']})")
    print(f"\n  {n_pass} / {len(checks)} checks PASS")

    lines = [
        "# Verification report",
        "",
        "Each headline number from `analysis.py` was recomputed **a different way** "
        "(different SQL, a different algorithm, or an outside library used only here) "
        "and compared with `data/results.json`.",
        "",
        f"**Result: {n_pass} / {len(checks)} checks PASS.**",
        "",
        "## The three required headline checks",
        "",
        f"1. **Houston total collected revenue**: analysis ${houston_ours:,.2f} vs. independent "
        f"sub-query SQL ${houston_indep:,.2f}.",
        "2. **Regression coefficients** (Models A, B, C): normal-equation solution vs. "
        "`np.linalg.lstsq` (SVD); standard errors vs. `scipy.stats.linregress`; "
        "HC3 vs. a QR-based sandwich.",
        f"3. **Chi-square, payment failure x city**: hand-coded chi2 = "
        f"{res['chi2_payment']['chi2']:.4f}, p = {res['chi2_payment']['p']:.4f} vs. "
        "`scipy.stats.chi2_contingency(correction=False)`.",
        f"4. **One expected count by hand**: Houston x failed/refunded = {hand_text}.",
        "",
        "## All checks",
        "",
        "| Result | Check | Analysis | Independent | abs diff | Method |",
        "|---|---|---:|---:|---:|---|",
    ]
    for c in checks:
        lines.append(f"| {c['result']} | {c['check']} | {c['analysis']:.6g} | "
                     f"{c['independent']:.6g} | {c['abs_diff']:.1e} | {c['method']} |")
    lines += ["", "_scipy is used only in this file, as an outside referee; the analysis itself "
              "computes every statistic by hand in `analysis/stats_by_hand.py`._", ""]
    (PROJECT / "data" / "verification.md").write_text("\n".join(lines))
    print("  Report written to data/verification.md")
    if n_pass != len(checks):
        sys.exit(1)


if __name__ == "__main__":
    main()
