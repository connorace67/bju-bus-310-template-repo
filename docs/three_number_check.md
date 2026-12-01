# Three-Number Check

The assignment requires three numbers to be checked by hand or with another tool. Each headline number below was checked **three separate ways**: the Python agent's hand-coded statistics, the Devil's Advocate's separate recomputation (done without seeing the Python agent's work), and a final check that recomputed each number from scratch in its own way.

| # | Number | Python analysis (hand-coded) | Devil's Advocate (blind, separate tools) | Final check (different method) | Result |
|---|---|---|---|---|---|
| 1 | Houston collected revenue | $183,343.31 | $183,343.31 | $183,343.31 (sub-query on `payments` only, no join) | ✅ Match |
| 2 | Chi-square, payment failure × city | χ² = 1.935 | χ² = 1.9348 (scipy) | χ² = 1.935 (Σ(O−E)²/E summed by hand over the 8 cells) | ✅ Match |
| 3 | Model A Houston coefficient | +$13.04 | +$13.042 | +$13.042 (Houston average − Chicago average; with only city dummies, OLS coefficients equal differences in group means) | ✅ Match |

**Why #3 is a strong check:** a regression that has only city dummies must give coefficients equal to the difference in city averages. Getting the same number from basic arithmetic shows the matrix math in `stats_by_hand.py` is correct.

**Re-run the final check:**
```sql
-- 1. Houston revenue, computed without a join
SELECT SUM(amount) FROM payments
WHERE status = 'success'
  AND trip_id IN (SELECT trip_id FROM trips
                  WHERE status = 'completed'
                    AND pickup_location_id IN (SELECT location_id FROM locations WHERE city = 'Houston'));
```

The other 52 automated checks are listed in [`output/verification.md`](../output/verification.md).
