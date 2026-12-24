## In brief

- **Claim:** Rotating monthly across `ASML` and major chipmaker customers (`NVDA`, `INTC`, `MU`, `AVGO`) captures capex-margin shifts (Cohen and Frazzini, 2008).
- **Rule:** Monthly, hold the top 2 of `{ASML, NVDA, INTC, MU, AVGO}` by 126-day return when 200-day return is positive at 25% target vol; else bills.
- **Result:** +18.46%/yr, Sharpe +0.641, DD −69.82%, DSR 1.000 over 11,587 days; candidate.

## Thesis

During semiconductor cycles, excess profits rotate between upstream lithography monopolies (`ASML`), fabless AI designers (`NVDA`, `AVGO`), integrated manufacturers (`INTC`), and memory producers (`MU`). Monthly relative-strength rotation tests whether following price leadership beats static equal-weight exposure.

## Result

From `1981-01-05` to `2026-12-23` (11,587 trading days), `asml-wafer-capex-rotation` returned +18.46%/yr at 24.66% volatility (Sharpe +0.641, Sortino +0.943, max drawdown −69.82%, DSR 1.000), earning a `candidate` verdict. Across just 19 trades (83.0% in market), it beat `1/N` (+26.08%/yr, 45.16% vol, Sharpe +0.632, Sortino +0.927, DD −85.45%) on full-sample Sharpe, Sortino, and drawdown. It also beat `1/N` both pre-2004 (+0.672 vs +0.611) and post-2004 OOS (+0.933 vs +0.913).

## Caveats

- Constituents enter asynchronously (`ASML` 1995, `NVDA` 1999, `AVGO` 2009), so early decades hold a narrower subset.
- Selecting 2026 semiconductor winners introduces survivorship bias; exposure-null (`p = 0.614`) does not reject luck alone.
