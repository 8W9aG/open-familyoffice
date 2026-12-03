# Intermediate Treasuries while jobless claims rise

## The claim

When new claims for unemployment insurance trend up, intermediate Treasuries earn more than bills over the next week. So hold IEF, the iShares 7-10 year Treasury ETF, at the start of each week when the mean of the last 4 weekly initial claims (FRED's ICSA, as known then) is above the mean of the last 26. Otherwise hold three-month bills. The rule earns more per unit of risk than IEF bought and held, after costs.

## The mechanism

Initial claims are the fastest official measure of lay-offs: the Department of Labor publishes each week's count on the Thursday after it. A rise in claims is early news that the labour market is weakening. The Federal Reserve answers a weaker labour market with lower policy rates, and investors then also want more compensation to hold risky assets, so Treasury yields fall and Treasury prices rise. If the bond market prices a slow build-up of lay-offs gradually, and not at once, a trend in claims leads Treasury returns. When claims fall, the economy grows, rates tend to rise, and bills lose less than intermediate bonds. The ones who lose are holders who sell Treasuries, or stay out of them, while the labour market turns.

`ief-macro-momentum` reads the monthly unemployment rate over one year as one half of one of four themes. Claims are weekly and move months before the unemployment rate, so this unit tests whether the faster labour signal, by itself, times bonds.

## The sources

- Ludvigson and Ng (2009), "Macro factors in bond risk premia", Review of Financial Studies 22(12), 5027–5067, December 2009 (NBER Working Paper 11703, October 2005). It reports that factors of many macro series, real activity and employment among them, predict excess returns of Treasury bonds. The pages that could be read (the NBER page and part of the journal's page) did not state its sample end, and they did not state the sign of the real factor in its own words. So this thesis rests on it only for the claim that real-activity data predict bond returns, not for the sign. The split for the out-of-sample check is at its publication year, 2009.
- `ief-macro-momentum` (Brooks 2017): the unit whose business-cycle theme this one isolates and makes faster.

## The exact rule

- Ticker traded: IEF.
- Series read: FRED's ICSA, initial claims, seasonally adjusted, weekly, read as known at each bar from its ALFRED vintages. It is registered as the untradable ticker `ICSA`.
- Horizon: weekly, on IEF's daily bars.
- Signal: hold while `mean(series(fred.ICSA), short) > mean(series(fred.ICSA), long)`, with `short: 4` and `long: 26` weekly values. Four weeks is the average that the Department of Labor itself reports, which smooths holiday weeks. Twenty-six weeks is half a year. Both were chosen before the test and were not searched.
- Sizing: the whole book long IEF while the signal holds, else bills.
- Benchmark: IEF bought and held, set with `benchmark: IEF`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above IEF's, and a smaller drawdown, because the rule is out of IEF while claims fall, as in 2021 and 2022, when rates rose most, and in IEF in 2008 and 2020, when claims rose and yields fell.

Refuted if the net Sharpe ratio over IEF's span is at or below IEF's, or the deflated Sharpe ratio is below the harness's level, or the mean excess over IEF after 2009 isn't above 0.
