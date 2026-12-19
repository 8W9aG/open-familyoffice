# Intermediate Treasuries while gasoline prices fall

## In brief

- **Claim:** A falling half-year trend in retail gasoline prices predicts that intermediate Treasuries beat bills over the next week.
- **Rule:** Each week, hold IEF while the 4-week mean of US retail gasoline prices is below the 26-week mean, else bills.
- **Result:** Sharpe +0.23 against IEF's +0.20 from 2002 to 2026, with a drawdown of 11% against 25%; rejected.

## The claim

When the retail price of gasoline trends down, intermediate Treasuries earn more than bills over the next week. So hold IEF, the iShares 7-10 year Treasury ETF, at the start of each week when the mean of the last 4 weekly US retail gasoline prices (FRED's GASREGW, as known then) is below the mean of the last 26. Otherwise hold three-month bills. The rule earns more per unit of risk than IEF bought and held, after costs.

## The mechanism

Energy is the most volatile part of headline inflation, and gasoline is the price that households and forecasters see first. The Energy Information Administration surveys it every Monday, months before the CPI that contains it. A fall in gasoline is early news that headline inflation will come in lower, that inflation expectations will ease, and that the Federal Reserve has less reason to raise rates. Those lower the nominal yields of Treasuries, so their prices rise. If the bond market prices a slow trend in energy costs gradually, and not at once, the trend in gasoline leads Treasury returns. When gasoline rises, yields tend to rise, and bills lose less than intermediate bonds. The ones who lose are holders who wait for the monthly CPI to confirm an inflation turn that the pump already shows.

`ief-breakeven-trend` timed IEF with the market's own 10-year breakeven over a year, quarterly, and was rejected: the market's expectation is already in the price. `ief-cpi-nowcast-easing` used the Cleveland Fed's monthly CPI nowcast, which itself reads gasoline, and was rejected. This unit tests a faster and rawer input, at a weekly horizon, before the bond market's own expectation absorbs it.

## The sources

- Brooks, J. (2017), *A Half Century of Macro Momentum*, AQR Capital Management white paper, later in *The Journal of Portfolio Management*. As `ief-macro-momentum` records it, its Exhibit 1 gives a negative sign for government bonds on the 1-year change in the CPI inflation forecast: falling inflation forecasts are a signal to hold bonds. Its sample ends on **2016-12-31**, and AQR gives **2017-08-10** as its publication day. This unit takes Brooks's inflation theme only, with a weekly price that leads the CPI forecast, and a half-year trend in place of a one-year change. The backtest splits at the publication day.
- `ief-macro-momentum`, `ief-breakeven-trend` and `ief-cpi-nowcast-easing`: the units whose inflation signal this one makes faster.

## What the dependency graph says

No ticker report covers IEF, DGS10 or GASREGW, and the build as of 2020-01-01 suggests no edge from GASREGW to a Treasury fund. The rule uses no graph edge.

## The exact rule

- Ticker traded: IEF, with its coupons reinvested.
- Series read: FRED's GASREGW, the US regular retail gasoline price, all formulations, weekly, as known at each bar. It is registered as the untradable ticker `GASREGW`.
- Horizon: weekly, on IEF's daily bars.
- Signal: hold while `mean(series(fred.GASREGW), short) < mean(series(fred.GASREGW), long)`, with `short: 4` and `long: 26` weekly values. These are the windows of `ief-jobless-claims-trend`, chosen before this test and not searched.
- Sizing: the whole book long IEF while the signal holds, else bills.
- Benchmark: IEF bought and held.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above IEF's, and a smaller drawdown. The rule should be out of IEF in 2021 and the first half of 2022, when gasoline rose to a record and yields rose most, and in IEF in late 2008, 2014–2015 and 2020, when gasoline collapsed and yields fell.

Refuted if the net Sharpe ratio over IEF's span is at or below IEF's, or the deflated Sharpe ratio is below the harness's level, or the mean excess over IEF after 2017-08-10 is not above 0.

## The result

**Rejected.** Run on 2002-08-06 to 2026-12-18, 6,133 daily periods, from IEF's first bar. One trial in the family.

| Metric | Strategy, net | IEF bought and held |
| --- | --- | --- |
| A year | +2.7% | +2.9% |
| Volatility | 4.5% | 6.8% |
| Sharpe ratio | +0.23 | +0.20 |
| Max drawdown | -10.5% | -24.5% |

- It held IEF 41% of the time. Its beta to IEF is 0.45, and its beta to the stock market is -0.06.
- Deflated Sharpe ratio 0.87, below the level of 0.95. StepM does not reject a zero alpha. Its mean excess over IEF after costs and tax is below 0 (-0.003% a period), so the excess check fails. While in the market, it earned a little less than IEF on the same days, and the exposure null puts it at the 79th percentile (p = 0.21).
- Costs take 6% of its Sharpe ratio before costs, within Carver's limit of a third. So the rule did not fail on costs.
- **After the source:** after Brooks's sample end (2016-12-31), over 2,505 periods, the Sharpe ratio is +0.63 against IEF's +0.12 on the harness's split basis, and the mean excess over IEF is +0.008% a period. Before it, the rule trailed IEF (+0.61 against +0.70, mean excess -0.007% a period). So the edge held after the source, but not over the whole span, and one good span of eight years does not pass the deflated Sharpe ratio.

**The thesis held in part.** The rule did what the mechanism says in the inflation shocks. It was out of IEF for all of 2021 (0.0% against -3.4%) and lost less than half of IEF's loss in 2022 (-6.7% against -15.4%). It caught most of the falling-yield years of 2020 and 2023 (+14.6% against +3.2%, because it held IEF in the bank failures of March 2023, was out from May to October, when yields rose to their peak, and was in for the fall in yields in November and December). But before 2017 gasoline and Treasury yields often moved the same way, because both followed growth: in 2008 and in the oil collapse of 2014–2015, gasoline fell with yields, as the thesis expects, but in 2003, 2011, 2012 and 2019 the rule was in IEF on the wrong weeks or out of it in the rally (2011: +2.4% against +15.2%; 2019: +0.8% against +7.7%). When the Federal Reserve held rates near zero, an inflation signal had little to act on. And in mid-2022 retail gasoline fell from its June peak while the Federal Reserve kept raising rates to October, so the rule held IEF from mid-August through its worst months, September and October. The 4- and 26-week means were taken from `ief-jobless-claims-trend` before the test and were not searched, so the result is one trial and not a fit.

## What the unit had to do without

- A daily gasoline price. The retail survey is weekly and comes out on Mondays, so the signal lags the wholesale market by days. RBOB gasoline futures are not registered (see `wanted`).
- A long sample. IEF starts in 2002, so the test covers about ten energy cycles. GASREGW starts in 1990, and a Treasury return series from before 2002 would add the 1990 and 1998 oil shocks.
- Brooks's own inflation measure, a consensus forecast of CPI inflation. Retail gasoline is one input to headline inflation, not the forecast.

## Literature

Brooks (2017) is already planned for review in #1541. No new literature issue was opened.
