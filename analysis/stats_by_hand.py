"""
stats_by_hand.py
================
BUS 310 Final Project - RideShare city revenue analysis

Every statistical test in this project is computed BY HAND in this file.
No library routine runs a test for us:

    * NOT used: scipy.stats, statsmodels, sklearn, pandas.ols, etc.
    * Used:     Python's `math` module (lgamma, exp, log, sqrt, erf) and
                numpy ONLY for matrix algebra (X'X, solve, inverse).

What is inside (read top to bottom - each block builds on the one before):

    1. Special functions  -> regularized incomplete gamma and beta
    2. Distributions      -> chi-square, Student t, F and Normal tail areas
    3. OLS regression     -> normal equations, SE, t, p, R^2, adj R^2, RMSE, CI,
                             HC3 robust SEs, Pearson r, haversine distance
    4. Chi-square test    -> expected counts, chi^2, df, p, Cramer's V
    5. Proportion CIs     -> Wilson 95% interval for a rate
    6. Decomposition      -> midpoint (symmetric) volume vs per-trip split

The outside-tool cross-checks of these functions live in verify.py.
"""

from __future__ import annotations

import math

import numpy as np

# Numerical tolerances used by the continued fractions / series below.
_EPS = 1e-15        # relative convergence tolerance
_TINY = 1e-300      # guards against dividing by zero inside Lentz's method
_MAX_ITER = 10_000  # iteration cap (convergence happens in far fewer steps)


# =============================================================================
# 1. SPECIAL FUNCTIONS
# =============================================================================
def regularized_gamma_q(a: float, x: float) -> float:
    """Regularized UPPER incomplete gamma function Q(a, x).

    Definition
        Q(a, x) = Gamma(a, x) / Gamma(a)
                = 1 / Gamma(a) * integral_x^inf  t^(a-1) e^(-t) dt

    Why we need it
        The chi-square survival function (the p-value) is
            P(Chi2_df >= x) = Q(df/2, x/2).

    How it is computed (Numerical Recipes, sec. 6.2)
        * if x < a + 1 use the SERIES for the lower part P(a, x):
              P(a,x) = e^(-x) x^a / Gamma(a) * sum_{n>=0} x^n / (a (a+1) ... (a+n))
          and return Q = 1 - P.
        * otherwise use the CONTINUED FRACTION for Q directly
          (modified Lentz algorithm), which converges fast for large x.
        Gamma(a) is handled on the log scale with math.lgamma to avoid overflow.
    """
    if x < 0 or a <= 0:
        raise ValueError("Q(a, x) needs a > 0 and x >= 0")
    if x == 0:
        return 1.0

    # log of the common prefactor  e^(-x) x^a / Gamma(a)
    log_prefactor = -x + a * math.log(x) - math.lgamma(a)

    if x < a + 1.0:
        # ---- Series for P(a, x) ----
        term = 1.0 / a
        total = term
        ap = a
        for _ in range(_MAX_ITER):
            ap += 1.0
            term *= x / ap
            total += term
            if abs(term) < abs(total) * _EPS:
                break
        p_lower = total * math.exp(log_prefactor)
        return max(0.0, 1.0 - p_lower)

    # ---- Continued fraction for Q(a, x) (modified Lentz) ----
    b = x + 1.0 - a
    c = 1.0 / _TINY
    d = 1.0 / b
    h = d
    for i in range(1, _MAX_ITER):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < _TINY:
            d = _TINY
        c = b + an / c
        if abs(c) < _TINY:
            c = _TINY
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < _EPS:
            break
    return math.exp(log_prefactor) * h


def _beta_continued_fraction(a: float, b: float, x: float) -> float:
    """Continued fraction for the incomplete beta function (NR 'betacf').

    Evaluated with the modified Lentz algorithm. The even (d_2m) and odd
    (d_2m+1) coefficients are
        d_2m   =  m (b - m) x / ((a + 2m - 1)(a + 2m))
        d_2m+1 = -(a + m)(a + b + m) x / ((a + 2m)(a + 2m + 1))
    """
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < _TINY:
        d = _TINY
    d = 1.0 / d
    h = d
    for m in range(1, _MAX_ITER):
        m2 = 2 * m
        # even step
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = _TINY if abs(d) < _TINY else d
        c = 1.0 + aa / c
        c = _TINY if abs(c) < _TINY else c
        d = 1.0 / d
        h *= d * c
        # odd step
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = _TINY if abs(d) < _TINY else d
        c = 1.0 + aa / c
        c = _TINY if abs(c) < _TINY else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < _EPS:
            break
    return h


