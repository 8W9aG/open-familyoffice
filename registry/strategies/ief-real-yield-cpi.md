# IEF when the 10-year yield less inflation is high

Draw `draw-1203221027`: a revise draw for a quarterly strategy in the bonds market, on `ief-real-yield-value`. This unit is the second trial of that family. This thesis was written before any test.

## In brief

- **Claim:** A real yield (the 10-year yield less trailing inflation) that is high against its past marks a cheap bond.
- **Rule:** Each quarter, hold IEF if the 10-year yield less 12-month CPI inflation is above its five-year mean, else bills.
- **Result:** Sharpe +0.14 against IEF's +0.17 from 2002 to 2026, with a drawdown of 10% against 25%; rejected.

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

## The test

`uv run python scripts/backtest.py ief-real-yield-cpi`, on 2026-12-03. It ran on daily bars from 2002-10-02 to 2026-12-02 (6,081 bars), as the second trial of the `ief-real-yield-value` family. The rule acts once a quarter. The family was rerun with `--family`, so `backtests/ief-real-yield-value.json` now counts 2 trials. Its verdict stays `rejected`.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.640 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha. The mean excess over IEF after costs and tax is −0.000013 a bar, below 0. These are the three failed gating checks.

| | The rule, net | IEF bought and held |
| --- | --- | --- |
| Return a year | +2.3% | +2.7% |
| Volatility | 4.1% | 6.8% |
| Sharpe ratio | +0.14 | +0.17 |
| Max drawdown | −9.9% | −24.5% |

The rule was in IEF for 38% of the time, with a beta of 0.37 to IEF. Its costs were 1.9% in total over 24 years. It was out of IEF from 2002 to 2006: the 10-year yield had fallen from the late 1990s, so the real yield was below its five-year mean. It was in IEF in 2007, out in 2008, and in for most of 2009–2010 and 2013–2016. It was out from 2016Q3 to 2023Q2, apart from one quarter in 2019. So it missed all of the falls of 2021 and 2022. It was in from 2023Q3 to now.

**After the source.** The split is at the paper's sample end, 2011-07-31. Before it (2,223 bars), the rule's Sharpe ratio was 0.66 and IEF's 0.73. After it (3,858 bars), the rule's was 0.52 and IEF's 0.24, with a mean excess over IEF of +0.000023 a bar, above 0. These are the harness's split Sharpe ratios, so they aren't on the scale of the full-period ones above.

**Did the thesis hold?** No. The first test of refutation fails: the Sharpe ratio is below IEF's, +0.14 against +0.17. The second passes: after the paper's sample end, the excess over IEF is above 0. But that comes mostly from one call, out of IEF in 2021–2022. Before the sample end the rule lost to IEF, chiefly because it was out of bonds in 2002–2006 while they paid. As in the unit it revises, the signal cut the risk (a drawdown of 10% against 25%) but did not earn more per unit of risk. The measure without the TIPS premium and the six more years did not change that result.

## What it had to do without

- **The paper's inflation forecast.** The paper takes a five-year inflation forecast from Consensus Economics, which is paid. This rule takes the CPI inflation of the last 12 months. That moves after the event, and in 2009 it showed a real yield above 5% when CPI fell for a few months.
- **The cross-section.** The paper ranks ten countries' bonds against each other. The registry has no tradable bond fund for each country, so this rule times one US bond against its own past. That is a different claim.
- **A five-year mean that follows a trend.** From 1981 to 2020 the 10-year yield fell. In a long trend the yield stays below its five-year mean, so the rule stays out of bonds while they gain, as in 2002–2006 and 2017–2020.

## Datasets that would make it better

Recorded under `wanted` in the YAML:

- The Philadelphia Fed's Survey of Professional Forecasters' 10-year CPI forecast, which is free and starts in 1991. It would give the paper's own real yield in place of trailing inflation.
- The OECD's long-term government bond yields and CPI for the paper's ten countries, on FRED, with bond returns for each country. Then a later trial could rank countries as the paper does.

## Literature

The paper is reviewed already in `docs/literature/value-momentum-everywhere.md` (#397). No new source was cited, so no literature issue was opened.
