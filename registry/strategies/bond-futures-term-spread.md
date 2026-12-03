# Treasury bond futures while the yield curve is steep

Draw `draw-1203045714`: an explore draw for a quarterly strategy in the futures market. This thesis was written before any test.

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
