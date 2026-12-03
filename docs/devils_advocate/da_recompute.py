"""
Devil's-advocate independent recomputation for the BUS 310 RideShare analysis.

Read-only access to the database. Run with:  python3 -I da_recompute.py
Outputs: da_numbers.json (same folder).

Libraries: numpy (OLS via lstsq, own SEs), scipy.stats (t / F / chi2 distributions,
chi2_contingency as the outside check), pandas, scikit-learn (coefficient cross-check).
statsmodels is NOT installed in this environment, so SEs are computed by hand
(classical and HC3 robust) and coefficients are cross-checked against sklearn.
"""
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
DB = str(HERE.parent.parent / "rideshare.db")  # course DB at the repo root
OUT = HERE / "da_numbers.json"
con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

SQL_ALL = """
SELECT t.trip_id, t.status, t.requested_at, t.started_at, t.completed_at,
       t.distance_km, t.duration_mins, t.base_fare, t.surge_multiplier, t.total_fare,
       t.payment_method,
       lp.city AS city, ld.city AS drop_city, lp.zone_type AS pickup_zone,
       ld.zone_type AS drop_zone,
       p.amount, p.method AS pay_method, p.status AS pay_status, p.paid_at
FROM trips t
JOIN locations lp ON lp.location_id = t.pickup_location_id
JOIN locations ld ON ld.location_id = t.dropoff_location_id
LEFT JOIN payments p ON p.trip_id = t.trip_id
"""
df = pd.read_sql(SQL_ALL, con)
for c in ["requested_at", "started_at", "completed_at", "paid_at"]:
    df[c] = pd.to_datetime(df[c])

CITIES = ["Chicago", "Houston", "Los Angeles", "New York"]  # Chicago = baseline
comp = df[df.status == "completed"].copy()
comp["collected"] = np.where(comp.pay_status == "success", comp.amount, 0.0)
comp["bad_pay"] = comp.pay_status.isin(["failed", "refunded"]).astype(int)

R = {}

# ---------------------------------------------------------------- 1. headline
SQL_HEADLINE = """
SELECT l.city, COUNT(*) AS trips,
       ROUND(SUM(CASE WHEN p.status='success' THEN p.amount ELSE 0 END),2) AS collected,
       ROUND(AVG(CASE WHEN p.status='success' THEN p.amount ELSE 0 END),4) AS per_trip
FROM trips t JOIN payments p ON p.trip_id=t.trip_id
JOIN locations l ON l.location_id=t.pickup_location_id
WHERE t.status='completed' GROUP BY l.city ORDER BY collected DESC
"""
head_sql = pd.read_sql(SQL_HEADLINE, con)
head = comp.groupby("city").agg(
    trips=("trip_id", "size"), collected=("collected", "sum"), per_trip=("collected", "mean"),
    gross_fare=("total_fare", "sum"), avg_km=("distance_km", "mean"),
    avg_min=("duration_mins", "mean"), surge_share=("surge_multiplier", lambda s: (s > 1).mean()),
    bad_pay_rate=("bad_pay", "mean"),
)
head["fare_per_km"] = head.gross_fare / comp.groupby("city").distance_km.sum()
head["min_per_km"] = comp.groupby("city").duration_mins.sum() / comp.groupby("city").distance_km.sum()
head["collection_rate"] = head.collected / head.gross_fare
assert np.allclose(head_sql.set_index("city").loc[head.index, "collected"], head.collected.round(2))
R["headline"] = head.round(4).reset_index().to_dict(orient="records")
R["headline_sql"] = SQL_HEADLINE.strip()

# ------------------------------------------------- 1b. gap decomposition
# Revenue = N * avg. Symmetric (midpoint / Shapley) split of the gap vs Houston.
dec = []
H = head.loc["Houston"]
for c in CITIES:
    if c == "Houston":
        continue
    X = head.loc[c]
    gap = H.collected - X.collected
    vol = (H.trips - X.trips) * (H.per_trip + X.per_trip) / 2
    avg = (H.per_trip - X.per_trip) * (H.trips + X.trips) / 2
    dec.append(dict(vs=c, gap=round(gap, 2), volume_effect=round(vol, 2),
                    per_trip_effect=round(avg, 2), check=round(vol + avg - gap, 6)))
R["gap_decomposition_vs_houston_midpoint"] = dec

