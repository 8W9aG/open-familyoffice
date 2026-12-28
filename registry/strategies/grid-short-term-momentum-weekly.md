# GRID weekly short-term momentum

## In brief

- **Claim:** Weekly 63-day momentum exits `GRID` drawdowns faster than monthly 200-day trend rules (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Each week hold `GRID` at 15% target volatility when trailing 63-day return exceeds zero, else T-bills.
- **Result:** +3.20%/yr net, Sharpe +0.20, max drawdown -28.0% versus buy-and-hold Sharpe +0.54 over 2010–2026; rejected.

## Thesis

Testing a weekly 63-day trend rule against `GRID`'s `13 bps` bid-ask spread and `-0.039` lag-1 daily autocorrelation (`docs/tickers/GRID.md`) checks whether faster crash exits justify higher turnover.

## Result

Over `4,237` trading days (`2010-02-23` to `2026-12-24`), the strategy finished last and was `rejected` with `+3.20%/yr` net, `12.28%` volatility, a `+0.202` net Sharpe ratio (versus `+0.543` buy-and-hold), and a `-28.01%` drawdown. It failed DSR (`0.796` against `0.95`) and StepM, losing `29%` of its pre-cost Sharpe to trading costs and posting `-2.55% ± 2.41%` FF5+Mom alpha (`30.6%` $R^2$) across `488` volume-capped days.
