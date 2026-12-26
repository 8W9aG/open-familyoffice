## In brief

- **Claim:** Pairing sovereign defense (`LMT`) with long-duration growth (`QQQ`) via monthly dual momentum captures opposing rate and geopolitical regimes (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `QQQ` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** Sharpe +0.32 against +0.30 for 1/N from 1962 to 2026, with a drawdown of 43% against 95%; candidate.

## Thesis

`LMT` delivers sovereign-funded cash flows that often rally during rate hikes and conflict shocks, whereas `QQQ` dominates low-rate peace-dividend expansions. Monthly dual momentum tests whether rotating between defense and Nasdaq-100 growth improves risk-adjusted returns across 64 years.

## Result

From `1962-11-02` to `2026-12-24` (16,141 trading days), `lmt-qqq-defense-vs-growth-barbell` returned +8.93%/yr at 17.36% volatility (Sharpe +0.322, max drawdown −43.17%, DSR 0.995), earning a `candidate` verdict and passing StepM. It edged `1/N` on full-sample Sharpe (+0.322 vs +0.305) and cut maximum drawdown by 52.1 percentage points (−43.17% vs −95.31%), but lagged `1/N` post-2013 OOS (+0.522 vs +1.035) as `QQQ` compounded sharply with low volatility.

## Caveats

- Pre-1999 bars reflect `LMT` trend filtering before `QQQ` launched.
- Fails `after the source` and `excess after costs and tax`; static `1/N` outperformed strongly after 2013.
