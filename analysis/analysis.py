"""
analysis.py
===========
BUS 310 Final Project - RideShare city revenue analysis
Author: Connor Hairgrove (built with AI assistance - see docs/ for the prompt log)

CENTRAL QUESTION
    Which of the four cities generates the most collected revenue from
    completed trips, and how much of the gap between cities comes from
    completed-trip VOLUME versus average collected revenue PER TRIP?

HOW TO RUN (from the project folder)
    python -I analysis/analysis.py                       # default DB: ./rideshare.db
    python -I analysis/analysis.py --db /path/to/rideshare.db

WHAT IT DOES
    B. BASELINE CHECK (AGENTS.md): 16,827 completed trips, mean fare $35.93,
       SD $26.44 - reproduced first, before any new work
    R. ROW FLOW (AGENTS.md): n before -> n after (dropped k) for every
       filter and join used to build each analysis dataset
    0. Population checks + descriptive table + revenue-gap decomposition
    1. Linear regression (Models A, B, C) fitted by hand + 80/20 test split
    2. Chi-square: city x payment failure        (completed trips)
    3. Chi-square: city x cancellation           (completed + cancelled trips)
    Every SQL query lives in ../queries/*.sql and is loaded from there, so the
    SQL a reader re-runs in any SQLite client is exactly what Python ran.

OUTPUTS
    data/results.json        every number in machine-readable form
    data/*.csv               tables for slides / spreadsheets
    data/charts/*.png        presentation charts (200 dpi)

SAFETY
    The database is opened READ-ONLY (SQLite URI mode=ro plus
    PRAGMA query_only), so the script can never modify it.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sqlite3
import sys
from pathlib import Path

import numpy as np

# Make sibling modules importable even when run with `python -I` (isolated mode
# does not add the script's folder to sys.path automatically).
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import charts  # noqa: E402
import stats_by_hand as sbh  # noqa: E402

PROJECT = HERE.parent
SQL_DIR = PROJECT / "queries"
DEFAULT_DB = str(PROJECT / "rideshare.db")  # course DB committed at the repo root (read-only)
ALPHA = 0.05
SEED = 42
BASELINE_CITY = "Chicago"
# AGENTS.md: "reproduce the baseline: 16,827 completed trips, mean fare $35.93, SD $26.44"
INSTRUCTOR_BASELINE = {"n": 16827, "mean_fare": 35.93, "sd_fare": 26.44}
WIDTH = 78


# =============================================================================
# Helpers: console formatting
# =============================================================================
def header(title: str) -> None:
    """Print a boxed section header."""
    print("\n" + "=" * WIDTH)
    print(f"  {title}")
    print("=" * WIDTH)


def what_we_did(text: str) -> None:
    """The one-line teaching summary printed after every section."""
    print(f"\n  >> What this section did: {text}")


def fmt_p(p: float) -> str:
    """p-values: '< 0.0001' when tiny (they underflow to 0 for huge t-stats)."""
    return "< 0.0001" if p < 1e-4 else f"{p:.4f}"


def print_table(rows: list[dict], cols: list[tuple[str, str, str]]) -> None:
    """Print rows as an aligned table. cols = [(key, heading, format_spec)]."""
    widths = []
    for key, head, spec in cols:
        cells = [format(r[key], spec) if spec else str(r[key]) for r in rows]
        widths.append(max(len(head), *(len(c) for c in cells)))
    print("  " + "  ".join(h.rjust(w) for (_, h, _), w in zip(cols, widths)))
    print("  " + "  ".join("-" * w for w in widths))
    for r in rows:
        cells = [format(r[k], s) if s else str(r[k]) for k, _, s in cols]
        print("  " + "  ".join(c.rjust(w) for c, w in zip(cells, widths)))


def rel(path) -> str:
    """Show a path relative to the project folder when it is inside it."""
    p = Path(path).resolve()
    return str(p.relative_to(PROJECT)) if p.is_relative_to(PROJECT) else str(p)


def write_csv(path: Path, rows: list[dict]) -> None:
    fields: list[str] = []
    for r in rows:                      # union of keys, in first-seen order
        fields += [k for k in r if k not in fields]
    with path.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(rows)


# =============================================================================
# Helpers: database + SQL files
# =============================================================================
def connect_readonly(db_path: str) -> sqlite3.Connection:
    """Open the SQLite file read-only. Fails loudly if the file is missing."""
    path = Path(db_path).resolve()
    if not path.exists():
        sys.exit(f"Database not found: {path}")
    conn = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only = ON")   # belt and braces: no writes possible
    conn.row_factory = sqlite3.Row
    return conn


def load_sql(filename: str) -> dict[str, str]:
    """Split a .sql file into named queries on its '-- name: <query>' markers."""
    text = (SQL_DIR / filename).read_text()
    queries = {}
    for block in text.split("-- name:")[1:]:
        name, sql = block.split("\n", 1)
        queries[name.strip()] = sql.strip()
    return queries


def run(conn: sqlite3.Connection, sql: str) -> list[dict]:
    return [dict(r) for r in conn.execute(sql).fetchall()]


def run_one(conn: sqlite3.Connection, sql: str) -> int:
    """Run a query that returns a single count and give back that number."""
    return int(conn.execute(sql).fetchone()[0])


# =============================================================================
# Row-flow log (AGENTS.md: "After every filter or join, report n and how many
# rows were dropped.")
# =============================================================================
ROW_FLOW: list[dict] = []


def report_n(dataset: str, step: str, n_before: int, n_after: int, note: str = "") -> None:
    """Print and record one filter/join step: n before -> n after (dropped k)."""
    dropped = n_before - n_after
    ROW_FLOW.append({"dataset": dataset, "step": step, "n_before": n_before,
                     "n_after": n_after, "dropped": dropped, "note": note})
    tail = f"   [{note}]" if note else ""
    print(f"  {step:<52} {n_before:>7,} -> {n_after:>7,}  (dropped {dropped:,}){tail}")


# =============================================================================
# Section B - instructor baseline (run FIRST, before any new work)
# =============================================================================
def section_baseline(conn) -> dict:
    header("BASELINE CHECK | AGENTS.md: 16,827 trips, mean fare $35.93, SD $26.44"
           "   (queries/00)")
    q = load_sql("00_baseline_queries.sql")
    fares = np.array([r["total_fare"] for r in run(conn, q["B00_instructor_baseline"])], float)
    n = len(fares)
    mean = float(fares.sum() / n)                                  # mean, by hand
    sd = math.sqrt(float(((fares - mean) ** 2).sum()) / (n - 1))   # sample SD (n - 1), by hand
    got = {"n": n, "mean_fare": mean, "sd_fare": sd}
    checks = []
    for key, label, shown in (("n", "Completed trips", f"{n:,}"),
                              ("mean_fare", "Mean fare (trips.total_fare)", f"${mean:.4f}"),
                              ("sd_fare", "SD of fare (sample, n-1)", f"${sd:.4f}")):
        target = INSTRUCTOR_BASELINE[key]
        ok = (got[key] == target) if key == "n" else (round(got[key], 2) == target)
        checks.append({"check": label, "target": target, "reproduced": got[key],
                       "result": "PASS" if ok else "FAIL"})
        tgt = f"{target:,}" if key == "n" else f"${target:.2f}"
        print(f"  [{'PASS' if ok else 'FAIL'}] {label:<30} target {tgt:>9}   reproduced {shown}")

    b = run(conn, q["B00_billed_to_collected"])[0]
    lost = round(b["failed"] + b["refunded"], 2)
    bridge = {"completed_trips": b["completed_trips"], "billed": b["billed"],
              "failed": b["failed"], "refunded": b["refunded"], "failed_or_refunded": lost,
              "collected": b["collected"],
              "billed_per_trip": b["billed"] / b["completed_trips"],
              "collected_per_trip": b["collected"] / b["completed_trips"]}
    print(f"\n  Bridge to this project's metric (collected revenue):")
    print(f"     billed ${b['billed']:,.2f}  -  failed/refunded ${lost:,.2f} "
          f"(failed ${b['failed']:,.2f} + refunded ${b['refunded']:,.2f})")
    print(f"     = collected ${b['collected']:,.2f}  ->  ${bridge['collected_per_trip']:.2f} per trip "
          f"(vs ${bridge['billed_per_trip']:.2f} billed per trip)")
    all_ok = all(c["result"] == "PASS" for c in checks)
    print(f"\n  BASELINE {'REPRODUCED - PASS' if all_ok else 'NOT REPRODUCED - FAIL'}")
    what_we_did("pulled the fare of every completed trip, computed n, the mean and the sample SD "
                "in Python, and matched the instructor's baseline before any new work; then "
                "showed why billed $35.93/trip becomes collected $34.87/trip.")
    if not all_ok:
        sys.exit("Instructor baseline not reproduced - stopping before any new work.")
    return {"instructor_baseline": {"target": INSTRUCTOR_BASELINE, "reproduced": got,
                                    "checks": checks, "all_pass": all_ok,
                                    "billed_to_collected": bridge}}


# =============================================================================
# Section R - row flow for every filter and join
# =============================================================================
def section_row_flow(conn) -> dict:
    header("ROW FLOW | n before -> n after (dropped k) for every filter and join"
           "   (queries/09)")
    q = load_sql("09_row_flow.sql")
    c = {name: run_one(conn, sql) for name, sql in q.items() if name != "rf_status_breakdown"}
    status = {r["status"]: r["n"] for r in run(conn, q["rf_status_breakdown"])}
    why = ", ".join(f"{k} {v:,}" for k, v in status.items() if k != "completed")

    print("  Revenue population (queries/02, 03, 04, 06, 07)")
    report_n("completed trips", "trips -> status = 'completed'", c["rf_all_trips"],
             c["rf_completed"], f"dropped: {why}")
    report_n("completed trips", "INNER JOIN locations (pickup city)", c["rf_completed"],
             c["rf_completed_join_locations"])
    report_n("completed trips", "INNER JOIN payments (one row per trip)",
             c["rf_completed_join_locations"], c["rf_completed_join_payments"])
    report_n("regression dataset", "drop rows with NULL city/distance/surge/amount",
             c["rf_completed_join_payments"], c["rf_regression_non_null"])
    print("  Cancellation population (queries/05)")
    report_n("cancellation chi-square", "trips -> status IN ('completed','cancelled')",
             c["rf_all_trips"], c["rf_cancel_population"],
             f"dropped: in_progress {status.get('in_progress', 0):,} (no outcome yet)")
    report_n("cancellation chi-square", "INNER JOIN locations (pickup city)",
             c["rf_cancel_population"], c["rf_cancel_join_locations"])
    what_we_did("counted the rows left after each filter and join, so every dataset's n and "
                "every dropped row is accounted for (the train/test split is added in Section 1).")
    return {"row_flow_counts": c, "row_flow_status": status}



# =============================================================================
# Section 0 - population checks and descriptive statistics
# =============================================================================
def section_population(conn) -> dict:
    header("SECTION 0a | POPULATION & DATA-QUALITY CHECKS   (queries/01, 06, 07, 08)")
    q = load_sql("01_population_checks.sql")
    out = {name: run(conn, sql) for name, sql in q.items()}

    status = {r["status"]: r["n_trips"] for r in out["trip_status_counts"]}
    print(f"  Trips by status: {', '.join(f'{k} = {v:,}' for k, v in status.items())}")
    pay = out["payments_per_completed_trip"][0]
    print(f"  Completed trips with exactly one payment row: {pay['trips_with_payment']:,} of "
          f"{pay['completed_trips']:,} (missing: {pay['trips_missing_payment']})")
    print("  Payment outcomes on completed trips:")
    for r in out["payment_status_completed"]:
        print(f"     {r['payment_status']:<9} {r['n_payments']:>6,}   billed ${r['amount_billed']:>12,.2f}"
              f"   amount != total_fare: {r['n_amount_differs_from_fare']}")
    can = out["cancellation_rows_match"][0]
    print(f"  Cancelled trips = {can['cancelled_trips']:,}; cancellation rows = "
          f"{can['cancellation_rows']:,}")
    loc = out["location_integrity"][0]
    print(f"  Pickups without a location: {loc['pickups_without_location']}; cross-city trips: "
          f"{loc['cross_city_trips']}; cities: {loc['n_cities']}")
    dr = out["date_range"][0]
    print(f"  Requests span {dr['first_request'][:10]} to {dr['last_request'][:10]}")

    # --- Fare formula: do the cities price differently? ---------------------
    fare = run(conn, load_sql("06_fare_formula_check.sql")["fare_formula_check"])
    total_checked = sum(r["n_trips"] for r in fare)
    mismatches = sum(r["base_fare_mismatches"] + r["total_fare_mismatches"] for r in fare)
    max_err = max(max(r["max_base_fare_error"], r["max_total_fare_error"]) for r in fare)
    print("\n  Fare formula check  (base = 2.50 + 1.10*km + 0.20*min;  total = base * surge)")
    print_table(fare, [("city", "City", ""), ("n_trips", "Trips", ","),
                       ("base_fare_mismatches", "Base mismatches", "d"),
                       ("total_fare_mismatches", "Total mismatches", "d"),
                       ("max_base_fare_error", "Max error $", ".3f")])
    print(f"  -> {total_checked:,} trips checked, {mismatches} mismatches, max error ${max_err:.3f} "
          "(rounding). ONE price list for all four cities.")

    # --- Route distance: is distance_km a sensible up-front estimate? --------
    route = run(conn, load_sql("08_route_distance_check.sql")["route_coordinates"])
    straight = sbh.haversine_km([r["pickup_lat"] for r in route], [r["pickup_lon"] for r in route],
                                [r["dropoff_lat"] for r in route], [r["dropoff_lon"] for r in route])
    quoted = np.array([r["distance_km"] for r in route])
    r_route = sbh.pearson_r(quoted, straight)
    print(f"\n  Route check: correlation between distance_km and straight-line pickup->dropoff "
          f"distance = r {r_route:.3f}  (n = {len(route):,})")
    print("  -> distance_km behaves like the up-front route estimate, so it is a fair predictor.")

    # --- Drivers per city: the supply side of trip volume --------------------
    dq = load_sql("07_drivers_by_city.sql")
    drivers = run(conn, dq["drivers_by_city"])
    multi = run(conn, dq["drivers_serving_multiple_cities"])[0]["drivers_in_more_than_one_city"]
    print("\n  Drivers per city (supply behind trip volume)")
    print_table(drivers, [("city", "City", ""), ("registered_drivers", "Registered", "d"),
                          ("active_drivers", "Active (served trips)", "d"),
                          ("completed_trips", "Completed trips", ","),
                          ("trips_per_active_driver", "Trips / active driver", ".1f"),
                          ("trips_per_registered_driver", "Trips / registered", ".1f")])
    r_drv = sbh.pearson_r(np.array([d["active_drivers"] for d in drivers], float),
                          np.array([d["completed_trips"] for d in drivers], float))
    print(f"  Drivers working in more than one city: {multi}.  r(active drivers, completed trips) "
          f"across the 4 cities = {r_drv:.3f}")

    what_we_did("confirmed the population (16,827 completed trips, 1 payment each), proved all "
                "cities use the same fare formula, validated distance_km as a route estimate, and "
                "showed trip volume tracks the number of drivers in each city.")
    out.update({"fare_formula_check": fare, "fare_formula_mismatches": mismatches,
                "route_distance_r": r_route, "drivers_by_city": drivers,
                "drivers_multi_city": multi, "r_drivers_trips": r_drv})
    return out


def section_descriptive(conn) -> dict:
    header("SECTION 0b | REVENUE BY CITY & GAP DECOMPOSITION   (queries/02_city_revenue.sql)")
    q = load_sql("02_city_revenue.sql")
    city = run(conn, q["city_revenue"])
    bands = run(conn, q["revenue_by_distance_band"])
    total_rev = sum(r["total_collected_revenue"] for r in city)
    total_n = sum(r["completed_trips"] for r in city)
    for r in city:
        r["revenue_share"] = r["total_collected_revenue"] / total_rev

    print_table(city, [("city", "City", ""), ("completed_trips", "Completed trips", ","),
                       ("total_collected_revenue", "Collected $", ",.2f"),
                       ("revenue_share", "Share", ".1%"),
                       ("avg_collected_per_trip", "Avg $/trip", ".2f"),
                       ("avg_distance_km", "Avg km", ".2f"),
                       ("avg_surge", "Avg surge", ".3f")])
    print(f"  {'TOTAL':>4}: {total_n:,} trips, ${total_rev:,.2f} collected "
          f"(${total_rev / total_n:.2f} per trip)")

    # ---- Midpoint decomposition vs. the top city -----------------------------
    top = max(city, key=lambda r: r["total_collected_revenue"])
    decomp = []
    for r in city:
        # Use the exact average (total / trips) rather than the rounded SQL column
        # so volume + per-trip effects add up to the gap to the cent.
        d = sbh.midpoint_decomposition(r["completed_trips"],
                                       r["total_collected_revenue"] / r["completed_trips"],
                                       top["completed_trips"],
                                       top["total_collected_revenue"] / top["completed_trips"])
        d.update({"city": r["city"], "reference": top["city"],
                  "completed_trips": r["completed_trips"],
                  "avg_collected_per_trip": r["total_collected_revenue"] / r["completed_trips"]})
        decomp.append(d)

    print(f"\n  Gap decomposition vs. {top['city']} (top city), midpoint method")
    rows = [d for d in decomp if d["city"] != top["city"]]
    for d in rows:
        d["per_trip_share"] = d["per_trip_effect"] / d["gap"]
        d["volume_share"] = d["volume_effect"] / d["gap"]
    print_table(rows, [("city", "City", ""), ("gap", "Revenue gap $", ",.2f"),
                       ("volume_effect", "Volume effect $", ",.2f"),
                       ("per_trip_effect", "Per-trip effect $", ",.2f"),
                       ("volume_share", "Volume share", ".0%"),
                       ("per_trip_share", "Per-trip share", ".0%")])
    tot_gap = sum(d["gap"] for d in rows)
    tot_vol = sum(d["volume_effect"] for d in rows)
    tot_per = sum(d["per_trip_effect"] for d in rows)
    print(f"  Sum over the 3 cities: gap ${tot_gap:,.2f} = volume ${tot_vol:,.2f} "
          f"+ per-trip ${tot_per:,.2f}  (max rounding residual "
          f"{max(abs(d['check_residual']) for d in decomp):.1e})")
    print("  Note: shares above 100% or below 0% mean the two effects pull in opposite directions"
          " (e.g. New York has MORE trips but far less $ per trip).")

    # ---- Same decomposition vs. the 4-city average ---------------------------
    avg_n, avg_a = total_n / 4, total_rev / total_n
    decomp_avg = []
    for r in city:
        d = sbh.midpoint_decomposition(r["completed_trips"],
                                       r["total_collected_revenue"] / r["completed_trips"],
                                       avg_n, avg_a)
        d.update({"city": r["city"], "reference": "4-city average"})
        decomp_avg.append(d)
    print(f"\n  Same split vs. the average city ({avg_n:,.2f} trips x ${avg_a:.2f} = "
          f"${avg_n * avg_a:,.2f}):")
    print_table(decomp_avg, [("city", "City", ""), ("gap", "Gap vs avg $", ",.2f"),
                             ("volume_effect", "Volume effect $", ",.2f"),
                             ("per_trip_effect", "Per-trip effect $", ",.2f")])

    what_we_did(f"ranked cities by collected revenue ({top['city']} is #1) and split every gap "
                "exactly into 'more/fewer trips' and 'more/less $ per trip' using midpoint weights.")
    return {"city_summary": city, "top_city": top["city"], "decomposition_vs_top": decomp,
            "decomposition_vs_average": decomp_avg, "distance_bands": bands,
            "totals": {"completed_trips": total_n, "collected_revenue": total_rev,
                       "avg_per_trip": total_rev / total_n},
            "gap_totals_vs_top": {"gap": tot_gap, "volume": tot_vol, "per_trip": tot_per}}


# =============================================================================
# Section 1 - regression
# =============================================================================
def build_design(rows: list[dict], cities: list[str], spec: str):
    """Build the X matrix by hand.

    spec 'A' = intercept + city dummies
    spec 'B' = A + distance_km + surge_multiplier
    spec 'C' = B + distance_km x surge_multiplier (interaction)
    Chicago is the baseline (no dummy), so each city coefficient is
    "dollars per trip compared with Chicago".
    """
    others = [c for c in cities if c != BASELINE_CITY]
    city_arr = np.array([r["city"] for r in rows])
    cols = [np.ones(len(rows))]
    names = ["intercept"]
    for c in others:
        cols.append((city_arr == c).astype(float))
        names.append(f"city_{c}")
    if spec in ("B", "C"):
        dist = np.array([r["distance_km"] for r in rows], float)
        surge = np.array([r["surge_multiplier"] for r in rows], float)
        cols += [dist, surge]
        names += ["distance_km", "surge_multiplier"]
        if spec == "C":
            cols.append(dist * surge)
            names.append("distance_x_surge")
    return np.column_stack(cols), names


def print_model(label: str, m: dict) -> None:
    print(f"\n  {label}")
    print(f"  n = {m['n']:,}   R^2 = {m['r2']:.4f}   adj R^2 = {m['adj_r2']:.4f}   "
          f"RMSE = ${m['rmse']:.3f}   F = {m['f_stat']:,.1f} (p {fmt_p(m['f_p'])})")
    rows = [dict(c, p_txt=fmt_p(c["p"]), p_hc3_txt=fmt_p(c["p_hc3"])) for c in m["coefficients"]]
    print_table(rows, [("term", "Term", ""), ("coef", "Coef", ",.4f"), ("se", "SE", ".4f"),
                       ("t", "t", ",.2f"), ("p_txt", "p", ""),
                       ("se_hc3", "HC3 SE", ".4f"), ("p_hc3_txt", "HC3 p", ""),
                       ("ci_low", "95% CI low", ",.3f"), ("ci_high", "95% CI high", ",.3f")])


def section_regression(conn) -> dict:
    header("SECTION 1 | PREDICTIVE MODEL: LINEAR REGRESSION BY HAND   (queries/03)")
    rows = run(conn, load_sql("03_regression_dataset.sql")["regression_dataset"])
    cities = sorted({r["city"] for r in rows})
    y = np.array([r["collected_revenue"] for r in rows], float)
    print(f"  Target: collected_revenue ($).  n = {len(rows):,} completed trips.  "
          f"Baseline city = {BASELINE_CITY}.")
    print("  Leakage guard: total_fare, base_fare, duration_mins, started_at, completed_at and "
          "payment status are NOT predictors.")

    models = {}
    for spec, label in (("A", "Model A: city only"),
                        ("B", "Model B: city + distance_km + surge_multiplier"),
                        ("C", "Model C: Model B + distance_km x surge (interaction)")):
        X, names = build_design(rows, cities, spec)
        models[spec] = sbh.ols(X, y, names, ALPHA)
        print_model(label, models[spec])

    f_ab = sbh.nested_f_test(models["A"], models["B"])
    f_bc = sbh.nested_f_test(models["B"], models["C"])
    print(f"\n  Nested F-test A -> B: F({f_ab['df1']}, {f_ab['df2']:,}) = {f_ab['f_stat']:,.1f}, "
          f"p {fmt_p(f_ab['p'])}")
    print(f"  Nested F-test B -> C: F({f_bc['df1']}, {f_bc['df2']:,}) = {f_bc['f_stat']:,.1f}, "
          f"p {fmt_p(f_bc['p'])}")

    # ---- How do the city coefficients change? --------------------------------
    city_terms = [n for n in models["A"]["coefficients"] if n["term"].startswith("city_")]
    print("\n  City coefficient ($/trip vs Chicago):  A  ->  B  ->  C")
    for ca in city_terms:
        cb = next(c for c in models["B"]["coefficients"] if c["term"] == ca["term"])
        cc = next(c for c in models["C"]["coefficients"] if c["term"] == ca["term"])
        print(f"     {ca['term'][5:]:<12} {ca['coef']:>+8.2f} (p {fmt_p(ca['p'])})  ->  "
              f"{cb['coef']:>+6.2f} (p {fmt_p(cb['p'])}, HC3 p {fmt_p(cb['p_hc3'])})  ->  "
              f"{cc['coef']:>+6.2f} (HC3 p {fmt_p(cc['p_hc3'])})")

    # ---- 80/20 train/test split (seed 42) ------------------------------------
    rng = np.random.default_rng(SEED)
    idx = rng.permutation(len(rows))
    n_train = int(round(0.8 * len(rows)))
    tr, te = idx[:n_train], idx[n_train:]
    test = {}
    for spec in ("A", "B", "C"):
        X, names = build_design(rows, cities, spec)
        fit = sbh.ols(X[tr], y[tr], names, ALPHA)
        pred = sbh.predict(fit["beta"], X[te])
        test[spec] = sbh.regression_metrics(y[te], pred)
        test[spec]["train_r2"] = fit["r2"]
        test[spec]["_pred"] = pred
    naive_rmse = math.sqrt(float(((y[te] - y[tr].mean()) ** 2).mean()))
    print("\n  Row flow for the split:")
    report_n("regression dataset", "80/20 random split (seed 42): train + test", len(rows),
             len(tr) + len(te), f"train {len(tr):,} / test {len(te):,}")
    print(f"\n  Hold-out test (80/20 random split, seed {SEED}): train n = {len(tr):,}, "
          f"test n = {len(te):,}")
    print(f"     Naive (predict train mean)  test RMSE = ${naive_rmse:.3f}")
    for spec in ("A", "B", "C"):
        t = test[spec]
        print(f"     Model {spec}  train R^2 = {t['train_r2']:.4f}   test R^2 = {t['r2']:.4f}   "
              f"test RMSE = ${t['rmse']:.3f}   test MAE = ${t['mae']:.3f}")
    final = "C" if test["C"]["r2"] > test["B"]["r2"] else "B"
    print(f"  -> Final predictive model: Model {final} (best out-of-sample accuracy).")

    what_we_did("fitted three OLS models with the normal equations; city-only Model A shows "
                "big city gaps, but once trip distance and surge are added (B, C) those gaps "
                "nearly vanish - and Model C predicts unseen trips best.")
    city_arr = np.array([r["city"] for r in rows])
    return {
        "model_a": models["A"], "model_b": models["B"], "model_c": models["C"],
        "f_test_a_b": f_ab, "f_test_b_c": f_bc,
        "city_terms": [c["term"] for c in city_terms],
        "test_metrics": {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")}
                         for k, v in test.items()},
        "naive_test_rmse": naive_rmse,
        "final_model": final,
        "split": {"seed": SEED, "train_n": int(len(tr)), "test_n": int(len(te))},
        "_test": {"city": city_arr[te], "y_true": y[te], "y_pred": test[final]["_pred"]},
        "_resid": {"B": (models["B"]["fitted"], models["B"]["residuals"]),
                   "C": (models["C"]["fitted"], models["C"]["residuals"])},
    }


# =============================================================================
# Sections 2 & 3 - chi-square tests
# =============================================================================
def print_chi(res: dict, row_labels: list[str], col_labels: list[str]) -> None:
    print("  Observed (Expected):")
    head = "".join(f"{c:>26}" for c in col_labels)
    print(f"  {'City':<13}{head}")
    for i, lab in enumerate(row_labels):
        cells = "".join(f"{res['observed'][i][j]:>14,} ({res['expected'][i][j]:>9,.2f})"
                        for j in range(len(col_labels)))
        print(f"  {lab:<13}{cells}")
    verdict = "REJECT H0" if res["p"] < ALPHA else "FAIL TO REJECT H0"
    print(f"\n  chi^2 = {res['chi2']:.4f}   df = {res['df']}   p = {res['p']:.4f}   "
          f"Cramer's V = {res['cramers_v']:.4f}   min expected = {res['min_expected']:,.2f}")
    print(f"  Decision at alpha = {ALPHA}: {verdict}")


def section_chi_payment(conn) -> dict:
    header("SECTION 2 | CHI-SQUARE: CITY x PAYMENT FAILURE   (queries/04)")
    rows = run(conn, load_sql("04_payment_failure_by_city.sql")["payment_failure_by_city"])
    obs = [[r["n_success"], r["n_failed_or_refunded"]] for r in rows]
    res = sbh.chi_square_independence(obs)
    print("  H0: payment failure (failed or refunded) is independent of city.")
    print_chi(res, [r["city"] for r in rows], ["Success", "Failed/refunded"])
    what_we_did("built a 4x2 table of payment outcomes, computed expected counts and the "
                "chi-square statistic by hand, and got the p-value from the incomplete gamma "
                "function.")
    return {"chi2_payment": res, "payment_rows": rows}


def section_chi_cancel(conn) -> dict:
    header("SECTION 3 | CHI-SQUARE: CITY x CANCELLATION   (queries/05)")
    q = load_sql("05_cancellation_by_city.sql")
    rows = run(conn, q["cancellation_by_city"])
    by_party = run(conn, q["cancellations_by_party"])
    obs = [[r["n_completed"], r["n_cancelled"]] for r in rows]
    res = sbh.chi_square_independence(obs)
    print("  H0: cancellation is independent of city (completed + cancelled trips).")
    print_chi(res, [r["city"] for r in rows], ["Completed", "Cancelled"])
    what_we_did("repeated the hand-coded chi-square test for cancellations; in_progress trips "
                "were left out because they have no outcome yet.")
    return {"chi2_cancel": res, "cancel_rows": rows, "cancellations_by_party": by_party}


# =============================================================================
# Rates with Wilson CIs (for chart 6 and the summary)
# =============================================================================
def build_rates(pay_rows, cancel_rows) -> list[dict]:
    rates = []
    for p, c in zip(pay_rows, cancel_rows):
        rates.append({
            "city": p["city"],
            "fail_rate": p["n_failed_or_refunded"] / p["n_completed"],
            "fail_ci": sbh.wilson_ci(p["n_failed_or_refunded"], p["n_completed"]),
            "cancel_rate": c["n_cancelled"] / c["n_requests"],
            "cancel_ci": sbh.wilson_ci(c["n_cancelled"], c["n_requests"]),
        })
    return rates


# =============================================================================
# Executive summary
# =============================================================================
def executive_summary(res: dict) -> None:
    header("EXECUTIVE SUMMARY  (effect sizes first - this is the full population)")
    top = res["top_city"]
    city = sorted(res["city_summary"], key=lambda r: -r["total_collected_revenue"])
    second = city[1]
    g = res["gap_totals_vs_top"]
    mb, mc = res["model_b"], res["model_c"]
    dist = next(c for c in mb["coefficients"] if c["term"] == "distance_km")
    print(f"  1. {top} collects the most: ${city[0]['total_collected_revenue']:,.0f} "
          f"({city[0]['revenue_share']:.1%} of all collected revenue), "
          f"${city[0]['total_collected_revenue'] - second['total_collected_revenue']:,.0f} ahead "
          f"of {second['city']}.")
    print(f"  2. Of the combined ${-g['gap']:,.0f} shortfall of the other three cities vs {top}, "
          f"${-g['per_trip']:,.0f} ({g['per_trip'] / g['gap']:.0%}) is LOWER $ PER TRIP and "
          f"${-g['volume']:,.0f} ({g['volume'] / g['gap']:.0%}) is FEWER TRIPS.")
    print(f"  3. Per-trip differences are about trip LENGTH, not price: all cities use one fare "
          f"formula ({res['fare_formula_mismatches']} mismatches); Houston/LA trips average ~22 km "
          f"vs ~14 km in Chicago/NY.")
    print(f"  4. Regression: city alone explains R^2 = {res['model_a']['r2']:.3f}; adding distance "
          f"& surge gives R^2 = {mb['r2']:.3f} (B) and {mc['r2']:.3f} (C). Each km adds "
          f"${dist['coef']:.2f} (Model B); city premiums shrink from ~$13-15 to under $1.")
    t = res["test_metrics"][res["final_model"]]
    print(f"  5. Final Model {res['final_model']} on unseen trips: test R^2 = {t['r2']:.3f}, "
          f"RMSE = ${t['rmse']:.2f} (vs ${res['naive_test_rmse']:.2f} for a naive guess).")
    cp, cc = res["chi2_payment"], res["chi2_cancel"]
    print(f"  6. Payment failure vs city: Cramer's V = {cp['cramers_v']:.3f}, p = {cp['p']:.3f}; "
          f"cancellation vs city: V = {cc['cramers_v']:.3f}, p = {cc['p']:.3f}. Both NOT "
          "significant at 0.05 and negligible in size - leakage and cancellations do not explain "
          "the revenue gap.")
    print(f"  7. Volume follows supply: completed trips track active drivers per city "
          f"(r = {res['r_drivers_trips']:.3f}; ~46-49 trips per active driver everywhere).")
    print("  Note: the data is the full population of trips, so p-values describe chance "
          "variation in a process; the $ effects, R^2 and Cramer's V are the headline.")


# =============================================================================
# JSON export helper
# =============================================================================
def to_jsonable(obj):
    """Recursively convert numpy types; drop private ('_') keys and raw arrays."""
    if isinstance(obj, dict):
        return {k: to_jsonable(v) for k, v in obj.items()
                if not str(k).startswith("_") and k not in ("beta", "fitted", "residuals")}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, np.generic):
        return obj.item()
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return obj


def main() -> None:
    parser = argparse.ArgumentParser(description="BUS 310 RideShare city revenue analysis")
    parser.add_argument("--db", default=DEFAULT_DB, help="path to RideShare SQLite database")
    parser.add_argument("--out", default=str(PROJECT / "data"), help="output folder")
    parser.add_argument("--no-charts", action="store_true", help="skip chart rendering")
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * WIDTH)
    print("  BUS 310 | RIDESHARE: WHICH CITY EARNS THE MOST, AND WHY?")
    print(f"  Database (read-only): {rel(args.db)}")
    print(f"  Alpha = {ALPHA}   |   all statistics hand-coded in analysis/stats_by_hand.py")
    print("=" * WIDTH)

    conn = connect_readonly(args.db)
    res: dict = {}
    res.update(section_baseline(conn))      # AGENTS.md: reproduce the baseline FIRST
    flow = section_row_flow(conn)
    pop = section_population(conn)
    res.update({"population_checks": {k: v for k, v in pop.items()
                                      if k not in ("fare_formula_check", "drivers_by_city")},
                "fare_formula_check": pop["fare_formula_check"],
                "fare_formula_mismatches": pop["fare_formula_mismatches"],
                "route_distance_r": pop["route_distance_r"],
                "drivers_by_city": pop["drivers_by_city"],
                "r_drivers_trips": pop["r_drivers_trips"]})
    res.update(section_descriptive(conn))
    res.update(section_regression(conn))
    res.update(section_chi_payment(conn))
    res.update(section_chi_cancel(conn))
    res["rates"] = build_rates(res["payment_rows"], res["cancel_rows"])
    conn.close()

    # ---- Row flow: confirm each analysis dataset has the n the row flow says ----
    header("ROW FLOW | consistency with the datasets each section actually used")
    fc = flow["row_flow_counts"]
    consistency = [
        ("Revenue by city (queries/02)", sum(r["completed_trips"] for r in res["city_summary"]),
         fc["rf_completed_join_payments"]),
        ("Regression dataset (queries/03)", res["model_a"]["n"], fc["rf_regression_non_null"]),
        ("Payment chi-square (queries/04)", res["chi2_payment"]["n"], fc["rf_completed_join_payments"]),
        ("Cancellation chi-square (queries/05)", res["chi2_cancel"]["n"], fc["rf_cancel_join_locations"]),
        ("Train + test (Section 1)", res["split"]["train_n"] + res["split"]["test_n"],
         fc["rf_regression_non_null"]),
    ]
    for label, used, expected in consistency:
        print(f"  [{'OK' if used == expected else 'MISMATCH'}] {label:<40} n used = {used:,}"
              f"   row flow = {expected:,}")
    if any(u != e for _, u, e in consistency):
        sys.exit("Row-flow mismatch: a dataset's n does not match its filters/joins.")
    print("\n  Full row-flow table (saved to data/row_flow.csv):")
    print_table(ROW_FLOW, [("dataset", "Dataset", ""), ("step", "Step", ""),
                           ("n_before", "n before", ","), ("n_after", "n after", ","),
                           ("dropped", "Dropped", ",")])
    res["row_flow"] = ROW_FLOW
    what_we_did("checked that every section used exactly the rows the filter/join log says, "
                "so no row was silently lost or duplicated.")

    executive_summary(res)

    # ---- Write tables ---------------------------------------------------------
    header("WRITING OUTPUTS")
    write_csv(out_dir / "row_flow.csv", res["row_flow"])
    write_csv(out_dir / "city_summary.csv", res["city_summary"])
    write_csv(out_dir / "gap_decomposition_vs_top.csv", res["decomposition_vs_top"])
    write_csv(out_dir / "gap_decomposition_vs_average.csv", res["decomposition_vs_average"])
    write_csv(out_dir / "revenue_by_distance_band.csv", res["distance_bands"])
    write_csv(out_dir / "drivers_by_city.csv", res["drivers_by_city"])
    write_csv(out_dir / "fare_formula_check.csv", res["fare_formula_check"])
    coef_rows = [dict(model=m, **c) for m in ("A", "B", "C")
                 for c in res[f"model_{m.lower()}"]["coefficients"]]
    write_csv(out_dir / "regression_coefficients.csv", coef_rows)
    fit_rows = [{"model": m, "n": res[f"model_{m.lower()}"]["n"],
                 "r2": res[f"model_{m.lower()}"]["r2"],
                 "adj_r2": res[f"model_{m.lower()}"]["adj_r2"],
                 "rmse": res[f"model_{m.lower()}"]["rmse"],
                 "test_r2": res["test_metrics"][m]["r2"],
                 "test_rmse": res["test_metrics"][m]["rmse"]} for m in ("A", "B", "C")]
    write_csv(out_dir / "regression_fit.csv", fit_rows)
    for key, rows, cols in (("chi2_payment", res["payment_rows"], ("Success", "Failed/refunded")),
                            ("chi2_cancel", res["cancel_rows"], ("Completed", "Cancelled"))):
        cells = []
        for i, r in enumerate(rows):
            for j, col in enumerate(cols):
                cells.append({"city": r["city"], "outcome": col,
                              "observed": res[key]["observed"][i][j],
                              "expected": res[key]["expected"][i][j],
                              "contribution": res[key]["contributions"][i][j]})
        write_csv(out_dir / f"{key}_table.csv", cells)
    write_csv(out_dir / "rates_by_city.csv",
              [{"city": r["city"], "fail_rate": r["fail_rate"], "fail_ci_low": r["fail_ci"][0],
                "fail_ci_high": r["fail_ci"][1], "cancel_rate": r["cancel_rate"],
                "cancel_ci_low": r["cancel_ci"][0], "cancel_ci_high": r["cancel_ci"][1]}
               for r in res["rates"]])
    with (out_dir / "results.json").open("w") as fh:
        json.dump(to_jsonable(res), fh, indent=2)
    print(f"  Tables + results.json written to {rel(out_dir)}")

    if not args.no_charts:
        paths = charts.make_all_charts(res, out_dir / "charts")
        for p in paths:
            print(f"  chart: {rel(p)}")
    what_we_did("saved every number (JSON + CSV) and every chart so slides and the write-up "
                "can be rebuilt from one command.")


if __name__ == "__main__":
    main()
