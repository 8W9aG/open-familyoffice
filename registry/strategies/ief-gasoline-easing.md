# Intermediate Treasuries while gasoline prices fall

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
