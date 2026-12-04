# Equity premium timing on a combination of four forecasts

A revision of [`equity-premium-timing`](equity-premium-timing.yaml), drawn as `draw-1204060537`. It is a new trial in that family, and the first unit's result stays published.

## What failed in the unit that this revises

`equity-premium-timing` holds SPY for the next quarter when one regression, on the term spread alone, forecasts a return above the bill. From 2003 to 2026 it earned a Sharpe ratio of 0.55 against SPY's 0.56, with a drawdown of 39% against 51%. Its mean excess over SPY was below 0, so it failed the excess check and StepM. One predictor gives a forecast that moves with that predictor's own noise. Welch and Goyal (`docs/literature/welch-goyal-equity-premium.md`) find that most single-predictor forecasts fail out of sample for this reason.

## Thesis

**Claim.** The mean of four univariate forecasts of SPY's next-quarter return times SPY against bills better than the term-spread forecast alone. Each forecast is fitted on its own predictor.

**Mechanism.** Each univariate forecast is unstable: its slope moves with the predictor's sample noise and with structural breaks. A mean of several forecasts, each from a different predictor, shrinks toward the prevailing mean and keeps only the signal that the predictors share. So the forecast is less noisy, and it crosses the bill rate less often by chance. The investor who loses is the one who stays in equities through the quarters when the rates and inflation together say that the premium is below the bill. That is usually a late-cycle investor who holds through rising rates and inflation.

**Source.** Rapach, Strauss and Zhou (2010), "Out-of-Sample Equity Premium Prediction: Combination Forecasts and Links to the Real Economy", *Review of Financial Studies* 23(2). They recommend the mean of univariate forecasts, one for each of Welch and Goyal's predictors. I could not read the paper: the publisher's page is paywalled, and SSRN refuses the fetcher. So this write-up gives neither its sample end nor its publication date, and the spec has no `source` dates. The backtest has no out-of-sample split.

**Rule.** At the start of each quarter (63 trading days), fit four regressions, each with an intercept, on the last 40 quarterly samples. Each regresses SPY's return over the next 63 bars on one predictor, as known 63 bars before:

1. `tms`, the term spread: FRED's DGS10 less DTB3.
2. `tbl`, the bill rate: DTB3.
3. `lty`, the long yield: DGS10.
4. `infl`, inflation: CPIAUCSL's change over 12 monthly values, read from FRED's vintages as known at each date.

These four are the Welch and Goyal predictors that FRED serves with a long history. I chose them before any test. The rule holds SPY when the mean of the four forecasts is above the quarter's bill return (DTB3 / 400), and bills otherwise. In the grammar, the mean is above the bill when f1 > 4·b − f2 − f3 − f4. No parameter changes from the unit that this revises.

**Expected result.** A Sharpe ratio above SPY's, with a mean excess over SPY above 0 and a smaller drawdown than SPY's. The combination should be in SPY more of the time than the one-predictor unit, because each forecast is pulled toward the mean.

**What refutes it.** A mean excess over SPY at or below 0, as for the unit that this revises, or a Sharpe ratio at or below the one-predictor unit's 0.55.
