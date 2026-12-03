# Intermediate Treasuries while jobless claims rise

## In brief

- **Claim:** A rising four-week trend in weekly jobless claims predicts that intermediate Treasuries beat bills over the next week.
- **Rule:** Each week, hold IEF while the 4-week mean of initial claims is above the 26-week mean, else bills.
- **Result:** Sharpe +0.06 against IEF's +0.19 from 2002 to 2026, with a drawdown of 12% against 25%; rejected.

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

## The result

**Rejected.** Run on 2002-08-06 to 2026-12-02, 6,121 daily periods, from IEF's first bar. One trial in the family.

| Metric | Strategy, net | IEF bought and held |
| --- | --- | --- |
| A year | +2.0% | +2.9% |
| Volatility | 4.3% | 6.8% |
| Sharpe ratio | +0.06 | +0.19 |
| Max drawdown | -12.1% | -24.5% |

- It held IEF 35% of the time. Its beta to IEF is 0.40.
- Deflated Sharpe ratio 0.62, below the level of 0.95. StepM does not reject a zero alpha. Its mean excess over IEF after costs and tax is below 0, so the excess check fails.
- Costs take 21% of its Sharpe ratio before costs, within Carver's limit of a third. So the rule did not fail on costs.
- **After the source:** the mean excess over IEF is below 0 both before and after Ludvigson and Ng's publication in 2009 (-0.007% and -0.003% a period). The harness gives Sharpe ratios of +0.45 against IEF's +0.35 after 2009 on its split basis, but the mean excess is still negative, so the edge did not hold after the source.

**The thesis did not hold.** The year-by-year returns show why. The rule did avoid most of IEF's loss in 2022 (-6.5% against -15.4%) and was out in 2024 and 2026, when IEF lost. But claims rose in spring 2022 from a record low while the Federal Reserve raised rates, so the rule held IEF in part of its worst year. It held IEF in early 2009, when claims were still high but yields rose (-6.6%). And it missed most of IEF's gains in years of falling claims and falling yields, such as 2010, 2011, 2014, 2019 and 2020 (from March, claims fell from their peak while yields stayed low). Treasury yields follow the Federal Reserve's expected path and the term premium, and the direction of claims is one weak input to both: in the years after 2009 the Federal Reserve held rates near zero whatever claims did. The 4- and 26-week means were not searched, so the result is one trial and not a fit.

## What the unit had to do without

- The paper's own factors: Ludvigson and Ng build them from more than a hundred macro series. One series, claims, is a narrow stand-in for their real factor.
- A long sample: IEF starts in 2002, so the test covers about two business cycles. A Treasury return series from before 2002 would give more recessions.
- The sign of the real factor in the paper, which the pages that could be read did not state.

## Datasets that would make it better

- `fed-gsw-treasury-curve` (already wanted by `ief-macro-momentum`): zero-coupon Treasury yields from 1961, to test the claims signal over the recessions since 1967, when ICSA starts.

## Literature issues

- Ludvigson and Ng (2009), "Macro factors in bond risk premia": issue 1704.
