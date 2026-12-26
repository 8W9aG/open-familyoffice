## In brief

- **Claim:** Rotating monthly between `VGT` and `GLD` pairs secular technology growth with a nearly uncorrelated monetary hedge (0.076 daily correlation) where both ETFs hold UK reporting-fund status (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `GLD` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.54 against +0.78 for 1/N from 2004 to 2026, with a drawdown of 26% against 35%; candidate.

## Thesis

`VGT` and `GLD` share a 0.076 daily return correlation across 5,559 sessions, and both hold HMRC approved offshore reporting-fund status (`VGT` from 2010-09-01, `GLD` from 2011-10-01). Monthly dual momentum tests whether rotating into the leading trend improves risk-adjusted returns over a static 50/50 barbell.

## Result

From `2004-12-02` to `2026-12-24` (5,551 trading days), `vgt-gld-tech-gold-barbell` returned +8.95%/yr at 15.67% volatility (Sharpe +0.540, max drawdown −25.69%, DSR 0.994), earning a `candidate` verdict without passing StepM. It trimmed maximum drawdown by 9.1 percentage points relative to `1/N` (−25.69% vs −34.74%), yet trailed static `1/N` (+12.64%/yr, Sharpe +0.777) both pre-2013 (+0.601 vs +0.731) and post-2013 OOS (+0.706 vs +1.073; exposure null `p = 0.990`).

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax`; static 50/50 `VGT`/`GLD` captures simultaneous tech-and-gold rallies without whipsaw.
- Volatility scaling to 15% caps upside during sustained bull trends in both assets.
