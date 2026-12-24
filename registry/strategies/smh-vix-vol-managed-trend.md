## In brief

- **Claim:** Volatility-managed trend following with a `VIXCLS < 30` gate avoids high-volatility semiconductor selloffs (Moreira and Muir, 2017; Brown et al., 2021).
- **Rule:** Weekly, hold `SMH` at 20% target vol when 200-day `SMH` return is positive and `VIXCLS` is below 30; else bills.
- **Result:** +7.46%/yr, Sharpe +0.436, DD −40.15%, DSR 0.987 over 6,474 days; candidate.

## Thesis

`SMH` exhibits persistent volatility clustering (lag-1 absolute autocorrelation 0.249) and suffers negative daily returns at nearly double normal volatility during VIX spikes. Combining a 200-day uptrend filter, a `VIXCLS < 30` gate, and 20% volatility targeting tests whether crisis avoidance improves risk-adjusted compounding on `SMH`.

## Result

From `2001-03-27` to `2026-12-23` (6,474 trading days), `smh-vix-vol-managed-trend` returned +7.46%/yr at 15.92% volatility (Sharpe +0.436, Sortino +0.611, max drawdown −40.15%, DSR 0.987), earning a `candidate` verdict. Out of sample after 2015, Sharpe rose to +0.979. Across the full sample it cut max drawdown by 32.8 percentage points versus buy-and-hold `SMH` (−40.15% vs. −72.98%) while invested 64.5% of days across 41 trades, though full-sample Sharpe trailed buy-and-hold (+0.436 vs. +0.499).

## Caveats

- Whipsaws during the choppy 2001–2008 semiconductor slump weighed on full-sample Sharpe.
- Volatility scaling trims position size during fast post-crash rebounds.
