## In brief

- **Claim:** Rotating monthly across the three U.S.-listed wafer-fab equipment leaders (`ASML`, `AMAT`, `LRCX`) tracks capex-cycle winners (Titman, Wei and Xie, 2004).
- **Rule:** Monthly, hold the top 2 of `{ASML, AMAT, LRCX}` by 126-day return when 200-day return is positive at 25% target vol; else bills.
- **Result:** +8.38%/yr, Sharpe +0.290, DD −91.98%, DSR 0.975 over 11,587 days; candidate.

## Thesis

Semiconductor wafer-fab equipment spending moves in violent multi-year booms and busts. Rotating monthly among lithography (`ASML`), deposition (`AMAT`), and etch (`LRCX`) tests whether trend-filtered relative strength captures cycle leadership without full buy-and-hold volatility.

## Result

From `1981-01-05` to `2026-12-23` (11,587 trading days), `asml-equipment-triopoly-rotation` returned +8.38%/yr at 22.98% volatility (Sharpe +0.290, Sortino +0.418, max drawdown −91.98%, DSR 0.975), earning a `candidate` verdict. Across 35 trades (74.9% in market), it trailed `1/N` (+19.75%/yr, Sharpe +0.519, max drawdown −85.61%) over the full sample because pre-1995 `AMAT`/`LRCX` whipsaws dominated early decades. Post-1996 out-of-sample (7,542 days), it beat `1/N` on Sharpe (+0.710 vs +0.655).

## Caveats

- `ASML` enters only in 1995, leaving the first 14 years concentrated in `AMAT` and `LRCX`.
- Exposure-null (`p = 0.997`) shows the full-sample return reflects long-term semiconductor drift rather than timing alpha.
