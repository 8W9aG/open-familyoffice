# Foreign currencies against the dollar while US credit spreads are wide

Draw `draw-1227100013`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Foreign currencies earn more against the dollar over quarters that start with wide US credit spreads.
- **Rule:** Each quarter, hold seven currencies against the dollar when the Baa spread is above its five-year mean, else bills.
- **Result:** Sharpe +0.30 against the seven pairs' buy and hold's +0.01 from 1997 to 2026, with a drawdown of 21% against 30%; rejected.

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

This run was unattended, so it read no web page. The papers are cited from general knowledge and from the notes in issue #1506. Neither was read for this thesis, and as far as is known here, neither gives this rule.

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

## The result

The harness says **rejected**. It ran on 1997-01-02 to 2026-12-25, 7,800 daily periods, with each pair's carry, its spread and IBKR's FX commission. This was the only run of the rule: no other window or series was tried. The returns, Sharpe ratios and drawdowns below are net of costs and before UK tax.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +231.6% | +82.8% |
| Return a year | +4.1% | +2.0% |
| Volatility | 6.4% | 8.7% |
| Sharpe ratio | +0.30 | +0.01 |
| Max drawdown | -21.2% | -29.6% |

- Deflated Sharpe ratio 0.947 over 1 trial, against the level 0.95: **failed**. This check alone rejects the unit.
- StepM at a family-wise error of 10% rejects a zero alpha: passed.
- Excess after costs and tax: the monthly Sharpe ratio over bills is 0.064 above the benchmark's, with a one-sided p of 0.035: passed.
- The look-ahead oracle was caught. The rule held the currencies in 38% of the periods. Costs took 1.9% of capital over the whole test.
- Shared pool: not a candidate, because the in-market probabilistic Sharpe ratio is 0.947 against 0.95.

**The thesis did not hold by its own test.** It said that a deflated Sharpe ratio below the harness's level refutes it. The other two conditions went its way: the net Sharpe ratio is above 0 and above the benchmark's, and it is at the top of the range expected. The miss is small, but it is no reason to try another window. The next section says why the figure is more likely too high than too low.

**After the source (split at 2014-12-31, the end of the year of publication).** 3,123 periods come after it. The mean excess over the benchmark is +0.013% a period, against +0.003% before. Over bills, the strategy's Sharpe ratio is +0.33 after the date and the benchmark's is -0.31, worked out from the recorded daily returns. So the edge did not fade after publication. Much of the later excess comes from holding bills while the dollar rose.

## Why the near miss is weaker than it looks

These figures were worked out after the test, from the recorded daily returns. They change nothing in the verdict.

**The yen earned no carry in its best years.** The yen's short rate wasn't known yet in 1,029 of its 2,935 held periods. All of them are in the first spell, from July 1998 to October 2003, when the yen was the only one of the seven with bars. A holder of yen gave up the dollar's rate and earned almost nothing. If the yen's rate was zero in those periods, the rule's Sharpe ratio falls from +0.30 to about +0.21. A true rate a little above zero would give slightly more than that.

**One quarter carries much of the result.** The rule gained 21.4% in the fourth quarter of 1998, all of it in the yen. Without that quarter, the Sharpe ratio is +0.21. The thesis says that the dollar gives back a haven's rise. The yen's jump in that quarter came in one currency, which is a haven itself, so it is poor evidence for the thesis.

**On all seven pairs, the evidence is modest.** From 2004 the Sharpe ratio is +0.32 against the benchmark's -0.05, but its t-statistic is only 1.5.

**There are nine spells, not 7,800 bets.** The rule was in the market in 45 of 120 quarters, in nine spells:

| Spell | Strategy | Bills |
| --- | ---: | ---: |
| 1998-07 to 2003-10, the yen alone | +46.7% | +20.7% |
| 2008-01 to 2010-01 | +4.5% | +1.6% |
| 2010-07 to 2011-01 | +10.8% | +0.1% |
| 2011-10 to 2012-04 | +3.2% | +0.0% |
| 2012-07 to 2012-10 | +2.6% | +0.0% |
| 2015-07 to 2016-10 | +1.6% | +0.3% |
| 2019-01 to 2019-04 | +0.3% | +0.6% |
| 2020-04 to 2021-01 | +13.1% | +0.1% |
| 2022-07 to 2023-01 | +2.2% | +1.7% |

Eight of the nine beat bills. That is the best support that the thesis has. But the rises in 2009 and in 2020 are the episodes that the thesis already knew.

**The danger that the thesis named came true.** The rule held the currencies through the second half of 2008 and lost 8.2%, 4.1% and 4.5% in three quarters in a row. It then gained 10.0% and 6.6%. In the third quarter of 2022 it lost 5.2%, and it gained 7.2% in the next.

**The trial count is low.** The deflated Sharpe ratio counts one trial, because this unit has no family. But the registry has tested many rules for the same currencies, and four of them make the same kind of bet on the dollar with another US series. A count that included them would lower the figure further.

## What it had to do without

- **The yen's carry before 2002**, as above. The `wanted` entry in the spec asks for the rate.
- **Prices before late 2003 for six of the seven pairs.** FRED's H.10 rates go back further, but the registry holds them as series that can't be traded.
- **True vintages of the spread before 2014.** ALFRED's first vintage of `BAA10Y` is from January 2014. For earlier days the store estimates the release from the series' usual lag. The yields are market prices and are seldom revised, so the effect on a quarterly rule should be small.
- **The papers themselves.** They weren't read in this run, so the rule is this test's own and not a replication.

## Literature

- Issue #1506: Lustig, Roussanov and Verdelhan (2014).
- Issue #1141: Fama and French (1989).
