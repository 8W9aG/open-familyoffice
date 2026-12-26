## In brief

- **Claim:** Switching monthly between `IBKR` and `QQQ` captures rate-hike regimes where rising yields compress Nasdaq multiples while widening brokerage net interest spreads (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `IBKR` or `QQQ` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +11.25%/yr, Sharpe +0.625, DD -28.56%, DSR 0.999 over 6,785 days; candidate.

## Thesis

`IBKR` benefits from NASDAQ equity and options turnover during tech bull runs, yet outperforms `QQQ` during rate-tightening cycles when net interest margins expand. Monthly dual momentum tests whether alternating between the brokerage platform and the Nasdaq-100 index avoids deep tech drawdowns while preserving long-run compounding.

## Result

From `2000-01-04` to `2026-12-24` (6,785 trading days), `ibkr-qqq-broker-vs-nasdaq-core` returned +11.25%/yr at 17.72% volatility (Sharpe +0.625, Sortino +0.889, max drawdown −28.56%, DSR 0.999), earning a `candidate` verdict and passing StepM. Across 18 trades (77.5% time in market), it beat `1/N` on annual return (+11.25% vs +7.75%) and full-sample Sharpe (+0.625 vs +0.351), slashed max drawdown by 54.4 percentage points (−28.56% vs −82.96%), cleared the exposure null (`p = 0.020`), and matched `1/N` post-2013 OOS (+0.984 vs +0.993).

## Caveats

- Pre-2007 performance reflects `QQQ` trend filtering during the 2000–2002 dot-com collapse before `IBKR` listed.
- Still fails `excess after costs and tax` despite passing DSR, StepM, and the exposure null.
