# IEF when the 10-year yield less inflation is high

Draw `draw-1203221027`: a revise draw for a quarterly strategy in the bonds market, on `ief-real-yield-value`. This unit is the second trial of that family. This thesis was written before any test.

## The claim

At the start of each quarter, hold IEF if the US real yield is above its mean of the last five years, and hold bills otherwise. Here the real yield is the 10-year Treasury yield (FRED's `DGS10`) less the CPI inflation of the last 12 months (`CPIAUCSL`). That is the form of real yield that Asness, Moskowitz and Pedersen (2013) use: a nominal yield less an inflation forecast. A real yield that is high against its own past marks a cheap bond. So the rule earns more per unit of risk than IEF bought and held.

## What failed in the unit it revises

`ief-real-yield-value` timed IEF on the 10-year TIPS yield (`DFII10`) against its own 1,260-day mean. It had the same Sharpe ratio as IEF (+0.12 against +0.12) with about half the exposure, and its verdict under decision rule version 6 is `rejected`. Its write-up gives three reasons that the test was weak:

- **The measure.** The TIPS yield holds a liquidity premium. In late 2008 the TIPS yield jumped because TIPS were hard to sell, not because Treasuries were cheap.
- **A short sample.** `DFII10` starts in 2003, so the five-year mean starts in 2008. The test had 75 quarterly decisions and 11 switches.
- **Not the paper's measure.** The paper subtracts an inflation forecast from the nominal yield. It does not use the TIPS yield.

This revision changes the measure, and nothing else. The nominal yield has no TIPS liquidity premium. `DGS10` and `CPIAUCSL` start decades before IEF, so the signal has a full five-year mean on IEF's first day in 2002. That adds about six years to the test, and they include the 2003–2007 cycle.

## The mechanism

As in the unit it revises: a high real yield against its past marks a high term premium, and a high term premium forecasts higher bond returns over the next quarters. The paper finds that across ten countries' government bonds, the real yield is its most reliable bond value measure (a Sharpe ratio of 0.73 for the long-short spread). The traders who lose to the rule are the holders who must keep duration at any price, and who take the losses when real yields go back up.

Trailing inflation stands in for the paper's survey forecast. Inflation persists, so last year's inflation is a common forecast of the next. But it moves after the event, and a survey forecast moves less. When CPI falls fast, as in 2009, the measure shows a real yield higher than the market expects, and it can say that bonds are cheap when they are not. That is a risk of this measure, and the test will show its cost.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *The Journal of Finance* 68(3), 929–985, June 2013. Reviewed in `docs/literature/value-momentum-everywhere.md`. The paper says: "All series are monthly and end in July 2011." Sample end: 2011-07-31 (the paper gives only the month). Published: 2013 (the June 2013 issue, with no day).

## The exact rule

- Ticker: IEF. Benchmark: IEF bought and held (the default).
- Rebalance: quarterly.
- Signal: `DGS10 − mean(DGS10, 1260) > 100 × (π − mean(π, 60))`, where π is `return(CPIAUCSL, 12)`, the CPI inflation of the last 12 monthly values. Each series is read with its own values, as known at each bar from FRED's vintages.
- This is the real yield, `DGS10 − 100π`, against its five-year mean. A mean of a difference is the difference of the means, so the rule takes each series' five-year mean on that series' own values: 1,260 daily yields and 60 monthly inflation rates.
- When the signal holds, hold IEF with the whole book. Else hold bills.
- The five-year windows are the same as in `ief-real-yield-value`, which took them from the paper's five-year look-back for value. They were not tuned. The 12-month inflation is the usual one-year inflation rate, and was not tuned.

## The result expected, and what refutes it

Expected: a Sharpe ratio above IEF's own, with a smaller drawdown, from 2002 to now. The rule should be in IEF for much of 2023–2025, when the real yield was high against its last five years. It should be out of IEF in 2021–2022, when inflation was high and the real yield was low.

Refuted: if the Sharpe ratio is not above IEF bought and held, or if the excess over IEF after the paper's sample end is not above 0. A `rejected` verdict from the harness also refutes it.