def regularized_beta(x: float, a: float, b: float) -> float:
    """Regularized incomplete beta function I_x(a, b).

    Definition
        I_x(a, b) = B(x; a, b) / B(a, b)
                  = integral_0^x t^(a-1) (1-t)^(b-1) dt / B(a, b)

    Why we need it
        Student-t and F tail probabilities are both special cases of I_x.

    How it is computed
        front = x^a (1-x)^b / (a * B(a,b))          (on the log scale, lgamma)
        If x < (a+1)/(a+b+2) the continued fraction converges quickly:
              I_x(a,b) = front * CF(a, b, x)
        otherwise use the symmetry  I_x(a,b) = 1 - I_(1-x)(b,a).
    """
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    log_front = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                 + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(log_front) * _beta_continued_fraction(a, b, x) / a
    # Same prefactor, continued fraction evaluated at the mirrored point.
    return 1.0 - math.exp(log_front) * _beta_continued_fraction(b, a, 1.0 - x) / b


# =============================================================================
# 2. DISTRIBUTION TAIL AREAS (p-values)
# =============================================================================
def chi2_sf(x: float, df: int) -> float:
    """Chi-square survival function  P(X >= x),  X ~ Chi2(df).

        P(X >= x) = Q(df/2, x/2)       (regularized upper incomplete gamma)
    """
    if x <= 0:
        return 1.0
    return regularized_gamma_q(df / 2.0, x / 2.0)


def t_two_sided_p(t: float, df: float) -> float:
    """Two-sided p-value for a Student-t statistic.

        p = P(|T| >= |t|) = I_{ df / (df + t^2) }( df/2 , 1/2 )

    (Derivation: the t density integrated over both tails reduces to an
    incomplete beta with x = df / (df + t^2).)
    """
    x = df / (df + t * t)
    return regularized_beta(x, df / 2.0, 0.5)