# ------------------------------------------------ 2. fare formula discovery
X = np.c_[np.ones(len(df)), df.distance_km, df.duration_mins]
b, *_ = np.linalg.lstsq(X, df.base_fare.to_numpy(), rcond=None)
resid = df.base_fare - X @ b
R["fare_formula"] = dict(
    base_fare_eq=f"base_fare = {b[0]:.4f} + {b[1]:.4f}*distance_km + {b[2]:.4f}*duration_mins",
    max_abs_resid=float(np.abs(resid).max()),
    total_eq_base_x_surge_mismatches=int((np.abs(df.total_fare - (df.base_fare * df.surge_multiplier).round(2)) > 0.011).sum()),
    per_city={c: np.linalg.lstsq(np.c_[np.ones((df.city == c).sum()), df.loc[df.city == c, ["distance_km", "duration_mins"]]],
                                 df.loc[df.city == c, "base_fare"].to_numpy(), rcond=None)[0].round(4).tolist() for c in CITIES},
)


# ------------------------------------------------------------- 3. OLS helper
def ols(y, Xdf):
    X = np.c_[np.ones(len(Xdf)), Xdf.to_numpy(dtype=float)]
    names = ["const"] + list(Xdf.columns)
    y = np.asarray(y, float)
    n, k = X.shape
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ beta
    sse = e @ e
    sst = ((y - y.mean()) ** 2).sum()
    r2 = 1 - sse / sst
    adj = 1 - (1 - r2) * (n - 1) / (n - k)
    s2 = sse / (n - k)
    XtXi = np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(s2 * XtXi))
    # HC3 robust
    h = np.einsum("ij,jk,ik->i", X, XtXi, X)
    meat = X.T @ (X * (e ** 2 / (1 - h) ** 2)[:, None])
    se_hc3 = np.sqrt(np.diag(XtXi @ meat @ XtXi))
    t = beta / se
    p = 2 * stats.t.sf(np.abs(t), n - k)
    p_hc3 = 2 * stats.t.sf(np.abs(beta / se_hc3), n - k)
    F = (r2 / (k - 1)) / ((1 - r2) / (n - k))
    # Breusch-Pagan (Koenker) : n*R2 of e^2 on X
    u = e ** 2
    g, *_ = np.linalg.lstsq(X, u, rcond=None)
    r2u = 1 - ((u - X @ g) ** 2).sum() / ((u - u.mean()) ** 2).sum()
    bp = n * r2u
    return dict(
        n=int(n), k=int(k), r2=float(r2), adj_r2=float(adj), rmse=float(np.sqrt(s2)),
        F=float(F), F_p=float(stats.f.sf(F, k - 1, n - k)),
        breusch_pagan_LM=float(bp), breusch_pagan_p=float(stats.chi2.sf(bp, k - 1)),
        coefs={nm: dict(b=float(bi), se=float(si), t=float(ti), p=float(pi), se_hc3=float(sh), p_hc3=float(ph))
               for nm, bi, si, ti, pi, sh, ph in zip(names, beta, se, t, p, se_hc3, p_hc3)},
    ), e, X @ beta


dummies = pd.get_dummies(comp.city)[CITIES[1:]].astype(float)
dummies.columns = ["Houston", "Los_Angeles", "New_York"]
XA = dummies
XB = pd.concat([dummies, comp[["distance_km", "surge_multiplier"]].reset_index(drop=True).set_axis(dummies.index)], axis=1)
XB = pd.concat([dummies.reset_index(drop=True), comp[["distance_km", "surge_multiplier"]].reset_index(drop=True)], axis=1)
XA = XA.reset_index(drop=True)
y = comp.collected.reset_index(drop=True)

mA, eA, fA = ols(y, XA)
mB, eB, fB = ols(y, XB)
R["model_A_city_only"] = mA
R["model_B_city_distance_surge"] = mB

# sklearn coefficient cross-check
from sklearn.linear_model import LinearRegression
skB = LinearRegression().fit(XB, y)
R["sklearn_check_model_B"] = dict(intercept=float(skB.intercept_), coefs=dict(zip(XB.columns, map(float, skB.coef_))),
                                  r2=float(skB.score(XB, y)))

# VIF
def vif(Xdf):
    out = {}
    for c in Xdf.columns:
        others = Xdf.drop(columns=c)
        Xo = np.c_[np.ones(len(others)), others.to_numpy(float)]
        g, *_ = np.linalg.lstsq(Xo, Xdf[c].to_numpy(float), rcond=None)
        r2 = 1 - ((Xdf[c] - Xo @ g) ** 2).sum() / ((Xdf[c] - Xdf[c].mean()) ** 2).sum()
        out[c] = float(1 / (1 - r2))
    return out
R["vif_model_B"] = vif(XB)

