# High-yield bonds out of the year after the yield curve inverts

Draw `draw-1210154311`: an explore draw for a quarterly strategy in the bond market. This thesis was written before any test.

## The claim

An inverted yield curve comes before a recession, and in a recession high-yield companies default and their bonds lose. So at the start of each quarter, hold VWEHX, the Vanguard High-Yield Corporate Fund, only while the spread between the 10-year Treasury yield and the three-month bill yield (FRED `T10Y3M`) stayed above zero on every day of the last year. When the curve was inverted on any day of that year, hold three-month bills. The rule earns more per unit of risk than VWEHX bought and held, and it has a smaller largest loss.

## The mechanism

The curve inverts when the market expects short rates to fall: the Federal Reserve has raised rates until growth slows. Estrella and Mishkin find that the slope of the curve is the best single financial predictor of a US recession more than one or two quarters ahead. A recession raises the default rate of high-yield issuers, and their spreads widen before and during it. So a high-yield fund loses in the months after an inversion, while bills keep their yield. The holders who lose are those who stay in high yield for its coupon when the curve inverts, because the coupon is high and the recession has not come yet.

This is the credit side of `tlt-curve-inversion`, which held long Treasuries in the year after an inversion and was rejected. That unit needed the recession to come inside a fixed year for Treasuries to rally. This one only needs high yield to do worse than bills in the year after an inversion, which a slow recession or a scare without one can also give. The two are different families: the asset, the direction and the hypothesis differ.

VWEHX's history starts in 1980, and `T10Y3M` starts in 1982. So the test covers the inversions of 1989, 1998, 2000, 2006–2007, 2019 and 2022–2024, and the recessions of 1990, 2001, 2008 and 2020. A test on HYG would start in 2007 and see two of them.

## The sources

- Estrella and Mishkin (1998), "Predicting U.S. Recessions: Financial Variables as Leading Indicators", Review of Economics and Statistics 80(1), 45–61, February 1998, as `tlt-curve-inversion` cites it. The pages read for that unit do not state the sample end, so the spec gives none, and `published` is the year 1998 only. The paper predicts recessions, not bond returns. Leaving high yield after an inversion is my extension of it, and it is what this test checks.
- `tlt-curve-inversion`: the earlier unit on the same signal, for long Treasuries, rejected.
- `vwehx-lending-standards`: the earlier quarterly unit on VWEHX, which times it on banks' lending standards.

## What the dependency graph says

`scripts/ticker_profile.py VWEHX` reports no usable edge into VWEHX in the latest build (2026-12-08). Neither VWEHX nor `T10Y3M` has a research report in `docs/tickers/`. So the thesis uses no edge from the graph, and the spec names none.

## The exact rule

- Ticker traded: VWEHX, with its distributions reinvested (`price(dividends: reinvested)`). Benchmark: VWEHX bought and held (`benchmark: VWEHX`).
- Horizon: quarterly. At the start of each quarter the rule reads the daily values visible by then.
- Signal: `min(series(fred.T10Y3M), window)`, the lowest of the last `window` daily values of the 10-year minus three-month spread, with `window: 252`, about one year of trading days.
- Hold VWEHX when that lowest value is above `zero: 0`, that is, the curve was not inverted on any day of the last year. Otherwise: bills.
- The parameters are `window: 252` and `zero: 0`, the same as `tlt-curve-inversion`'s. They were chosen before the test, and not searched.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above VWEHX's, and a smaller largest loss. The rule leaves high yield from mid-1989 to mid-1990, before the 1990 default wave; from 2000 to 2001; from mid-2006 to mid-2008, which misses the start of the 2008 losses but not their worst in late 2008; and from 2019 to 2021, which catches the 2020 loss.

Refuted if the net Sharpe ratio is at or below VWEHX's, or if the largest loss is not smaller. The hard cases are late 2008, when the year after the 2007 inversion ended before high yield's worst quarter, and 2022–2025, when the curve stayed inverted for two years with no recession, and high yield gained while the rule held bills.
