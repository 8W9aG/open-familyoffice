# Long-term Treasuries for a year after the yield curve inverts

Draw `draw-1203210038`: an explore draw for a monthly strategy in the bond market. This thesis was written before any test.

## The claim

An inverted yield curve comes before a recession, and in a recession the Federal Reserve cuts rates and long Treasury yields fall. So at the start of each month, hold TLT, the iShares 20+ year Treasury bond ETF, when the spread between the 10-year Treasury yield and the three-month bill yield (FRED `T10Y3M`) was below zero on at least one day of the last year, and three-month bills otherwise. The rule earns more per unit of risk than TLT bought and held.

## The mechanism

The curve inverts when the market expects short rates to fall: the Federal Reserve has raised rates until growth slows. Estrella and Mishkin find that the slope of the curve is the best single financial predictor of a US recession more than one or two quarters ahead. When the recession comes, the Federal Reserve cuts, investors buy duration as a safe asset, and long yields fall, so long bonds gain. The rule holds duration in the year after an inversion, which is the window in which the recession and the cuts usually start. The ones who lose are holders who sell duration when the curve inverts, because an inverted curve gives long bonds less carry than bills, and who buy it back only after the cuts have started.

This is a rival to `bond-futures-term-spread`, which holds Treasury futures when the curve is steep, after Campbell and Shiller (1991) and Fama and Bliss (1987). Under their finding, the excess return of long bonds is lowest when the curve is flat or inverted. The two theses predict opposite signs in the year after an inversion. This test shows which one the ETF sample supports.

## The sources

- Estrella and Mishkin (1998), "Predicting U.S. Recessions: Financial Variables as Leading Indicators", Review of Economics and Statistics 80(1), 45–61, February 1998 (RePEc's citation, on NBER's page). It was first NBER Working Paper 5379, December 1995, and New York Fed Staff Report 9609, May 1996. The New York Fed abstract states: "Beyond 1 quarter, however, the slope of the yield curve emerges as the clear individual choice and typically performs better by itself out of sample than in conjunction with other variables." The pages read do not state the sample end, so the spec gives none, and `published` is the year 1998 only. The paper predicts recessions, not bond returns. Holding long bonds after an inversion is my extension of it, and it is what this test checks.
- `bond-futures-term-spread` and `treasury-curve-carry`: earlier units that time Treasuries on the slope of the curve, in the other direction.

## The exact rule

- Ticker traded: TLT. Benchmark: TLT bought and held (`benchmark: TLT`).
- Horizon: monthly. At the start of each month the rule reads the daily values visible by then.
- Signal: `min(series(fred.T10Y3M), window)`, the lowest of the last `window` daily values of the 10-year minus three-month spread, with `window: 252`, about one year of trading days.
- Hold TLT when that lowest value is below `zero: 0`, that is, the curve was inverted on at least one day of the last year. Otherwise: bills. The score is TLT's price, which only marks it as held: with one ticker, it doesn't rank anything.
- The parameters are `window: 252` and `zero: 0`. One year matches the four-quarter lead at which the curve is used to predict a recession. They were chosen before the test, and not searched.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's. TLT's sample starts in 2002. The curve inverted in 2006–2007, 2019 and 2022–2024. After the 2006–2007 inversion TLT gained in 2008, and after the 2019 inversion it gained in 2019–2020. Out of those years the rule holds bills, which avoids TLT's losses in rising-rate years such as 2013 and 2021.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level. 2022–2024 is the hard case: the curve inverted while inflation was high and the Federal Reserve kept raising rates, and TLT fell. A rule that loses its edge there shows that an inversion signals cuts only when inflation lets the Federal Reserve cut.
