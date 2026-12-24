## In brief

- **Claim:** Holding `ASML` only when the euro strengthens against the U.S. dollar captures currency tailwinds for a euro-reporting NASDAQ issuer (Bodnar, Dumas and Marston, 2002).
- **Rule:** Weekly, hold `ASML` at 25% target vol when `DEXUSEU` 63-bar return and `ASML` 126-day return are positive; else bills.
- **Result:** +5.95%/yr, Sharpe +0.340, DD −35.97%, DSR 0.963 over 6,964 days; candidate.

## Thesis

ASML reports financial statements in euros while its New York Registry Shares trade on NASDAQ in dollars. Conditioning `ASML` trend exposure on positive 63-bar `DEXUSEU` momentum tests whether euro appreciation improves USD risk-adjusted returns.

## Result

From `1999-04-20` to `2026-12-23` (6,964 trading days), `asml-euro-fx-regime` returned +5.95%/yr at 14.28% volatility (Sharpe +0.340, Sortino +0.499, max drawdown −35.97%, DSR 0.963), earning a `candidate` verdict. Across 76 trades (33.4% in market), it slashed `ASML`'s −90.00% buy-and-hold drawdown by 54.0 percentage points while trailing buy-and-hold Sharpe (+0.340 vs +0.560). The entire post-euro sample runs after the 1995 paper cutoff (Sharpe +0.488 vs +0.607).

## Caveats

- Sitting in bills 66.6% of the time forfeits substantial compounding during strong-dollar semiconductor bull runs.
- Exposure-null (`p = 0.713`) confirms no excess alpha over exposure-matched buy-and-hold.