# ------------------------------------------- 3b. alternative specifications
comp_r = comp.reset_index(drop=True)
alt = {}
# (i) success-only (drop failed/refunded)
ok = comp_r.pay_status == "success"
alt["B_success_only"] = ols(comp_r.loc[ok, "collected"], XB.loc[ok])[0]
# (ii) gross fare instead of collected
alt["B_gross_total_fare"] = ols(comp_r.total_fare, XB)[0]
# (iii) add distance*surge interaction (the true fare is multiplicative)
XC = XB.copy(); XC["dist_x_surge"] = XC.distance_km * XC.surge_multiplier
alt["C_with_dist_x_surge"] = ols(y, XC)[0]
# (iv) Duration included (LEAKY: measured after trip) - to show how deterministic fare is
XD = XC.copy(); XD["duration_mins"] = comp_r.duration_mins; XD["dur_x_surge"] = XD.duration_mins * XD.surge_multiplier
alt["D_leaky_with_duration_gross"] = ols(comp_r.total_fare, XD)[0]
# (v) HC3 is in each model already
R["alternative_models"] = {k: dict(r2=v["r2"], adj_r2=v["adj_r2"], rmse=v["rmse"],
                                   coefs={c: dict(b=round(x["b"], 4), se=round(x["se"], 4), p=x["p"], se_hc3=round(x["se_hc3"], 4))
                                          for c, x in v["coefs"].items()}) for k, v in alt.items()}

# residual diagnostics for Model B
resid_by_bin = pd.DataFrame({"e": eB, "d": XB.distance_km}).groupby(pd.cut(XB.distance_km, [0, 5, 10, 20, 30, 40, 50, 70])).e.mean()
R["model_B_residual_mean_by_distance_bin"] = {str(k): round(float(v), 3) for k, v in resid_by_bin.items()}
R["model_B_residual_mean_by_surge_bin"] = {str(k): round(float(v), 3) for k, v in pd.Series(eB).groupby(pd.cut(XB.surge_multiplier, [0.99, 1.0, 1.5, 2.0, 2.5, 3.0])).mean().items()}
R["model_B_residual_skew_kurt"] = dict(skew=float(stats.skew(eB)), excess_kurtosis=float(stats.kurtosis(eB)),
                                       share_exactly_zero_y=float((y == 0).mean()))

# ------------------------------------------------------------- 4. chi-square
def chi(tab, name):
    chi2, p, dof, exp = stats.chi2_contingency(tab.to_numpy(), correction=False)
    n = tab.to_numpy().sum()
    V = np.sqrt(chi2 / (n * (min(tab.shape) - 1)))
    # hand recompute
    obs = tab.to_numpy(float)
    e2 = obs.sum(1, keepdims=True) * obs.sum(0, keepdims=True) / n
    chi_hand = ((obs - e2) ** 2 / e2).sum()
    return dict(table=tab.to_dict(), chi2=float(chi2), chi2_hand=float(chi_hand), dof=int(dof), p=float(p),
                cramers_v=float(V), min_expected=float(exp.min()),
                rates={k: float(v) for k, v in (tab.iloc[:, 1] / tab.sum(1)).items()})

tab1 = pd.crosstab(comp.city, comp.bad_pay)
R["chi2_city_x_failed_refunded"] = chi(tab1, "pay")
req = df[df.status.isin(["completed", "cancelled"])]
tab2 = pd.crosstab(req.city, (req.status == "cancelled").astype(int))
R["chi2_city_x_cancelled"] = chi(tab2, "cancel")
# robustness: include in_progress as non-cancelled
tab2b = pd.crosstab(df.city, (df.status == "cancelled").astype(int))
R["chi2_city_x_cancelled_incl_in_progress"] = {k: v for k, v in chi(tab2b, "c").items() if k != "table"}
# failed vs refunded separately (3 categories)
tab3 = pd.crosstab(comp.city, comp.pay_status)
c3 = stats.chi2_contingency(tab3.to_numpy(), correction=False)
R["chi2_city_x_paystatus_3way"] = dict(table=tab3.to_dict(), chi2=float(c3[0]), dof=int(c3[2]), p=float(c3[1]),
                                       cramers_v=float(np.sqrt(c3[0] / (tab3.to_numpy().sum() * 2))))

