# Memory stocks timed by Micron options IV spread and term structure

Built for the `SNDK` deep dive to test Cremers and Weinbaum's (2010) put-call parity IV spread and volatility term-structure regime filter on memory equities (`MU`, `SNDK`) using `alpha-vantage-options`.

## In brief

- **Claim:** Positive call-minus-put IV spread on `MU` without extreme front-month IV inversion forecasts positive forward returns across memory stocks (`MU`, `SNDK`) while capping left-tail drawdowns.
- **Rule:** Weekly, hold `MU` and `SNDK` inverse-63-day-volatility weighted when `MU`'s `iv_spread` exceeds its trailing 126-bar mean and `term_slope < 0.15`. Otherwise hold bills.
- **Result:** Net Sharpe +1.42 vs. +1.54 for 1/N (2023–2026), annualized return +92.5%, max drawdown −56.5% vs. −63.8%, DSR 0.996; candidate, but it no longer beats 1/N.

## The claim and mechanism

Cremers and Weinbaum (2010) show that matched-strike call-minus-put implied volatility spreads reflect informed options demand and predict equity returns. Because `MU` options are deep and liquid across the memory cycle and `MU` correlates 0.778 with `SNDK`, gating both memory stocks by `MU`'s IV spread and avoiding inverted pre-earnings volatility (`term_slope >= 0.15`) should preserve upside while cutting crash drawdowns.

## The sources

- Cremers, M., and Weinbaum, D. (2010). Deviations from put-call parity and stock return predictability. *Journal of Financial and Quantitative Analysis* 45(2), 335–367.

## The result

`scripts/backtest.py mu-sndk-options-iv-regime` ran from 2023-07-05 to 2026-12-21 (871 periods). This is the second trial. The first read Alpha Vantage's own implied volatility, which is rounded to steps of 0.976 points. The second reads volatilities that we compute from the quotes (#4127). The rule and its parameters are the same.

**Verdict label: candidate.** The deflated Sharpe ratio (DSR) of 0.996 keeps the label. The maximum drawdown now fails its cap of 50%, which it passed before.

| Metric | Computed volatility | Rounded volatility (first trial) | 1/N of MU and SNDK |
| --- | --- | --- | --- |
| A year | +92.5% | +118.2% | +143.3% |
| Sharpe ratio | +1.42 | +1.63 | +1.54 |
| Max drawdown | −56.5% | −39.2% | −63.8% |
| DSR | 0.996 | 0.999 | |

- **Costs and exposure:** Costs took 10.9% of capital at 7.6% turnover a rebalance. Volatility was 55.0%, the Sortino ratio +2.34, and the mean gross exposure and time in market 55.6%.
- **Against the same exposure:** The exposure-matched null has p = 0.31. So timing with this signal does no better than holding the two stocks for the same share of the time.

**What the result means.** The first result was fragile. With volatilities that differ by less than one point at the money, the position differs on 19.7% of the days. The advantage over 1/N is gone, and so is most of the smaller drawdown. The label rests on the DSR, which tests the return against zero, and both stocks rose strongly in this window.

**The signal is smaller than its own error.** The median size of `MU`'s `iv_spread` is 0.55 volatility points. Half of the bid-ask spread of the two options gives a median error of 2.11 points, and 96% of the 303 bars are within their error. So the quotes don't show on most weeks whether calls or puts were dearer. A spread averaged over many pairs, as Cremers and Weinbaum use, would have less noise.
