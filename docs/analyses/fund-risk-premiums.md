# Two risk premiums held through funds: catastrophe bonds and merger arbitrage (2026-12-28)

The best portfolio whose members can all trade is P8, at a monthly Sharpe ratio of +1.87 from 2018. The maintainer asked for the search to go on until 2.0. Most rules in this search fail on costs, or fail after their source was published. This page takes another path: it holds funds that already carry a known risk premium. A fund's returns are after its own fees and trading costs. This page was committed before the funds' prices were pulled.

## The rules, fixed before the test

| Trial | Members, in equal weights | Why it should pay |
| --- | --- | --- |
| R1, catastrophe bonds | SHRIX (Stone Ridge High Yield Reinsurance Risk Premium) and CBYYX (Pioneer CAT Bond) | Investors are paid more than the expected loss to insure hurricanes and earthquakes (Froot, 2001) |
| R2, merger arbitrage | MERFX (The Merger Fund), ARBFX (Arbitrage Fund) and MNA (NYLI Merger Arbitrage ETF) | Investors are paid to carry the risk that a deal fails (Mitchell and Pulvino, 2001) |

- **Joining:** a fund joins on its first price on Yahoo. No fund is dropped or added after the result. Interval funds, which can't be sold on any day, are left out.
- **Trading:** none, except a reset to equal weights each January. There is no signal and no fitted parameter.
- **Returns:** the total return with distributions, less bills.
- **Out of sample:** all years count, because both sources are older than the first price used. Each is judged from 2018, and from its start.
- **Pass:** a monthly Sharpe ratio of +0.4 or more from 2018, and a return above 0 by two standard errors over all its years.
- **P12:** P8 with each trial that passes, sized as the other members are. Each fund is charged its full size to the budget, because a mutual fund can't be bought on margin.

## What was known before the test

This is not a blind test. Catastrophe bonds are widely known to have lost money in 2017 and 2022, and to have had very good years in 2023 and 2024. The funds are ones that still exist in 2026. A pass is weaker evidence than a pass on a rule whose result nobody could guess.

Fund managers mark some catastrophe bonds from few trades. That can smooth the returns and raise the Sharpe ratio. So the result also gives the ratio on quarterly returns, and the first autocorrelation of the monthly ones.

## What would refute it

The goal fails when P12 is under 2.0 on monthly returns from 2018.

## First run: both fail, and R1's prices are wrong

| Trial | Monthly Sharpe ratio, all years | t | From 2018 | From July 2021 |
| --- | --- | --- | --- | --- |
| R1, from February 2013 | +0.36 | 1.3 | +0.75 | +0.90 |
| R2, from 1990 | +0.49 | 3.0 | +0.20 | -0.37 |

R2 fails: merger arbitrage funds have paid nothing over bills since July 2021. R1 also fails as computed, because t is under 2.

R1's failure rests on missing data. Yahoo lists no distribution of SHRIX before March 2019, although the fund paid them. So a payment shows as a loss. The fund's prospectus of 2026 shows it:

| Total return | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Prospectus | +6.73% | -3.22% | +2.82% | +4.58% | +6.87% | +1.87% | -3.38% |
| Yahoo, first run | -0.50% | -6.62% | -2.15% | +4.59% | +6.88% | +1.86% | -3.36% |

## The correction, fixed before it is applied

- **Amounts:** the fund's annual reports give the distributions of each fiscal year, to October: USD 0.14 in 2013, 0.61 in 2014, 0.88 in 2015 and 0.55 in 2016. For 2017 and 2018, they follow from the filed net asset values and income.
- **Dates:** the one-day price drops at the usual quarterly dates, listed in the script. Each year's drops are scaled to that year's filed total. Drops in the hurricane weeks of October 2016 and September and October 2017 and 2018 stay losses.
- **November and December 2018:** the drop of 7 December 2018 is a payment.
- **The check:** the corrected series must match the filed total returns for 2016, 2017 and 2018 within 0.5 points each. It must also match the filed 3.97% a year over the five years to 2018, and 4.49% a year since February 2013, within 0.2 points each. If one check fails, the correction is not used and R1 stays failed.
- **The rule itself, its members and its pass mark stay the same.** This is a second run of R1, made after its first result was seen.

## R1 on the corrected prices

All five checks pass. The corrected series gives 4.01% a year over the five years to 2018, against the filed 3.97%, and 4.54% a year from the start, against 4.49%.

| | Monthly Sharpe ratio | t | Quarterly Sharpe ratio | Years needed |
| --- | --- | --- | --- | --- |
| R1, all years from 2013 | +0.90 | 3.4 | +0.84 | 7.7 of 13.9 |
| From 2018 | +0.89 | 2.7 | +0.83 | 7.8 of 9.0 |
| From July 2021 | +0.90 | 2.1 | | 7.7 of 5.5 |

R1 passes. Its monthly returns show no smoothing: their first autocorrelation is -0.08. Its correlation with P8 is +0.11.

| Portfolio, monthly | From 2018 | From July 2021 | From 2023 | Quarterly, from 2018 |
| --- | --- | --- | --- | --- |
| P8 | +1.87 | +1.62 | +1.22 | +1.53 |
| P12, P8 with R1 | +1.88 | +1.61 | +1.83 | +1.58 |

## Why R1 adds so little, and P13, fixed before it runs

