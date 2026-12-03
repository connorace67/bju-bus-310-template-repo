# Verification report

Each headline number from `analysis.py` was recomputed **a different way** (different SQL, a different algorithm, or an outside library used only here) and compared with `output/results.json`.

**Result: 52 / 52 checks PASS.**

## The three required headline checks

1. **Houston total collected revenue**: analysis $183,343.31 vs. independent sub-query SQL $183,343.31.
2. **Regression coefficients** (Models A, B, C): normal-equation solution vs. `np.linalg.lstsq` (SVD); standard errors vs. `scipy.stats.linregress`; HC3 vs. a QR-based sandwich.
3. **Chi-square, payment failure x city**: hand-coded chi2 = 1.9348, p = 0.5860 vs. `scipy.stats.chi2_contingency(correction=False)`.
4. **One expected count by hand**: Houston x failed/refunded = 4,432 x 468 / 16,827 = 123.2648.

## All checks

| Result | Check | Analysis | Independent | abs diff | Method |
|---|---|---:|---:|---:|---|
| PASS | Houston total collected revenue ($) | 183343 | 183343 | 0.0e+00 | separate SQL (sub-queries, no JOIN) |
| PASS | Total collected revenue, 4 cities ($) | 586738 | 586738 | 0.0e+00 | separate SQL (correlated sub-query) |
| PASS | Model A coef: intercept | 28.3259 | 28.3259 | 9.6e-14 | np.linalg.lstsq (SVD) |
| PASS | Model A coef: city_Houston | 13.0422 | 13.0422 | 1.1e-14 | np.linalg.lstsq (SVD) |
| PASS | Model A coef: city_Los Angeles | 14.6031 | 14.6031 | 1.4e-13 | np.linalg.lstsq (SVD) |
| PASS | Model A coef: city_New York | 0.00323658 | 0.00323658 | 1.2e-13 | np.linalg.lstsq (SVD) |
| PASS | Model A R^2 | 0.0664378 | 0.0664378 | 2.1e-16 | corr(y, y_hat)^2 |
| PASS | Model B coef: intercept | -30.2759 | -30.2759 | 9.1e-13 | np.linalg.lstsq (SVD) |
| PASS | Model B coef: city_Houston | -0.22827 | -0.22827 | 2.1e-13 | np.linalg.lstsq (SVD) |
| PASS | Model B coef: city_Los Angeles | 0.62611 | 0.62611 | 3.5e-13 | np.linalg.lstsq (SVD) |
| PASS | Model B coef: city_New York | 0.31719 | 0.31719 | 1.4e-13 | np.linalg.lstsq (SVD) |
| PASS | Model B coef: distance_km | 1.68537 | 1.68537 | 2.3e-14 | np.linalg.lstsq (SVD) |
| PASS | Model B coef: surge_multiplier | 27.5037 | 27.5037 | 6.0e-13 | np.linalg.lstsq (SVD) |
| PASS | Model B R^2 | 0.810649 | 0.810649 | 4.4e-16 | corr(y, y_hat)^2 |
| PASS | Model C coef: intercept | -0.304568 | -0.304568 | 9.8e-12 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: city_Houston | -0.17198 | -0.17198 | 1.4e-13 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: city_Los Angeles | 0.766693 | 0.766693 | 3.1e-13 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: city_New York | 0.490888 | 0.490888 | 1.2e-13 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: distance_km | 0.0168189 | 0.0168189 | 5.0e-13 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: surge_multiplier | 3.7434 | 3.7434 | 7.5e-12 | np.linalg.lstsq (SVD) |
| PASS | Model C coef: distance_x_surge | 1.32047 | 1.32047 | 3.8e-13 | np.linalg.lstsq (SVD) |
| PASS | Model C R^2 | 0.902557 | 0.902557 | 5.6e-16 | corr(y, y_hat)^2 |
| PASS | Simple OLS slope (y ~ distance) | 1.6784 | 1.6784 | 2.2e-15 | scipy.stats.linregress |
| PASS | Simple OLS slope SE | 0.0126493 | 0.0126493 | 1.7e-18 | scipy.stats.linregress |
| PASS | Simple OLS intercept SE | 0.26954 | 0.26954 | 0.0e+00 | scipy.stats.linregress |
| PASS | Model B p-value: intercept | 0 | 0 | 0.0e+00 | scipy.stats.t.sf |
| PASS | Model B p-value: city_Houston | 0.384922 | 0.384922 | 1.4e-11 | scipy.stats.t.sf |
| PASS | Model B p-value: city_Los Angeles | 0.0237895 | 0.0237895 | 5.6e-13 | scipy.stats.t.sf |
| PASS | Model B p-value: city_New York | 0.202265 | 0.202265 | 1.9e-11 | scipy.stats.t.sf |
| PASS | Model B p-value: distance_km | 0 | 0 | 0.0e+00 | scipy.stats.t.sf |
| PASS | Model B p-value: surge_multiplier | 0 | 0 | 0.0e+00 | scipy.stats.t.sf |
| PASS | Model B HC3 SE: intercept | 0.47621 | 0.47621 | 1.8e-14 | QR-based sandwich |
| PASS | Model B HC3 SE: city_Houston | 0.252207 | 0.252207 | 6.7e-16 | QR-based sandwich |
| PASS | Model B HC3 SE: city_Los Angeles | 0.270915 | 0.270915 | 1.7e-15 | QR-based sandwich |
| PASS | Model B HC3 SE: city_New York | 0.228504 | 0.228504 | 3.1e-16 | QR-based sandwich |
| PASS | Model B HC3 SE: distance_km | 0.0117307 | 0.0117307 | 1.5e-16 | QR-based sandwich |
| PASS | Model B HC3 SE: surge_multiplier | 0.347029 | 0.347029 | 5.8e-15 | QR-based sandwich |
| PASS | Chi-square stat (payment failure) | 1.93484 | 1.93484 | 2.2e-16 | scipy.stats.chi2_contingency |
| PASS | Chi-square p (payment failure) | 0.586039 | 0.586039 | 1.1e-16 | scipy.stats.chi2_contingency |
| PASS | Chi-square df (payment failure) | 3 | 3 | 0.0e+00 | scipy.stats.chi2_contingency |
| PASS | Min expected (payment failure) | 99.5686 | 99.5686 | 0.0e+00 | scipy.stats.chi2_contingency |
| PASS | Chi-square stat (cancellation) | 7.03621 | 7.03621 | 0.0e+00 | scipy.stats.chi2_contingency |
| PASS | Chi-square p (cancellation) | 0.0707527 | 0.0707527 | 2.8e-17 | scipy.stats.chi2_contingency |
| PASS | Chi-square df (cancellation) | 3 | 3 | 0.0e+00 | scipy.stats.chi2_contingency |
| PASS | Min expected (cancellation) | 635.368 | 635.368 | 0.0e+00 | scipy.stats.chi2_contingency |
| PASS | Expected count Houston x failed/refunded | 123.265 | 123.265 | 0.0e+00 | by hand: 4,432 x 468 / 16,827 = 123.2648 |
| PASS | Cramer's V (payment) | 0.0107231 | 0.0107231 | 0.0e+00 | sqrt(chi2 / n) from scipy chi2 |
| PASS | Nested F-test B->C p | 0 | 0 | 0.0e+00 | scipy.stats.f.sf |
| PASS | Decomposition adds up: Houston | 0 | 0 | 0.0e+00 | volume + per-trip vs gap |
| PASS | Decomposition adds up: Los Angeles | -29657.6 | -29657.6 | 0.0e+00 | volume + per-trip vs gap |
| PASS | Decomposition adds up: New York | -46343.5 | -46343.5 | 1.5e-11 | volume + per-trip vs gap |
| PASS | Decomposition adds up: Chicago | -70634.5 | -70634.5 | 0.0e+00 | volume + per-trip vs gap |

_scipy is used only in this file, as an outside referee; the analysis itself computes every statistic by hand in `analysis/stats_by_hand.py`._
