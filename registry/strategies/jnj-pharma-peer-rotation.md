## In brief

- **Claim:** Rotating monthly across five US large-cap pharma leaders (`JNJ`, `LLY`, `MRK`, `ABBV`, `PFE`) harvests the medical innovation premium (Koijen, Philipson and Uhlig, 2016).
- **Rule:** Monthly, hold the top 2 of `{JNJ, LLY, MRK, ABBV, PFE}` by 126-day return when 200-day return is positive at 18% target vol; else bills.
- **Result:** +8.80%/yr, Sharpe +0.302, DD −66.44%, DSR 0.992 over 16,141 days; candidate.

## Thesis

Pharmaceutical equities earn a policy-risk premium while diverging sharply across patent cliffs and blockbuster drug launches. Selecting the top two names by 126-day return inside a positive 200-day trend tests whether momentum concentrates capital in winning pipelines and exits expiring franchises.

## Result

From `1962-11-02` to `2026-12-23` (16,141 trading days), `jnj-pharma-peer-rotation` returned +8.81%/yr at 17.27% volatility (Sharpe +0.303, Sortino +0.436, max drawdown −66.44%, DSR 0.992), earning a `candidate` verdict. It trailed `1/N` (+14.49%/yr, Sharpe +0.526, max drawdown −52.95%) and suffered a deeper maximum drawdown during concentrated pharma reversals across 34 trades (89.0% in market). Post-2012 out-of-sample Sharpe improved sharply to +0.837 (vs benchmark +1.050).

## Caveats

- `ABBV` spins off from `ABT` in 2013 and `LLY`/`PFE` start in 1972, so early decades span fewer names.
- Concentrating into two pharma stocks increased worst-case drawdown beyond `1/N`'s −52.95%, and the exposure-null test fails (`p = 1.000`).
