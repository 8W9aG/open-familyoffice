## In brief

- **Claim:** Switching monthly between `VGT` and `SPY` tilts into technology during relative outperformance and retreats to the broad S&P 500 or bills during downturns (Moskowitz and Grinblatt, 1999; Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `SPY` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.52 against +0.57 for 1/N from 1993 to 2026, with a drawdown of 25% against 55%; candidate.

## Thesis

`VGT` correlates at 0.899 daily with `SPY` at a 1.11 beta. Testing monthly dual momentum between them measures whether an active technology overweight beats a static 50/50 core-satellite blend across three decades of U.S. equity cycles.

## Result

From `1993-12-02` to `2026-12-24` (8,322 trading days), `vgt-spy-tech-overweight-switch` returned +8.69%/yr at 13.91% volatility (Sharpe +0.523, max drawdown −25.17%, DSR 0.999), earning a `candidate` verdict without passing StepM. It posted the lowest maximum drawdown among all eight candidates (−25.17% vs −54.55% for `1/N`, saving 29.4 percentage points) and beat `1/N` pre-2013 (+0.691 vs +0.559), yet trailed post-2013 OOS (+0.760 vs +0.961; exposure null `p = 0.786`).

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax`.
- `SPY` is not an HMRC approved offshore reporting fund, adding UK income-tax drag whenever the strategy rotates out of `VGT` into `SPY`.
