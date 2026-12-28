# JPM volatility-managed long trend

## In brief

- **Claim:** Volatility-managed trend following on `JPM` cuts 68% to 74% crisis drawdowns while preserving equity risk-adjusted returns.
- **Rule:** Each month hold `JPM` scaled to a 15% annualized volatility target when trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.
- **Result:** +6.55%/yr net, Sharpe +0.25, max drawdown -45.8% versus buy-and-hold Sharpe +0.40 and -74.9% drawdown over 1981–2026; candidate.

## Thesis

`JPM` carries 34.85% annualized volatility, strong volatility clustering (0.312 lag-1 absolute return autocorrelation), and deep credit-cycle drawdowns (74.02% in 2000–2002 and 68.15% in 2007–2009), as documented in `docs/tickers/JPM.md`. Grounded in Moreira and Muir (2017), scaling exposure inversely by trailing 63-day realized volatility while requiring a positive 200-day trend should cap left-tail losses during banking panics.

## Result

Over 11,588 trading days (`1981-01-05` to `2026-12-24`), the strategy earned `candidate` status with +6.55%/yr net, 13.15% volatility, a net Sharpe of +0.253, and a -45.80% maximum drawdown (cutting buy-and-hold's -74.92% drawdown by 29 percentage points). It passed the deflated Sharpe ratio check (DSR 0.957 vs. 0.95) and trading-speed check (costs took 5% of gross Sharpe). However, it trailed `JPM` buy-and-hold (+12.08%/yr, Sharpe +0.401), failed StepM and excess-after-costs checks, carried a -2.08% ± 1.72% FF5+momentum alpha ($R^2 = 26.0\%$), and lagged after Moreira and Muir's 2015 sample end (+0.65 vs. +0.81 Sharpe). Because `JPM` shows positive daily skew (+0.44) with sharp post-crisis rebounds, sitting in bills after crashes forfeits recovery returns.
