# Intermediate Treasuries by the Cochrane–Piazzesi forecast

Draw `draw-1217182603`: an explore draw for a monthly strategy in the bonds market. It tests the fourth idea in the research report on `DGS10` (`docs/tickers/DGS10.md`, `data_through: 2026-12-10`), which issue #659 also plans. It is the second trial in the family of `bond-risk-premia`. This thesis was written before any test.

## The claim

A regression of IEF's total return over the next year on the 1-, 2-, 3- and 5-year Treasury yields, fitted only on the last ten years of monthly samples, forecasts that return well enough to time IEF. A rule that holds IEF (the iShares 7-10 year Treasury ETF) while the forecast is above the 1-year yield, and bills otherwise, has a higher Sharpe ratio than IEF bought and held, after costs.

## The mechanism

Cochrane and Piazzesi (2005) find that one tent-shaped combination of forward rates forecasts the excess return of 2- to 5-year Treasuries over the next year, with an R² up to 0.44 in 1964 to 2003. The factor is high when investors demand a high premium to hold duration, which is often in recessions. A holder of bonds that owns duration at a fixed weight carries it also when the premium is low or negative. The rule moves to bills then, and earns the premium only when the forecast says that it is there. The side that loses is a holder that buys duration when its expected excess return is below zero, for example for a hedge or to match liabilities.

## How this trial differs from `bond-risk-premia`

`bond-risk-premia` fitted the same four yields to TLT's price return over the next year, on the last five years of samples, and compared the forecast with the 1-year yield. It was rejected, with a net Sharpe ratio of −0.04 against TLT's +0.11 from 2008 to 2026. This trial changes three things, each from the paper or the report, and none from that result:

- **IEF in place of TLT.** The paper's bonds are 2 to 5 years. IEF's 7 to 10 years are closer to them than TLT's 20 years and more.
- **The total return, not the price return.** The forecast is compared with the 1-year yield, which is a total return. A price return leaves out the coupons, about 2% to 4% a year, so the earlier trial compared unlike things, and was biased to bills.
- **Ten years of samples, not five.** The report's idea fits on the last ten years. A longer fit gives a steadier factor, at the cost of a shorter test.

## The sources

- **The research report on `DGS10`** (`docs/tickers/DGS10.md`, section 8, the fourth idea), which read the whole history up to `data_through: 2026-12-10`. The idea carries that hindsight, so the spec sets `source` with `sample_end: 2026-12-10`. No span after that date exists yet, so the after-the-source check can't judge it.
- **Cochrane and Piazzesi (2005)**, "Bond risk premia", *American Economic Review* 95(1), reviewed in `docs/literature/bond-risk-premia.md`. Its data are monthly, 1964 to 2003, and it was published in 2005. This rule fits its coefficients only on past data, from 2002 on, so the whole test is after the paper's sample.
- **Campbell, Sunderam and Viceira (2017)**, reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`, which finds a quarterly R² of only 0.03 for the factor on 3-year bonds. That is a reason to expect a weak result.

## What the dependency graph says

No ticker report exists for IEF in `docs/tickers/`. The report on `DGS10` says that the latest build of the graph has no usable edge from `DGS10`, and that the build as of 2020-01-01 suggests only one edge from it, to `CL`. The rule uses no edge of the graph, and the spec names none.

## The exact rule

- At the start of each month, compute the forecast of IEF's total return (dividends reinvested) over the next 252 bars. The forecast is an ordinary least-squares fit with an intercept, of that return on FRED's `DGS1`, `DGS2`, `DGS3` and `DGS5` 252 bars earlier, each as it was known then. The fit reads 120 samples, one every 21 bars, so ten years, and the newest sample is the return that ended on the bar of the forecast.
- Hold IEF when the forecast is above `DGS1` / 100, and three-month Treasury bills otherwise.
- The first forecast needs 120 × 21 + 252 bars of IEF, so the test starts in about 2013.
- The parameters are fixed before the test: `window: 120`, `ahead: 252`, `step: 21`. The benchmark is IEF bought and held.

## The result expected, and what refutes it

I expect a weak result: the report notes that three gates on Treasury yields were rejected, and Campbell, Sunderam and Viceira find little quarterly predictability. The thesis is refuted if the net Sharpe ratio is not above IEF's over the same span, or if the deflated Sharpe ratio fails.
