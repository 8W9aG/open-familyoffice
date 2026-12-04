# Equity premium timing on a combination of four forecasts

A revision of [`equity-premium-timing`](equity-premium-timing.yaml), drawn as `draw-1204060537`. It is a new trial in that family, and the first unit's result stays published.

## In brief

- **Claim:** the mean of four univariate forecasts of SPY's next quarter times SPY against bills better than the term spread alone.
- **Rule:** each quarter, hold SPY when the mean forecast from the term spread, bill rate, long yield and inflation is above the bill, else bills.
- **Result:** Sharpe +0.54 against SPY's +0.56 from 2003 to 2026, with a drawdown of 45% against 51%; candidate.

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

## Result

**The test.** `scripts/backtest.py equity-premium-combination`, from 2 April 2003 to 3 December 2026, 5,957 daily periods. The first decision needs 40 quarterly samples plus a quarter, so SPY's history from 1993 leaves the start in 2003, as for the unit that this revises.

**The result.** The recorded verdict is `candidate`, from `backtests/equity-premium-combination.json`:

| | This unit | `equity-premium-timing` | SPY held |
| --- | --- | --- | --- |
| Return a year, net | 9.7% | 9.5% | 10.1% |
| Volatility | 16.2% | 15.3% | 16.3% |
| Sharpe ratio | 0.54 | 0.55 | 0.56 |
| Max drawdown | −44.6% | −39.5% | −51.4% |
| Time in SPY | 90% | 87% | 100% |

The DSR is 0.995 over the family's 2 trials. StepM does not reject a zero alpha, and the mean excess over SPY after costs and tax is −0.000050 a period, so the excess check fails. The label `candidate` comes from the checks that gate it. It doesn't say that the rule beat SPY.

**The thesis did not hold.** It expected a Sharpe ratio above SPY's and above 0.55, with a mean excess above 0. All three failed. The combination did what the mechanism said in one way: it pulled the forecast toward the mean, so the rule held SPY 90% of the time against 87%. But that brought it closer to SPY held, not ahead of it. It kept less of the drawdown cut than the one-predictor unit (45% against 40%), and earned no more for it. On this sample, four rate and inflation predictors don't add information that the term spread lacks.

**After the source.** The spec has no `source` dates, because I could not read the paper (above). So the harness made no out-of-sample split. #1908 asks for the dates.

**What it did without.** Welch and Goyal's valuation ratios (d/p, e/p, b/m), net equity issuing and the default spread (Moody's BAA less AAA) are not in the registry. FRED serves BAA and AAA, but no strategy names them yet, and adding a series is its own task (`add-dataset`). Rapach, Strauss and Zhou's mean is over all of their predictors, so four is a thin combination. The fit uses 10 years of quarterly samples, not an expanding window from 1947, because SPY starts in 1993.

**The family.** `scripts/backtest.py equity-premium-combination --family` reran `equity-premium-timing`, so its record counts 2 trials. Its verdict stayed `candidate`.

**Literature.** #1908 asks for a review of Rapach, Strauss and Zhou (2010).
