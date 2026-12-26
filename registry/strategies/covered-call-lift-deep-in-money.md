# Buy back the covered call once it is deep in the money

Draw `draw-1226181611`: an explore draw for a daily strategy in the options market. I commit this thesis before any test.

## The claim

Hold the S&P 500 with a one-month at-the-money call sold each month. When the index is more than one standard deviation above the strike, buy the call back and hold the stocks alone. Sell a new call at the next monthly expiry. This earns a higher net Sharpe ratio than the covered call held all the time.

## The mechanism

A covered call pays its seller for two things: the stock risk that is left, and the volatility that is sold.

- **At the strike, both are there.** The call's delta is about one half, and its gamma is at its highest. The seller holds half of the stock risk and all of the volatility premium.
- **Deep in the money, both are nearly gone.** The call moves almost one for one with the index, so the stocks and the call cancel. Little time value is left to earn. The position is close to a bill with a jump risk: it earns nothing from a rise and still loses in a large fall.
- **So the capital is idle.** With the call bought back, the same stocks earn the equity premium again until the next expiry.
- **Who is on the other side.** Investors who sell calls for income mostly hold them to expiry, as the index's rule does. They leave the capital idle after each strong start to a month.

The rule acts on one side only. Far below the strike, the call is nearly worthless, and the covered call already moves like the stocks. A switch there would cost money and change little.

Against it:

- **It buys after a rise.** The rule adds stock exposure when the index has risen fast in a few weeks. If such rises tend to reverse, the rule loses.
- **The timing may have no pay.** Israelov and Nielsen find that a covered call's changing stock exposure has 26% of its risk and a return with a t-statistic of 0.4. If the exposure lost deep in the money was not missed, adding it back earns little.
- **More stock is more risk.** A higher return can come only from more stock on average. So the test must also compare the rule with a fixed mix of the two that holds as much `SPY`.
- **Costs.** Each switch pays a spread.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It splits the covered call into passive equity, short volatility and equity timing, and hedges the timing each day with futures. It doesn't test buying the call back. That step is mine.
- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It supports the sign of the premium that the seller of S&P 500 volatility earns.

**Hindsight.** I read the write-ups of the registry's other covered-call units before this thesis. I know that `CBOE-BXM` trailed `SPY` by about four points a year from 2002 to 2026, so a rule that holds more stock has a better return in this sample. `put-write-model-delta-hedged` is the nearest unit. It hedges the drift of the delta each week, and its long in `SPY` after a rise gained 0.6% a year. That is the same side as this rule, on most of the same years. So this test is not independent of it.

**What I counted first.** Before I fixed the rule, I counted how often its signal is true, from `SPY`'s closes, the VIX and the expiry calendar. It is true on 16% of days, with about 17 switches a year. I computed no return. I counted one threshold only, the one below.

## What the dependency graph says

Neither `CBOE-BXM` nor `SPY` has a report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` names neither. So this thesis uses no edge.

## The exact rule

- **Tickers:** `CBOE-BXM` and `SPY`. **Benchmark:** `CBOE-BXM` bought and held.
- **Rebalance:** daily, on daily bars. All in one of the two, always.
- **The strike, K:** `SPY`'s close on the latest monthly expiry, from `market.expiry` in `macro-calendar`. The index sells its call on that day, at the money.
- **The time left, T:** the weekdays to the next expiry, from `market.ahead`, over 252.
- **The volatility, σ:** the last `VIXCLS` that is public, over 100.
- **Condition:** hold `SPY` while ln(S / K) is above σ√T, where S is `SPY`'s last close. That is one standard deviation, a call delta of about 0.84. Otherwise hold `CBOE-BXM`. On the day of an expiry, hold `CBOE-BXM`, because the index sells its new call that day.
- **Timing:** the rule reads the closes to the day before, and trades at the day's close.
- **Parameters:** the threshold of one standard deviation is a convention. The others are facts of the calendar or of units. I tune none of them, and this draw will try no other value.
- **Costs:** the registry's spread of each ticker and the index's monthly roll cost.
- **Sample:** from 2002, when the daily values of `CBOE-BXM` start.

## The result expected, and what refutes it

I expect `SPY` on about 16% of days, a return a year of up to one point more than `CBOE-BXM`, and a slightly higher volatility. I expect a small gain in the Sharpe ratio at best. I don't expect `paper trade`.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-BXM` held.
- The net Sharpe ratio is at or below that of a fixed mix of `SPY` and `CBOE-BXM` with the rule's own average share of `SPY`.
- On the days when the rule holds `SPY`, `SPY` returned no more than `CBOE-BXM` on average, before costs.
- The beta of `CBOE-BXM` to `SPY` on those days is above 0.4. The call would then not have cancelled most of the stocks, and the mechanism would be wrong.
