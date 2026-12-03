"""
reconcile_baseline.py
BUS 310 Final Project · Connor Hairgrove

WHAT THIS DOES
    Confirms that the BASELINE numbers (the ones found while planning the
    project in Checkpoint 1 and the branch-question sessions) match the
    FINAL analysis, and compares the database with the course reference
    sheet.

    It does four things:
      0. Reproduces the INSTRUCTOR BASELINE from AGENTS.md (16,827 completed
         trips, mean fare $35.93, SD $26.44) from raw fares, with the mean
         and sample SD added up in plain Python loops.
      1. Re-runs every planning query saved in queries/00_baseline_queries.sql.
      2. Compares each result with (a) the number stated during planning,
         (b) the final analysis in data/results.json, and
         (c) the course reference sheet, where the sheet gives a number.
      3. Checks THREE headline numbers a second way: raw rows are pulled
         with a plain SELECT (no SUM, AVG or GROUP BY in SQL) and every
         total is added up in a Python loop. If SQL and the loop agree,
         the number is confirmed.

    Writes data/baseline_reconciliation.md.

HOW TO RUN
    python -I analysis/reconcile_baseline.py              # default DB: ./rideshare.db
    python -I analysis/reconcile_baseline.py --db /path/to/rideshare.db

The database is opened READ-ONLY.
"""
import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = str(ROOT / "rideshare.db")  # course DB committed at the repo root (read-only)
TOL = 0.01  # dollars / percentage points allowed for rounding


# ---------------------------------------------------------------------
# Step 0: helpers
# ---------------------------------------------------------------------
def connect_read_only(path):
    """Open SQLite in read-only mode so nothing can change the data."""
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def load_named_queries(sql_path):
    """Split a .sql file into {name: query} using '-- name:' markers."""
    blocks, name, lines = {}, None, []
    for line in sql_path.read_text().splitlines():
        if line.strip().startswith("-- name:"):
            if name:
                blocks[name] = "\n".join(lines)
            name, lines = line.split(":", 1)[1].strip(), []
        elif name:
            lines.append(line)
    if name:
        blocks[name] = "\n".join(lines)
    return blocks


def run(con, sql):
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def close(a, b, tol=TOL):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


# ---------------------------------------------------------------------
# Numbers stated during planning (Sessions 1–2), with where they came from
# ---------------------------------------------------------------------
PLANNING = {
    "completed trips": (16827, "Prompt 2"),
    "cancelled trips": (2966, "Prompt 2"),
    "in-progress trips": (207, "Prompt 2"),
    "failed payments": (325, "Prompt 2"),
    "refunded payments": (143, "Prompt 2"),
    "completed trips missing a payment": (0, "Prompt 2"),
    "trips with duplicate payments": (0, "Prompt 2"),
    "Houston revenue ($, rounded)": (183343, "Prompt 2"),
    "Los Angeles revenue ($, rounded)": (153686, "Prompt 2"),
    "New York revenue ($, rounded)": (137000, "Prompt 2"),
    "Chicago revenue ($, rounded)": (112709, "Prompt 2"),
    "Houston $/trip": (41.37, "Prompt 2"),
    "Los Angeles $/trip": (42.93, "Prompt 2"),
    "New York $/trip": (28.33, "Prompt 2"),
    "Chicago $/trip": (28.33, "Prompt 2"),
    "Houston avg km": (22.25, "Prompt 6"),
    "New York avg km": (13.85, "Prompt 6"),
    "Chicago payment fail %": (2.94, "Prompt 7"),
    "Houston payment fail %": (2.50, "Prompt 7"),
    "Los Angeles payment fail %": (2.93, "Prompt 7"),
    "New York payment fail %": (2.79, "Prompt 7"),
    "Chicago cancel %": (14.30, "Prompt 8"),
    "Houston cancel %": (15.77, "Prompt 8"),
    "Los Angeles cancel %": (15.57, "Prompt 8"),
    "New York cancel %": (14.38, "Prompt 8"),
}