def t_critical(df: float, alpha: float = 0.05) -> float:
    """Critical value t* with P(|T| >= t*) = alpha, found by bisection.

    t_two_sided_p is strictly decreasing in |t|, so a simple bisection on
    [0, 100] converges to machine precision in ~60 steps.
    """
    lo, hi = 0.0, 100.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_two_sided_p(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def f_sf(f: float, df1: float, df2: float) -> float:
    """F-distribution survival function  P(F >= f),  F ~ F(df1, df2).

        P(F >= f) = I_{ df2 / (df2 + df1 f) }( df2/2 , df1/2 )
    """
    if f <= 0:
        return 1.0
    x = df2 / (df2 + df1 * f)
    return regularized_beta(x, df2 / 2.0, df1 / 2.0)


def normal_cdf(z: float) -> float:
    """Standard normal CDF  Phi(z) = 0.5 * (1 + erf(z / sqrt(2)))."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def z_critical(alpha: float = 0.05) -> float:
    """Two-sided normal critical value z* (1.959964 for alpha=0.05), by bisection."""
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 2.0 * (1.0 - normal_cdf(mid)) > alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# =============================================================================
# 3. ORDINARY LEAST SQUARES (normal equations)
# =============================================================================
def ols(X: np.ndarray, y: np.ndarray, names: list[str], alpha: float = 0.05) -> dict:
    """Fit y = X b + e by ordinary least squares, entirely by hand.

    X must already contain a leading column of 1s (the intercept).

    Formulas (n rows, k columns incl. intercept)
        b_hat     = (X'X)^-1 X'y                 normal equations (np.linalg.solve)
        e         = y - X b_hat                  residuals
        SSE       = sum(e^2),  SST = sum((y - ybar)^2)
        s^2       = SSE / (n - k)                residual variance
        Var(b)    = s^2 (X'X)^-1                 coefficient covariance matrix
        SE_j      = sqrt(Var(b)_jj)
        t_j       = b_j / SE_j,    p_j = 2-sided t tail with df = n - k
        CI_j      = b_j +/- t*(df) SE_j
        R^2       = 1 - SSE / SST
        adj R^2   = 1 - (1 - R^2)(n - 1)/(n - k)
        RMSE      = sqrt(SSE / n)                in-sample root mean squared error
        F         = ((SST - SSE)/(k - 1)) / (SSE/(n - k)),  p from F(k-1, n-k)
    """
    n, k = X.shape
    XtX = X.T @ X
    Xty = X.T @ y
    beta = np.linalg.solve(XtX, Xty)          # numpy used for linear algebra only
    resid = y - X @ beta
    sse = float(resid @ resid)
    sst = float(((y - y.mean()) ** 2).sum())
    df_resid = n - k
    s2 = sse / df_resid
    cov = s2 * np.linalg.inv(XtX)
    se = np.sqrt(np.diag(cov))
    t_stats = beta / se
    t_star = t_critical(df_resid, alpha)

    coefs = []
    for j, name in enumerate(names):
        coefs.append({
            "term": name,
            "coef": float(beta[j]),
            "se": float(se[j]),
            "t": float(t_stats[j]),
            "p": t_two_sided_p(float(t_stats[j]), df_resid),
            "ci_low": float(beta[j] - t_star * se[j]),
            "ci_high": float(beta[j] + t_star * se[j]),
        })

    # ---- HC3 heteroskedasticity-robust standard errors (MacKinnon & White 1985)
    #   h_ii   = x_i (X'X)^-1 x_i'                      leverage of row i
    #   Omega  = diag( e_i^2 / (1 - h_ii)^2 )
    #   V_HC3  = (X'X)^-1  X' Omega X  (X'X)^-1         "sandwich" estimator
    # Used because surge MULTIPLIES the fare, so the error spread grows with
    # the fare level (heteroskedasticity) and the classical SE assumes it doesn't.
    XtX_inv = np.linalg.inv(XtX)
    leverage = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
    omega = (resid / (1.0 - leverage)) ** 2
    meat = (X * omega[:, None]).T @ X
    se_hc3 = np.sqrt(np.diag(XtX_inv @ meat @ XtX_inv))
    for j, c in enumerate(coefs):
        c["se_hc3"] = float(se_hc3[j])
        c["t_hc3"] = float(beta[j] / se_hc3[j])
        c["p_hc3"] = t_two_sided_p(c["t_hc3"], df_resid)

    r2 = 1.0 - sse / sst
    f_stat = ((sst - sse) / (k - 1)) / s2
    return {
        "n": int(n),
        "k": int(k),
        "df_resid": int(df_resid),
        "coefficients": coefs,
        "beta": beta,
        "sse": sse,
        "sst": sst,
        "r2": r2,
        "adj_r2": 1.0 - (1.0 - r2) * (n - 1) / df_resid,
        "rmse": math.sqrt(sse / n),
        "resid_se": math.sqrt(s2),
        "f_stat": f_stat,
        "f_p": f_sf(f_stat, k - 1, df_resid),
        "t_critical": t_star,
        "fitted": X @ beta,
        "residuals": resid,
    }


def pearson_r(x: np.ndarray, y: np.ndarray) -> float:
    """Pearson correlation  r = sum((x-xbar)(y-ybar)) / sqrt(sum((x-xbar)^2) sum((y-ybar)^2))."""
    dx, dy = x - x.mean(), y - y.mean()
    return float((dx @ dy) / math.sqrt((dx @ dx) * (dy @ dy)))


def haversine_km(lat1, lon1, lat2, lon2) -> np.ndarray:
    """Great-circle ("straight-line") distance in km between two lat/long points.

        a = sin^2(dlat/2) + cos(lat1) cos(lat2) sin^2(dlon/2)
        d = 2 R asin(sqrt(a)),   R = 6371 km
    """
    lat1, lon1, lat2, lon2 = (np.radians(np.asarray(v, dtype=float)) for v in (lat1, lon1, lat2, lon2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def nested_f_test(small: dict, big: dict) -> dict:
    """Partial F-test: does the bigger model explain significantly more?

        F = ((SSE_small - SSE_big) / q) / (SSE_big / df_big),
        q = number of extra parameters,  p from F(q, df_big).
    """
    q = big["k"] - small["k"]
    f = ((small["sse"] - big["sse"]) / q) / (big["sse"] / big["df_resid"])
    return {"f_stat": f, "df1": q, "df2": big["df_resid"], "p": f_sf(f, q, big["df_resid"])}


def predict(beta: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Predictions y_hat = X b."""
    return X @ beta


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Out-of-sample accuracy:  RMSE = sqrt(mean((y - y_hat)^2)),
    MAE = mean(|y - y_hat|),  R^2 = 1 - SSE/SST (SST around the TEST mean)."""
    err = y_true - y_pred
    sse = float(err @ err)
    sst = float(((y_true - y_true.mean()) ** 2).sum())
    return {
        "n": int(len(y_true)),
        "rmse": math.sqrt(sse / len(y_true)),
        "mae": float(np.abs(err).mean()),
        "r2": 1.0 - sse / sst,
    }


# =============================================================================
# 4. CHI-SQUARE TEST OF INDEPENDENCE
# =============================================================================
def chi_square_independence(observed: list[list[float]]) -> dict:
    """Pearson chi-square test of independence for an r x c table.

    Formulas
        E_ij   = (row_i total * col_j total) / grand total
        chi^2  = sum_ij (O_ij - E_ij)^2 / E_ij
        df     = (r - 1)(c - 1)
        p      = P(Chi2_df >= chi^2)  = Q(df/2, chi^2/2)
        Cramer's V = sqrt( chi^2 / (n * (min(r, c) - 1)) )   effect size, 0..1

    Validity check: every expected count should be >= 5.
    (No Yates continuity correction - it only applies to 2x2 tables.)
    """
    r, c = len(observed), len(observed[0])
    row_tot = [sum(row) for row in observed]
    col_tot = [sum(observed[i][j] for i in range(r)) for j in range(c)]
    n = sum(row_tot)

    expected = [[row_tot[i] * col_tot[j] / n for j in range(c)] for i in range(r)]
    contributions = [[(observed[i][j] - expected[i][j]) ** 2 / expected[i][j]
                      for j in range(c)] for i in range(r)]
    chi2 = sum(sum(row) for row in contributions)
    df = (r - 1) * (c - 1)
    return {
        "observed": observed,
        "expected": expected,
        "contributions": contributions,
        "row_totals": row_tot,
        "col_totals": col_tot,
        "n": n,
        "chi2": chi2,
        "df": df,
        "p": chi2_sf(chi2, df),
        "cramers_v": math.sqrt(chi2 / (n * (min(r, c) - 1))),
        "min_expected": min(min(row) for row in expected),
    }


# =============================================================================
# 5. CONFIDENCE INTERVAL FOR A PROPORTION
# =============================================================================
def wilson_ci(successes: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Wilson score interval for a proportion p = successes / n.

        center = (p + z^2/(2n)) / (1 + z^2/n)
        half   = z / (1 + z^2/n) * sqrt( p(1-p)/n + z^2/(4 n^2) )

    Preferred over the textbook Wald interval because it behaves well for
    small rates (our failure rates are ~3%).
    """
    z = z_critical(alpha)
    p = successes / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z / denom * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return center - half, center + half


# =============================================================================
# 6. REVENUE GAP DECOMPOSITION
# =============================================================================
def midpoint_decomposition(n_city: float, avg_city: float,
                           n_ref: float, avg_ref: float) -> dict:
    """Split a revenue gap into a VOLUME effect and a PER-TRIP effect.

    Revenue = trips x average revenue per trip, i.e.  R = N * A.

    Gap = R_city - R_ref = N_c A_c - N_r A_r. Using the midpoint (symmetric)
    weights:

        volume effect   = (N_c - N_r) * (A_c + A_r) / 2
        per-trip effect = (A_c - A_r) * (N_c + N_r) / 2

    Multiply out and the two terms add up to N_c A_c - N_r A_r EXACTLY, with
    no leftover "interaction" term and no arbitrary choice of which factor to
    change first (the result is the same whichever city is the reference).
    """
    volume = (n_city - n_ref) * (avg_city + avg_ref) / 2.0
    per_trip = (avg_city - avg_ref) * (n_city + n_ref) / 2.0
    gap = n_city * avg_city - n_ref * avg_ref
    return {"gap": gap, "volume_effect": volume, "per_trip_effect": per_trip,
            "check_residual": gap - volume - per_trip}
