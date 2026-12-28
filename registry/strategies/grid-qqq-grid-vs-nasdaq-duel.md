# GRID versus QQQ infrastructure-and-Nasdaq duel

## In brief

- **Claim:** Switching between grid infrastructure `GRID` and mega-cap tech `QQQ` captures alternating growth leadership while capping crash drawdowns (Sadorsky, 2012; Antonacci, 2014).
- **Rule:** Each month hold the stronger of `GRID` or `QQQ` by 126-day return when 200-day return exceeds zero, at 15% target volatility, else T-bills.
- **Result:** +5.49%/yr net, Sharpe +0.33, max drawdown -32.2% versus 1/N Sharpe +0.31 over 2000–2026; candidate.

## Thesis

Sadorsky (2012) shows that clean-energy equities correlate strongly with technology equities under shifting macro regimes (`docs/tickers/GRID.md`). Monthly dual momentum between `GRID` and `QQQ` tests whether rotating into the leading growth sleeve beats static `1/N`.

## Result

Over `6,785` trading days (`2000-01-04` to `2026-12-24`), this duel earned `candidate` status with `+5.49%/yr` net, `14.10%` volatility, a `+0.327` net Sharpe ratio (beating `1/N`'s `+0.289`), and a `-32.23%` drawdown (versus `-82.96%` for `1/N`). It narrowly passed DSR (`0.955`) and trading speed (`14%` cost drag), with `-0.52% ± 1.82%` FF5+Mom alpha (`51.9%` $R^2$), while failing StepM and the shared pool (`null p = 0.643`). Over `GRID`'s live era (`2009-11-17` to `2026-12-24`), it returned `+7.04%/yr` at `15.72%` volatility and `-32.23%` drawdown.
