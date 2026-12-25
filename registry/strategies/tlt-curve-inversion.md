# Long-term Treasuries for a year after the yield curve inverts

Draw `draw-1203210038`: an explore draw for a monthly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** Long-term Treasuries gain in the year after the yield curve inverts, because a recession and rate cuts follow.
- **Rule:** At the start of each month, hold TLT when the 10-year minus three-month spread was below zero on a day of the last 252, else bills.
- **Result:** Sharpe +0.01 against TLT's +0.15 from 2002 to 2026, with a drawdown of 28% against 49%; rejected.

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

## The result

The harness ran the spec once (one trial) on TLT's daily bars from 2002-08-02 to 2026-12-02, with costs, before UK tax, and idle cash in three-month bills.

| | Rule, net | TLT bought and held |
|---|---|---|
| Return a year | +1.5% | +2.8% |
| Sharpe ratio | +0.01 | +0.14 |
| Largest drawdown | 28% | 49% |

The verdict is **rejected**. Its deflated Sharpe ratio is 0.53 against the level 0.95. StepM doesn't reject zero alpha, and its mean excess over TLT after costs and tax is below zero. Its mean gross exposure is 35%. The whole sample is after the source's 1998 publication, so all of it is out of sample (the `after the source` check), and there the edge doesn't hold.

The thesis didn't hold. The year after each inversion was not the year in which long bonds gained:

- **2006–2008.** The curve inverted from mid-2006 to mid-2007. The rule held TLT for flat 2006 and 2007, and left it in the middle of 2008, one year after the last inverted day. So it missed most of TLT's +33% in 2008, which came in the last quarter, after Lehman. It made +4% that year.
- **2019–2021.** This is the case that worked: the curve inverted in 2019 and briefly in March 2020, and the rule held TLT through its gains of +14% and +18%. But the signal stayed on into early 2021, when TLT fell, and the rule lost 12.5% against TLT's 4.8%.
- **2022–2026.** The curve inverted in late 2022 and stayed inverted to the end of 2024. The rule missed most of TLT's 31% loss of 2022, because the inversion came late in the year. But it then held TLT through 2023–2026, when the Federal Reserve cut only late and long yields stayed high, and lost 8.6% in 2024.
- Out of those windows the rule held bills, and missed TLT's large gains of 2011 (+33%) and 2014 (+27%), which came with no inversion before them.

The rule did cut the drawdown from 49% to 28%, because it held TLT only 35% of the time. But its return per unit of risk was lower than TLT's. One year is too long after the 2006–2007 inversion, and too short for the cuts that came after it. The lag between an inversion and a recession varies from about 6 to 24 months, so a fixed window doesn't catch the rally. This agrees more with `bond-futures-term-spread`'s side of the argument: an inverted curve doesn't bring long bonds a higher return in the next year.

## What it had to do without

- **A short sample.** TLT starts in 2002, so the test has only three inversions. A rule that holds after an inversion makes few independent bets, and a deflated Sharpe ratio can't be high with so few.
- **The recession itself.** The paper predicts a recession, and the rule holds bonds on the predictor, not on a recession or on the first rate cut. A rule that waits for the first cut after an inversion could catch the rally better, but it is a different thesis.

## Wanted data

- `fed-gsw-treasury-curve` (Federal Reserve Board, Gurkaynak–Sack–Wright, free): zero-coupon Treasury yields from 1961, to make a 20-year Treasury return before 2002. It would test the rule over the inversions of 1966–2001, about eight more, and not only three.

## Literature

Estrella and Mishkin (1998) is filed as a literature issue for `docs/literature/` (#1802).