# ------------------------------------------------------- 5. attack checks
chk = {}
chk["pickup_vs_dropoff_city_differ"] = int((df.city != df.drop_city).sum())
chk["payments_amount_ne_total_fare"] = int((np.abs(comp.amount - comp.total_fare) > 0.005).sum())
chk["payment_method_mismatch"] = int((comp.payment_method != comp.pay_method).sum())
chk["payments_per_completed_trip_max"] = int(pd.read_sql("select max(c) m from (select count(*) c from payments group by trip_id)", con).m[0])
chk["payments_on_non_completed"] = int(pd.read_sql("select count(*) n from payments p join trips t using(trip_id) where t.status<>'completed'", con).n[0])
chk["nonpositive_values"] = int(((df.distance_km <= 0) | (df.total_fare <= 0) | (df.duration_mins <= 0) | (df.base_fare <= 0)).sum())
chk["surge_outside_1_3"] = int(((df.surge_multiplier < 1) | (df.surge_multiplier > 3)).sum())
chk["surge_share_gt1_by_status"] = df.groupby("status").surge_multiplier.apply(lambda s: float((s > 1).mean())).to_dict()
chk["distance_by_status"] = df.groupby("status").distance_km.agg(["mean", "std", "min", "max"]).round(3).to_dict(orient="index")
chk["distance_ks_cancelled_vs_completed_p"] = float(stats.ks_2samp(df.loc[df.status == "cancelled", "distance_km"], df.loc[df.status == "completed", "distance_km"]).pvalue)
chk["corr_distance_duration_by_status"] = df.groupby("status").apply(lambda g: float(g.distance_km.corr(g.duration_mins)), include_groups=False).to_dict()
chk["cancelled_have_started_at_share"] = float(df.loc[df.status == "cancelled", "started_at"].notna().mean())
chk["cancelled_have_duration_share"] = float(df.loc[df.status == "cancelled", "duration_mins"].notna().mean())
chk["completed_duration_equals_completed_minus_started"] = float(((comp.completed_at - comp.started_at).dt.total_seconds() / 60 == comp.duration_mins).mean())
chk["date_range_by_city"] = df.groupby("city").requested_at.agg(["min", "max"]).astype(str).to_dict(orient="index")
chk["completed_by_city_year"] = pd.crosstab(comp.city, comp.requested_at.dt.year).to_dict(orient="index")
months = comp.requested_at.dt.to_period("M")
chk["months_covered_by_city"] = comp.groupby("city").requested_at.apply(lambda s: int(s.dt.to_period("M").nunique())).to_dict()
chk["in_progress_count"] = int((df.status == "in_progress").sum())
chk["in_progress_by_year"] = df[df.status == "in_progress"].requested_at.dt.year.value_counts().sort_index().to_dict()
chk["refund_failed_amount_vs_fare"] = comp.groupby("pay_status")[["amount", "total_fare", "distance_km"]].mean().round(3).to_dict(orient="index")
chk["lost_revenue_failed_refunded_by_city"] = comp[comp.bad_pay == 1].groupby("city").amount.sum().round(2).to_dict()
chk["zero_collected_share"] = float((comp.collected == 0).mean())
# rank stability: gross fare vs collected
chk["rank_gross"] = head.gross_fare.sort_values(ascending=False).index.tolist()
chk["rank_collected"] = head.collected.sort_values(ascending=False).index.tolist()
# Simpson check: avg per trip by city x pickup zone type
sz = comp.pivot_table(index="city", columns="pickup_zone", values="collected", aggfunc="mean").round(2)
szn = comp.pivot_table(index="city", columns="pickup_zone", values="collected", aggfunc="size")
chk["per_trip_by_city_zone"] = sz.to_dict(orient="index")
chk["n_by_city_zone"] = szn.to_dict(orient="index")
chk["distance_by_city_zone"] = comp.pivot_table(index="city", columns="pickup_zone", values="distance_km", aggfunc="mean").round(2).to_dict(orient="index")
# distance mixed across cities: per-trip at matched distance bins
bins = pd.cut(comp.distance_km, [0, 5, 10, 15, 20, 30, 40, 70])
chk["per_trip_by_city_distance_bin"] = {str(k): v for k, v in comp.groupby([bins, "city"], observed=True).collected.mean().round(2).unstack().to_dict(orient="index").items()}
chk["min_per_km_by_city"] = head.min_per_km.round(4).to_dict()
# yearly revenue to show 2024 is half-year
chk["collected_by_city_year"] = comp.pivot_table(index="city", columns=comp.requested_at.dt.year, values="collected", aggfunc="sum").round(2).to_dict(orient="index")
# drivers/cost data availability
chk["tables"] = pd.read_sql("select name from sqlite_master where type='table'", con).name.tolist()
R["attack_checks"] = chk

# ------------------------------------------------------- 6. hand-check numbers
R["hand_checks"] = dict(
    houston_avg=float(head.loc["Houston", "collected"] / head.loc["Houston", "trips"]),
    model_A_houston_coef_equals_mean_diff=float(head.loc["Houston", "per_trip"] - head.loc["Chicago", "per_trip"]),
    model_A_const_equals_chicago_mean=float(head.loc["Chicago", "per_trip"]),
)

def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o

OUT.write_text(json.dumps(clean(R), indent=2, default=str))
print("wrote", OUT)
