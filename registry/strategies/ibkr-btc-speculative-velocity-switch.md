## In brief

- **Claim:** Switching monthly between `IBKR` and `BTC-USD` harvests retail speculative velocity across regulated equities and crypto while stepping aside during crypto winters (D'Avolio, 2002).
- **Rule:** Monthly, hold the stronger of `IBKR` or `BTC-USD` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +12.65%/yr, Sharpe +0.652, DD -45.87%, DSR 0.998 over 6,034 days; candidate.

## Thesis

Retail risk appetite drives both spot Bitcoin cycles and hard-to-borrow stock-lending specials plus options turnover at `IBKR`, yet daily correlation between the two is only 0.194. Monthly dual momentum tests whether rotating into the stronger speculative venue preserves double-digit compounding while moderating crypto drawdowns.

## Result

From `2008-03-04` to `2026-12-25` (6,034 trading days), `ibkr-btc-speculative-velocity-switch` returned +12.65%/yr at 19.12% volatility (Sharpe +0.652, Sortino +0.950, max drawdown −45.87%, DSR 0.998), earning a `candidate` verdict and passing StepM. Across 15 trades (74.5% time in market), it cut `1/N`'s −62.99% drawdown by 17.1 percentage points while trailing `1/N` Sharpe (+0.652 vs +0.782; OOS +0.730 vs +0.803).

## Caveats

- Volatility targeting caps `BTC-USD` position size during parabolic rallies, giving up upside relative to unscaled `1/N`.
- Fails `excess after costs and tax` and exposure null (`p = 0.924`) despite passing DSR and StepM.
