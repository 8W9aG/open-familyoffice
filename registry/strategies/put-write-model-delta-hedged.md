# Put-writing on the S&P 500, hedged at the put's model delta

Draw `draw-1225215448`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as the seventh trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

## What failed in the unit that it revises

`put-write-delta-hedged` held `CBOE-PUT` all the time, and each week traded `SPY` to bring the book's stock exposure back to one half. Its net Sharpe ratio was +0.47 against +0.52 for `CBOE-PUT` held. Its write-up gives three reasons:

- **The estimate of the delta was too extreme.** It was the volatility of `CBOE-PUT` over that of `SPY`, on five daily returns. In the fifth of the days with the lowest estimates, the mean estimate was 0.13 and the beta that followed was 0.42. In the highest fifth, they were 0.89 and 0.79.
- **The estimate was old after a roll.** Each month's new put has a delta of about 0.5, but the five returns still came from the old put.
- **The short sold stock before stock rose.** The next trial, `put-write-hedged-while-vix-rises`, gated the short on the VIX. Its gain was too small to tell from zero. Its write-up says that another gate is unlikely to settle it, and that the next step is the option's own delta.

This revision changes one thing: how the rule finds the delta.

## The claim

Hold `CBOE-PUT` all the time. Each week, hedge the drift of its delta from one half, with the delta that the Black–Scholes model gives from the put's own strike, its days to expiry and the VIX. This removes more of the drift than the estimate from five returns. It earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with a smaller maximum drawdown.

## The mechanism

The index sells a put at the money on each third Friday and holds it to the next one. So its strike is close to the index's level on that day, and its expiry is public. With the VIX as the volatility, these give the delta with no returns at all. The delta is 0.5 on the day of a roll, and it moves only when the index leaves the strike or when time passes.

The buyer of the put pays the seller for the risk of volatility and jumps. Nobody pays for the drift of the delta, which Israelov and Nielsen (2015) find to be 26% of a covered call's risk, with a return that can't be told from zero. A hedge at the right delta removes that part and keeps the paid one. A hedge at a noisy delta adds a random position in stock, which has a cost and no return.

**The case against it.**

- **A better delta may make a losing trade more exact.** The hedge is still short after a fall and long after a rise. In this sample, stock rose after falls. If the drift was paid, a better hedge loses it more surely.
- **The hedge is weekly.** Near expiry, the delta of a put close to its strike can cross from 0 to 1 in days. A delta that is right on Friday can be wrong on Wednesday.
- **The VIX is not the put's own volatility.** It averages all strikes at 30 days. FRED posts it one business day late.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It hedges a covered call each day at its Black–Scholes delta, to a target of 0.5, before costs. By put-call parity, a covered call and a cash-secured put with one strike and expiry hold nearly the same position.
- **Derman, E. and Miller, M. B. (2016).** The Volatility Smile. Reviewed in `docs/literature/volatility-smile.md`. With a skew, the delta under local volatility differs from the Black–Scholes delta: 0.46 against 0.54 for its one-year example. So the model's delta is itself an approximation.

**Hindsight.** I read the results of the family's six trials before this thesis, on the same years. I know that stock rose after the falls that opened the short, and that the hedge gained in 2008 and in March 2020. So no year is out of sample for me. The split at 2014 is only out of the paper's sample.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has a `CBOE-` ticker, and neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The strike, K:** `SPY`'s close on the latest monthly expiry, from `market.expiry` in `macro-calendar`. The rule looks for it in the last 17 bars, and then in the last 26. Two expiries are never fewer than 17 sessions apart, so the first window holds one at most.
- **The time left, T:** the weekdays to the next expiry, from `market.ahead`, at least 1, over 252.
- **The delta:** δ = N(−d), with d = ln(S / K) / (σ√T). S is `SPY`'s last close, and σ is the last `VIXCLS` over 100. This leaves out the model's small term in σ²T/2, so that a put at the money has a delta of exactly 0.5. The grammar has no normal distribution, so N(x) is 1 / (1 + e^(−1.702x)), which is within 0.01 of it.
- **`SPY`:** 0.5 − δ of capital: short when S is below K, and long when it is above. The long is bought with borrowed cash.
- **Parameters:** the target of 0.5 is the revised unit's. The others are conventions or facts of the calendar. I tune none of them, and this draw will try no other value.

## The result expected, and what refutes it

I expect the beta of the book to be closer to 0.5 in each fifth of the estimated delta than the revised unit's, which ran from 0.80 to 0.35. I expect a volatility of 9% to 11%, and a drawdown below 30%. I expect a Sharpe ratio close to that of `CBOE-PUT` held, and I give the claim less than an even chance. I don't expect `paper trade`.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the paper's sample.
- The volatility that a constant beta to `SPY` does not explain is at or above that of `CBOE-PUT` held, 6.1% a year. The hedge would then not have removed the drift.
