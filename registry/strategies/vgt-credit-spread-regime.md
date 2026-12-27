## In brief

- **Claim:** Gating standalone `VGT` with a weekly high-yield credit-spread filter (`BAMLH0A0HYM2`) avoids technology drawdowns when aggregate funding stress rises (Pástor and Veronesi, 2009).
- **Rule:** Weekly, hold `VGT` scaled to 18% target vol when its 126-day return is positive and the 21-day mean of `BAMLH0A0HYM2` is at or below its 252-day median; else bills.
- **Result:** Sharpe +0.45 against +0.67 for buy and hold from 2024 to 2026, with a drawdown of 13% against 27%; rejected.

## Thesis

Because technology valuations rely heavily on aggregate discount rates and financing conditions, widening high-yield option-adjusted spreads (`BAMLH0A0HYM2`) should warn of systematic risk shifts. Gating `VGT` when the 21-day credit-spread mean stays at or below its trailing one-year median tests whether corporate credit stress outperforms equity volatility filters.

## Result

From `2024-11-19` to `2026-12-24` (526 trading days), `vgt-credit-spread-regime` returned +9.35%/yr at 14.74% volatility (Sharpe +0.447, max drawdown −13.36%, DSR 0.741), earning a `rejected` verdict. Because point-in-time `BAMLH0A0HYM2` history after the 252-day median warmup spans only 526 trading days, DSR fell well below the 0.95 gate, and holding bills 38.0% of the time trailed `VGT` buy-and-hold (+19.37%/yr, Sharpe +0.675, max drawdown −27.25%) despite halving drawdown.

## Caveats

- Rejected on Deflated Sharpe Ratio (`DSR 0.741 < 0.95`) over a short 526-day point-in-time window.
- Fails StepM, `after the source` (+0.746 vs +0.827), and `excess after costs and tax` (exposure null `p = 0.588`).