# Numbers stated on the course reference sheet
REFERENCE_SHEET = {
    "users": ("2,000", 2000, 0),
    "drivers": ("400", 400, 0),
    "riders": ("1,700", 1700, 0),
    "locations": ("40", 40, 0),
    "trips": ("20,000", 20000, 0),
    "payments": ("~17,000", 17000, 500),
    "reviews": ("~12,000", 12000, 500),
    "cancellations": ("~3,000", 3000, 200),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=DEFAULT_DB)
    args = ap.parse_args()
    con = connect_read_only(args.db)
    q = load_named_queries(ROOT / "queries" / "00_baseline_queries.sql")
    final = json.loads((ROOT / "data" / "results.json").read_text())

    # -----------------------------------------------------------------
    # Step 0: instructor baseline (AGENTS.md) - n, mean, sample SD of
    # trips.total_fare on completed trips, computed in Python loops
    # -----------------------------------------------------------------
    fares = [r["total_fare"] for r in run(con, q["B00_instructor_baseline"])]
    n_loop = 0
    s = 0.0
    for f in fares:
        n_loop += 1
        s += f
    mean_loop = s / n_loop
    ss = 0.0
    for f in fares:
        ss += (f - mean_loop) ** 2
    sd_loop = (ss / (n_loop - 1)) ** 0.5
    ib = final.get("instructor_baseline", {}).get("reproduced", {})
    bridge = run(con, q["B00_billed_to_collected"])[0]
    base_checks = [
        ("Completed trips", 16827, n_loop, ib.get("n"), 0),
        ("Mean fare ($)", 35.93, round(mean_loop, 2), None if ib.get("mean_fare") is None
         else round(ib["mean_fare"], 2), 0.005),
        ("SD of fare, sample ($)", 26.44, round(sd_loop, 2), None if ib.get("sd_fare") is None
         else round(ib["sd_fare"], 2), 0.005),
        ("Billed - failed - refunded = collected ($)", bridge["collected"],
         round(bridge["billed"] - bridge["failed"] - bridge["refunded"], 2),
         round(final["totals"]["collected_revenue"], 2), 0.01),
    ]
    base_rows, all_ok = [], True
    for name, target, loopv, finv, tol in base_checks:
        ok = close(target, loopv, tol) and close(loopv, finv, tol)
        all_ok &= ok
        base_rows.append((name, target, loopv, finv, "✅" if ok else "❌"))

    # -----------------------------------------------------------------
    # Step 1: re-run the planning queries
    # -----------------------------------------------------------------
    counts = {r["tbl"]: r["n"] for r in run(con, q["B01_table_row_counts"])}
    status = {r["status"]: r["n"] for r in run(con, q["B02_trip_status"])}
    pay = {r["status"]: r for r in run(con, q["B03_payment_status"])}
    missing = run(con, q["B04_completed_missing_payment"])[0]["n"]
    dupes = run(con, q["B05_duplicate_payments"])[0]["n"]
    city = {r["city"]: r for r in run(con, q["B06_city_revenue"])}
    drv = {r["city"]: r for r in run(con, q["B07_city_drivers"])}
    fail = {r["city"]: r for r in run(con, q["B08_payment_failure_by_city"])}
    canc = {r["city"]: r for r in run(con, q["B09_cancellation_by_city"])}
    ref = run(con, q["B10_reference_sheet_patterns"])[0]

    rerun = {
        "completed trips": status.get("completed"),
        "cancelled trips": status.get("cancelled"),
        "in-progress trips": status.get("in_progress"),
        "failed payments": pay["failed"]["n"],
        "refunded payments": pay["refunded"]["n"],
        "completed trips missing a payment": missing,
        "trips with duplicate payments": dupes,
        "Houston avg km": drv["Houston"]["avg_km"],
        "New York avg km": drv["New York"]["avg_km"],
    }
    for c in ["Houston", "Los Angeles", "New York", "Chicago"]:
        rerun[f"{c} revenue ($, rounded)"] = round(city[c]["collected_revenue"])
        rerun[f"{c} $/trip"] = city[c]["avg_per_trip"]
        rerun[f"{c} payment fail %"] = fail[c]["fail_rate_pct"]
        rerun[f"{c} cancel %"] = canc[c]["cancel_rate_pct"]

    # -----------------------------------------------------------------
    # Step 2: values from the FINAL analysis (results.json)
    # -----------------------------------------------------------------
    fc = {r["city"]: r for r in final["city_summary"]}
    fs = {r["status"]: r["n_trips"] for r in final["population_checks"]["trip_status_counts"]}
    fpay = {r["city"]: r for r in final["payment_rows"]}
    fcan = {r["city"]: r for r in final["cancel_rows"]}
    final_vals = {
        "completed trips": fs.get("completed"),
        "cancelled trips": fs.get("cancelled"),
        "in-progress trips": fs.get("in_progress"),
        "failed payments": sum(r["n_failed"] for r in final["payment_rows"]),
        "refunded payments": sum(r["n_refunded"] for r in final["payment_rows"]),
        "Houston avg km": round(fc["Houston"]["avg_distance_km"], 2),
        "New York avg km": round(fc["New York"]["avg_distance_km"], 2),
    }
    for c in ["Houston", "Los Angeles", "New York", "Chicago"]:
        final_vals[f"{c} revenue ($, rounded)"] = round(fc[c]["total_collected_revenue"])
        final_vals[f"{c} $/trip"] = round(fc[c]["avg_collected_per_trip"], 2)
        final_vals[f"{c} payment fail %"] = round(100 * fpay[c]["n_failed_or_refunded"] / fpay[c]["n_completed"], 2)
        final_vals[f"{c} cancel %"] = round(100 * fcan[c]["n_cancelled"] / fcan[c]["n_requests"], 2)

    rows = []
    for k, (plan, src) in PLANNING.items():
        r, f = rerun.get(k), final_vals.get(k)
        ok = close(plan, r) and (f is None or close(r, f))
        all_ok &= ok
        rows.append((k, src, plan, r, "—" if f is None else f, "✅" if ok else "❌"))

    # -----------------------------------------------------------------
    # Step 3: THREE NUMBERS CHECKED A SECOND WAY
    # Pull raw rows (no SUM/AVG/GROUP BY in SQL) and add up in Python loops.
    # -----------------------------------------------------------------
    raw = con.execute("""
        SELECT l.city, t.status, p.status, p.amount
        FROM trips t
        JOIN locations l ON l.location_id = t.pickup_location_id
        LEFT JOIN payments p ON p.trip_id = t.trip_id
    """).fetchall()

    # Check 1: Houston collected revenue
    houston_loop = 0.0
    for c, tstat, pstat, amt in raw:
        if c == "Houston" and tstat == "completed" and pstat == "success":
            houston_loop += amt
    houston_loop = round(houston_loop, 2)

    # Check 2: Model A Houston coefficient = Houston mean - Chicago mean
    sums, ns = {}, {}
    for c, tstat, pstat, amt in raw:
        if tstat == "completed":
            sums[c] = sums.get(c, 0.0) + (amt if pstat == "success" else 0.0)
            ns[c] = ns.get(c, 0) + 1
    coef_loop = sums["Houston"] / ns["Houston"] - sums["Chicago"] / ns["Chicago"]
    coef_final = next(t["coef"] for t in final["model_a"]["coefficients"] if t["term"] == "city_Houston")

    # Check 3: chi-square, payment failure x city: sum of (O - E)^2 / E over 8 cells
    obs = {}
    for c, tstat, pstat, amt in raw:
        if tstat == "completed":
            o = obs.setdefault(c, [0, 0])
            o[0 if pstat == "success" else 1] += 1
    N = sum(a + b for a, b in obs.values())
    col = [sum(v[0] for v in obs.values()), sum(v[1] for v in obs.values())]
    chi_loop = 0.0
    for v in obs.values():
        rowt = v[0] + v[1]
        for j in (0, 1):
            e = rowt * col[j] / N
            chi_loop += (v[j] - e) ** 2 / e

    checks = [
        ("Houston collected revenue", city["Houston"]["collected_revenue"], houston_loop,
         fc["Houston"]["total_collected_revenue"], 0.01),
        ("Model A Houston coefficient ($)", round(coef_final, 4), round(coef_loop, 4), round(coef_final, 4), 0.0001),
        ("Chi-square: payment failure × city", round(final["chi2_payment"]["chi2"], 4), round(chi_loop, 4),
         round(final["chi2_payment"]["chi2"], 4), 0.0001),
    ]
    check_rows = []
    for name, sqlv, loopv, finv, tol in checks:
        ok = close(sqlv, loopv, tol) and close(loopv, finv, tol)
        all_ok &= ok
        check_rows.append((name, sqlv, loopv, finv, "✅" if ok else "❌"))

    # -----------------------------------------------------------------
    # Step 4: reference sheet vs database
    # -----------------------------------------------------------------
    ref_rows = []
    for t, (label, val, tol) in REFERENCE_SHEET.items():
        ok = abs(counts[t] - val) <= tol
        ref_rows.append((t, label, f"{counts[t]:,}", "✅ matches" if ok else "⚠️ differs: use the database"))
    pattern_rows = [
        ("Trips cancelled", "~15%", f"{ref['pct_cancelled']}%"),
        ("Cancellations by riders", "70%", f"{ref['pct_cancelled_by_rider']}%"),
        ("Completed trips reviewed", "~60%", f"{ref['pct_completed_reviewed']}%"),
        ("Payments failed or refunded", "2–3%", f"{ref['pct_payments_failed_or_refunded']}%"),
        ("Surge range", "1.5–3.0× (when on)", f"{ref['min_surge']}–{ref['max_surge']}×"),
    ]

    # -----------------------------------------------------------------
    # Step 5: write the report
    # -----------------------------------------------------------------
    md = ["# Baseline Reconciliation",
          "",
          "**Result: " + ("ALL BASELINE NUMBERS MATCH ✅" if all_ok else "MISMATCH FOUND ❌") + "**",
          "",
          "This report re-runs every query from the planning sessions (`queries/00_baseline_queries.sql`) and checks "
          "each result against the number stated during planning and the final analysis (`data/results.json`). "
          "Read-only throughout.",
          "",
          "## 0. Instructor baseline (AGENTS.md)",
          "",
          "Raw `total_fare` values of every completed trip (`queries/00_baseline_queries.sql`, block "
          "`B00_instructor_baseline`) were counted, averaged and turned into a sample SD in plain Python "
          "loops, then compared with the AGENTS.md targets and with `data/results.json`.",
          "",
          "| Number | AGENTS.md target | Python loop | Final analysis | Match |",
          "|---|---:|---:|---:|:-:|"]
    md += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in base_rows]
    md += ["",
           f"Bridge: billed ${bridge['billed']:,.2f} − failed ${bridge['failed']:,.2f} − refunded "
           f"${bridge['refunded']:,.2f} = collected ${bridge['collected']:,.2f}, i.e. "
           f"${bridge['billed'] / bridge['completed_trips']:.2f} billed vs. "
           f"${bridge['collected'] / bridge['completed_trips']:.2f} collected per completed trip.",
           "",
          "## 1. Planning numbers vs. re-run vs. final analysis",
          "",
          "| Number | Stated in | Planning | Re-run today | Final analysis | Match |",
          "|---|---|---:|---:|---:|:-:|"]
    md += [f"| {a} | {b} | {c} | {d} | {e} | {f} |" for a, b, c, d, e, f in rows]
    md += ["",
           "## 2. Three numbers checked a second way",
           "",
           "Method: raw rows were pulled with a plain SELECT (no SUM, AVG or GROUP BY in SQL) and every total was "
           "added up in a Python loop. This is a separate route from the SQL aggregation and from the matrix "
           "math in `stats_by_hand.py`.",
           "",
           "| Number | SQL / hand-coded stats | Python loop (second way) | Final analysis | Match |",
           "|---|---:|---:|---:|:-:|"]
    md += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in check_rows]
    md += ["",
           "Why check 2 works: a regression with only city dummies gives coefficients equal to the difference in "
           "city averages, so basic arithmetic must reproduce the matrix result.",
           "",
           "## 3. Course reference sheet vs. the actual database",
           "",
           "| Table | Reference sheet | Database | Status |",
           "|---|---:|---:|---|"]
    md += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in ref_rows]
    md += ["", "| Built-in pattern | Reference sheet | Database |", "|---|---|---|"]
    md += [f"| {a} | {b} | {c} |" for a, b, c in pattern_rows]
    md += ["",
           "**Where the sheet and the database differ, the analysis uses the database.** The sheet's 'riders 1,700' "
           "and 'reviews ~12,000' do not match the file provided (1,600 and 15,136). This does not affect the "
           "central question, which uses trips, payments and locations; all three match the sheet."]
    out = ROOT / "data" / "baseline_reconciliation.md"
    out.write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("\nSaved data/baseline_reconciliation.md")
    raise SystemExit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