Each member aims for 2% volatility, a figure chosen for no strong reason early in this search. At that size the members of P12 ask for 1.61 times the capital on average, and for more than the capital on every day. The model then scales all members down by an amount that changes each day. So the members no longer hold equal risk.

**P13** is P12 with a target of 1% for each member in place of 2%. Nothing else changes. At 1%, the members ask for about 0.8 of the capital. The target is the only value tried, and it is about half because the demand is 1.61. P8 is also run at 1%, to show what the target does without R1.

P13 is one more look at the same years, and it was chosen after P12's result was seen. It also earns less, because it holds less of everything.

## Result of P13

| Portfolio, monthly | From 2018 | t | From July 2021 | From 2023 | Quarterly | Excess a year | Volatility | Drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P8 at 1% | +1.82 | 5.5 | +1.64 | +1.17 | +1.50 | 5.1% | 2.9% | 3.8% |
| P13 | +1.97 | 5.9 | +1.78 | +1.79 | +1.63 | 6.0% | 3.1% | 3.2% |

**The goal is not met: +1.97 is under 2.0.** Every member of P13 can trade today. It is proven above 0 from 2018, from July 2021 and from 2023. R1 brings the gain, because the smaller target alone lowers P8's ratio.

## Three more premiums held through funds, fixed before they run

The method, the pass mark and the data source are those of R1 and R2. All three results are reported.

| Trial | Members, in equal weights | Source |
| --- | --- | --- |
| R3, trend following | AQMIX, PQTIX, AMFAX, ABYIX and RYMFX | Moskowitz, Ooi and Pedersen (2012) |
| R4, market-neutral style premiums | QMNIX, QSPIX and VMNFX | Asness, Moskowitz and Pedersen (2013) |
| R5, convertible arbitrage | CMNIX and ARBIX | Mitchell, Pedersen and Pulvino (2007) |

- **P14:** P13 with each of the three that passes, at the same 1% target. If none passes, P13 stands.
- **Missing distributions:** a year in which a fund lists none is reported. No correction is made unless it raises a fund's filed return, with the same checks as for SHRIX.
- **Known before the test:** trend funds did well in 2022, and AQR's funds did well from 2021 after poor years from 2018 to 2020. So this is not a blind test.
- **Trials so far:** this search has now tested more than 25 rules and 14 portfolios on mostly the same years. A result just above 2.0 would be partly luck.

## Result of R3, R4, R5 and P14

| Trial | Monthly Sharpe ratio, all years | t | From 2018 | From July 2021 | Correlation with P13 | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| R3, trend | +0.21 from 2007 | 0.9 | +0.21 | +0.20 | -0.06 | Fails |
| R4, market-neutral styles | +0.30 from 1998 | 1.6 | +0.45 | +1.26 | -0.09 | Fails, because t is under 2 |
| R5, convertible arbitrage | +0.63 from 2000 | 3.2 | +0.77 | +0.37 | +0.59 | Passes |

P14, which adds R5, gives +1.88. R5 moves with the members already held, so it lowers the ratio. R4 would have helped, but it missed the mark set before the test, so it stays out.

Several trend funds list no distribution in some years. Their returns may be understated, and no correction was made.

## P15, fixed before it runs

`pinnacle-value-all-outcomes.md` says that W1 can't trade today, because football-data's Pinnacle prices ended in July 2025. That is wrong. The Odds API lists Pinnacle among its European bookmakers, with history from June 2020, and this project already reads that source. Its page warns that the prices may be delayed.

- **P15, the headline:** every source that passed its own test, at the 1% target. It is P13 with W1 and R5. R5 is in, although P14 shows that it lowers the ratio, because leaving it out would be a choice made after its result.
- **P15 without R5** is also reported, as a second figure and not as the headline.
- **W1 after May 2025:** it earns nothing in the model, because its prices for those months were not bought. Those months count.
- **Stress:** P15 with W1's 2% price cut, and P15 with C4's double costs.

## Result of P15

| Portfolio, monthly | From 2018 | t | From July 2021 | From 2023 | Without 2020 | Quarterly |
| --- | --- | --- | --- | --- | --- | --- |
| P15, the headline: every source that passed | +1.985 | 6.0 | +1.73 | +1.87 | +1.76 | +1.74 |
| P15 without R5 | +2.07 | 6.2 | +1.86 | +1.85 | +1.86 | +1.81 |

**The headline misses the goal of 2.0.** The second figure is above it, at 6.8% a year over bills, 3.4% volatility and a drawdown of 3.5%. It was named as the second figure before the run. It leaves out a source that passed, after that source was seen to lower the ratio. So it is not a clean pass.

| Stress, from 2018 | P15 | P15 without R5 |
| --- | --- | --- |
| W1's prices 2% worse | +1.92 | +2.00 |
| C4's costs half as high again | not run | +1.78 |
| C4's costs doubled | +1.45 | +1.48 |

- **The error is larger than the gap.** Resampling P15's months in blocks gives a 90% range from 1.42 to 2.74. It can't tell 1.985 from 2.07.
- **The closed-end fund rule carries the most risk.** If its costs are double the assumed ones, both versions fall to about 1.5.
- **The figures are too high by an unknown amount.** The live eight were chosen with these years known. The search ran more than 25 rules and 15 portfolios on mostly the same years.
- **W1 has not been tested on The Odds API's prices.** Its record ends in May 2025.
