# Treasury bond futures while the yield curve is steep

Draw `draw-1203045714`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** A steep yield curve forecasts a high excess return on long Treasury bonds.
- **Rule:** At the start of each quarter, hold ZB while the 10-year yield less the 3-month yield is above its mean of the last five years, else bills.
- **Result:** Sharpe +0.21 against ZB's +0.17 from 2000 to 2026, with a drawdown of 25% against 39%; rejected.

## The claim

A steep yield curve forecasts a high excess return on long Treasury bonds. So at the start of each quarter, hold 30-year Treasury bond futures (ZB) while the spread of the 10-year yield over the 3-month bill yield is above its own mean of the last five years, and bills otherwise. The book earns more per unit of risk than holding ZB throughout.

## The mechanism

Under the expectations hypothesis, a steep curve means that short rates will rise, so the long yield must rise too and the long bond's excess return is zero on average. The data say the reverse: when the spread is high, the long yield tends to fall, so the long bond gains more than bills. One reading is a time-varying risk premium: the curve is steep in recessions and after rate cuts, when investors want more pay to hold duration. Another is that the market under-reacts to the path of short rates. The ones who lose are the holders who sell duration when the curve is steep, and the ones who buy it when the curve is flat or inverted.

## The sources

- Campbell and Shiller (1991), "Yield Spreads and Interest Rate Movements: A Bird's Eye View", *Review of Economic Studies* 58, pp. 495–514, NBER working paper 3153 (October 1989). Read through the NBER page, which states: "When the yield spread is high the yield on the longer-term bond tends to fall, contrary to the expectations theory". The page names its data as "postwar U.S. data from Mcculloch [1987]" and gives no sample end, so the spec gives only the publication year, 1991.
- Fama and Bliss (1987), "The Information in Long-Maturity Forward Rates", *American Economic Review* 77(4): the forward-spot spread forecasts excess returns on bonds of 2 to 5 years. Not read for this thesis.
- Cochrane and Piazzesi (2005), reviewed in `docs/literature/bond-risk-premia.md`, report the Fama–Bliss forward spread's R² of about 0.18, against 0.35 for their tent-shaped factor. #659 tests that factor.

## The exact rule

- Ticker: ZB, Yahoo's continuous front-month 30-year Treasury bond future.
- Signal series: FRED's `T10Y3M`, the 10-year Treasury yield less the 3-month bill yield, in percentage points, daily, as known then.
- Horizon: quarterly.
- Condition: `series(fred.T10Y3M) > mean(series(fred.T10Y3M), window)`, with `window: 1260` daily values (about five years). The trailing mean, not a fixed level, so the rule needs no level chosen from the whole sample.
- Sizing: all in ZB, long only, while the condition holds, else bills.
- Benchmark: the default, ZB held long.

## The result expected, and what refutes it

Expected: a small edge. Over the sample the curve was steep after 2001, 2008 and 2020, when bonds also rallied, and flat or inverted in 2006–07 and 2022–24, when long bonds lost. So the rule should hold ZB for its better years, with a net Sharpe ratio above buy-and-hold's.

Refuted if the net Sharpe ratio is at or below ZB's held long, or the deflated Sharpe ratio is below the harness's level, or the mean excess after 1991 isn't above 0. The whole futures sample is after the source's publication, so all of it is out of sample. Yahoo's continuous futures carry roll jumps (#464).

## The result

The test: `scripts/backtest.py bond-futures-term-spread`, on Yahoo's continuous ZB future from 2000-10-03 to 2026-12-02 (6,577 periods), with FRED's T10Y3M as known at each bar, idle cash at the three-month bill rate and UK tax. T10Y3M starts in 1982, so the five-year mean has values from the first futures bar.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.851 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%, and the mean excess over ZB held long after costs and tax is +0.000054 a period. So those two checks pass, but the verdict needs the DSR too.

| Metric | Strategy, net | ZB held long |
| --- | --- | --- |
| A year | +1.2% | −0.7% |
| Total | +37.3% | −16.4% |
| Volatility | 7.2% | 10.7% |
| Sharpe ratio, over bills | −0.06 | −0.19 |
| Max drawdown | −25.9% | −48.8% |

The book held ZB 40.9% of the time. Costs came to 16.5% of capital, 30% of the Sharpe ratio before costs. Its beta to ZB is 0.46.

**The thesis did not hold.** It named three refutations. Two don't apply: the net Sharpe ratio, −0.06, is above ZB's −0.19, and the whole sample is after the source's publication in 1991, where the `after the source` check reports a Sharpe ratio of +0.20 against ZB's −0.01 and a mean excess of +0.006% a period. The third applies: the DSR, 0.851, is under the level. The rule did what the source says, in direction: it held ZB for its better spans and halved the drawdown. But it didn't beat bills by enough, after costs and tax, for the edge to be told from luck. The front-month ZB lost 16% over 26 years with its roll jumps in the returns, so both columns are low.

## What it did without

- **Adjusted futures.** The returns include Yahoo's roll jumps (#464). The bad-tick check flags ZB's +10.4% bar on 2015-03-23, a roll, among others.

  **Note, 2026-12-13 (#2910):** #2933 reran this strategy on ZB back-adjusted at each roll (#2836). The verdict stays `rejected`. The net Sharpe ratio is +0.21 against buy and hold's +0.17, at 3.2% a year against 3.1%, with a drawdown of 25.1% against 39.3%. The DSR is 0.863, still under the level of 0.95, and the mean excess over the benchmark is −0.000026 a period. The bar of 2015-03-23 is a real roll to a contract with a longer cheapest-to-deliver bond, not a bad tick, and the adjustment now removes it. The numbers above are from the first run, on the raw series.
- **A longer sample.** Yahoo's ZB starts in 2000, so the test sees about four steep-curve episodes and two flat ones. Norgate's contracts from 1977 would add the 1980s and 1990s, recorded under `wanted`.
- **The source's measure.** Campbell and Shiller regress yield changes on the spread at many maturities, on zero-coupon yields. This rule is a yes-or-no on one spread against its own five-year mean, so it uses only the sign of the forecast.

## Literature issues opened

None. Both sources have open issues already: Campbell and Shiller (1991) in #1332, and Fama and Bliss (1987) in #1333.
