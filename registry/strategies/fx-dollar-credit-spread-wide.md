# Foreign currencies against the dollar while US credit spreads are wide

Draw `draw-1227100013`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

Foreign currencies earn more against the dollar over the quarters that start with wide US credit spreads. When Moody's Baa corporate bond yield less the ten-year Treasury yield is above its mean of the last five years, seven foreign currencies held against the dollar earn more than three-month Treasury bills. A rule that holds them only then, and bills otherwise, has a net Sharpe ratio above 0 and above that of the seven currencies always held.

No strategy in the registry that trades currencies reads a corporate credit spread. Four related units bet on the dollar against all currencies at once with another US signal: `fx-dollar-carry-seven` (short rates), `fx-dollar-funding` (commercial paper), `fx-dollar-industrial-production` and `fx-dollar-money-growth`. All were rejected.

## The mechanism

Investors run to the dollar when credit is under stress. The dollar rises, and a US investor who still holds foreign currency carries a risk that few want at that time. If the investor is paid for it, the pay comes afterwards, as the dollar gives back its rise. So a wide spread should mark a high expected return on foreign currency, as it does for stocks and corporate bonds. Those who lose are the investors who buy dollars for safety late, at a high price.

There are reasons to doubt it:

- A spread can be wide and still be widening. Then the dollar is still rising, and the rule holds the falling side. A quarterly rule can't react inside the quarter.
- The yen and the franc are havens too. They often rise with the dollar in a crisis, so they have less to give back.
- Spreads can stay above their mean for years, and the pay may be small beside the volatility of currencies.

When spreads are narrow, the mechanism says that the pay is low. It doesn't say that it is negative. So the rule then holds bills, and doesn't short the currencies.

## The sources

This run was unattended, so it read no web page. The papers are cited from general knowledge and from the notes in issue #1506. Neither was read for this thesis, and neither gives this rule.

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical currency risk premia", *Journal of Financial Economics* 111(3). The main source, for the claim that the expected return on foreign currency against the dollar is high in bad US times. **Published: 2014**, and as a working paper in September 2010. Its sample end wasn't checked, so none is given. Its own predictors are the average forward discount and US industrial production, not a credit spread. Issue #1506 asks for its review.
- Fama and French (1989), "Business conditions and expected returns on stocks and bonds", *Journal of Financial Economics* 25(1): the default spread as a sign of high expected returns on stocks and bonds.

**What was known before the test.** The verdicts and some results of the four units above were known. So was the dollar's broad path: it rose in the second half of 2008, from 2014 to 2015, in March 2020 and in 2022, and fell in 2009 and in late 2020. Spreads were very wide at the start of 2009 and in spring 2020, before two of those falls. So the thesis has hindsight on those two episodes. `hyg-baa-spread-value` uses the same condition on high-yield bonds, and was rejected at a Sharpe ratio of +0.37.

## What the dependency graph says

The latest build (2026-12-15) has `BAA10Y` as a member. The reports on `AUDUSD`, `CADUSD` and `EURUSD` say that no usable edge leads into them. The other four tickers have no report. The thesis uses no edge, and the graph gives it no support.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. Each quotes the foreign currency in dollars. Each earns its own carry from the two short rates (#1081), and pays its spread and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Signal: FRED's `BAA10Y`, daily, read as known at the bar.
- Condition: the last value is above the mean of the last `spread_window` = 1,260 daily values, about five years.
- Sizing: equal weights, long only. All seven are held when the condition is true. Bills are held otherwise.
- Benchmark: the default, the seven pairs bought and held in equal shares.

The window is that of `hyg-baa-spread-value`, taken before any test. No other window will be tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.05 to 0.3, above the benchmark's, with the currencies held in a third to a half of the quarters. The gains should come in 2009 and from mid-2020. The largest losses should come in a quarter that starts with a wide spread which then widens, such as the second half of 2008. The condition changes seldom, so the test has little power.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, or if the deflated Sharpe ratio is below the harness's level.
