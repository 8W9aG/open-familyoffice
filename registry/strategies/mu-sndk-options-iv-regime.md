# Memory stocks timed by Micron options IV spread and term structure

Built for the `SNDK` deep dive to test Cremers and Weinbaum's (2010) put-call parity IV spread and volatility term-structure regime filter on memory equities (`MU`, `SNDK`) using `alpha-vantage-options`.

## In brief

- **Claim:** Positive call-minus-put IV spread on `MU` without extreme front-month IV inversion forecasts positive forward returns across memory stocks (`MU`, `SNDK`) while capping left-tail drawdowns.
- **Rule:** Weekly, hold `MU` and `SNDK` inverse-63-day-volatility weighted when `MU`'s `iv_spread` exceeds its trailing 126-bar mean and `term_slope < 0.15`. Otherwise hold bills.
- **Result:** Net Sharpe +1.63 vs. +1.54 for 1/N (2023–2026), annualized return +118.8%, max drawdown −39.1% vs. −63.8%, DSR 0.9988; candidate.

## The claim and mechanism

Cremers and Weinbaum (2010) show that matched-strike call-minus-put implied volatility spreads reflect informed options demand and predict equity returns. Because `MU` options are deep and liquid across the memory cycle and `MU` correlates 0.778 with `SNDK`, gating both memory stocks by `MU`'s IV spread and avoiding inverted pre-earnings volatility (`term_slope >= 0.15`) should preserve upside while cutting crash drawdowns.

## The sources

- Cremers, M., and Weinbaum, D. (2010). Deviations from put-call parity and stock return predictability. *Journal of Financial and Quantitative Analysis* 45(2), 335–367.

## The result

`scripts/backtest.py mu-sndk-options-iv-regime` ran from 2023-07-05 to 2026-12-21 (871 periods) using `alpha-vantage-options/MU` weekly bars uploaded to the Volume, with one trial.

**Verdict label: candidate.** Net annualized return was +118.8% (total +1,404.9%, Sharpe +1.63, Sortino +2.70, volatility 56.6%, max drawdown −39.1%, turnover 8.2%, DSR 0.9988) against +143.4% a year (Sharpe +1.54, max drawdown −63.8%) for 1/N buy-and-hold.

**What the result means.** Unlike weekly options timing on single-name biotech (`kod-options-iv-spread`, rejected), applying `MU`'s IV-spread and term-slope regime filter across memory equities improved net Sharpe (+1.63 vs. +1.54), cut maximum drawdown by 24.7 percentage points (−39.1% vs. −63.8%), and cleared DSR (0.9988). The short 3.5-year sample (871 bars) spans one AI memory supercycle and warrants continued out-of-sample monitoring.
