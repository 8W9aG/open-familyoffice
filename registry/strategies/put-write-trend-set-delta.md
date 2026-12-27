# Put-writing on the S&P 500, with its stock exposure set by the trend

Draw `draw-1227203035`: a revise draw for a weekly strategy in the options market. It revises `put-write-delta-hedged`, as a new trial of the family of `put-write-variance-managed`. I commit this thesis before any test.

## What failed in the unit that it revises

`put-write-delta-hedged` held `CBOE-PUT` all the time, and each week traded `SPY` to bring the book's stock exposure back to one half. Its net Sharpe ratio was +0.47 against +0.52 for `CBOE-PUT` held. Its write-up and those of its two successors give these reasons:

- **The estimate of the delta was too extreme.** It came from five daily returns. `put-write-model-delta-hedged` replaced it with the Black–Scholes delta, and that removed most of the drift. This rule keeps that delta.
- **The short sold stock before stock rose.** The hedge opened a short after each fall of a few weeks, in any market. With the model delta, the short still took 0.6% a year from the book.
- **It was a poor defence in a long fall.** Each roll sets the strike to the new, lower index, and the delta back to one half. So the book began each month of 2008 with the same half in stock. The drawdown with the model delta was 35.0%, against 32.1% for a constant share of `CBOE-PUT` with the same volatility.

The last two have one cause: the target. The hedge always returns to one half in stock. That is the delta of a new option, and no view on stock chose it.

## The claim

Hold `CBOE-PUT` all the time, hedge its delta at the model's value, and let the 12-month trend of `SPY` choose the stock exposure: one half in an uptrend, and none in a downtrend. This earns a higher net Sharpe ratio than `CBOE-PUT` held alone, with a much smaller maximum drawdown.

## The mechanism

A cash-secured put holds two things that earn a premium: stock, and short volatility. Israelov and Nielsen (2015) separate them, and find that a third part, the drift of the delta, earns nothing. Once the delta is hedged, the seller can choose the stock exposure apart from the option. The family's rules never did. They cut the whole position, and lost the option's premium with the stock risk, or they returned to one half in all markets.

- **Short volatility** pays the seller because buyers of puts pay for insurance. The seller keeps the put in each week, and more so in a downtrend, when insurance is dear.
- **Stock** pays a premium on average, but its long falls last many months. Moskowitz, Ooi and Pedersen (2012) find that the sign of a market's last 12 months predicts its next month. Their reason is that investors react slowly to news and then follow each other. Those who sell late in a long fall lose to a rule that sold early.

In a downtrend the rule holds a put with its whole delta sold. In an uptrend, a fall of a few weeks still opens a short, but only of the put's extra delta.

**The case against it.**

- **The trend may not predict.** Huang, Li, Wang and Zhou (2020) find that the 12-month return rarely predicts the next month, asset by asset. They trace the profits of the rule to differences in mean returns.
- **It is late at a turn.** The 12-month return is still below zero when a market rebounds, as in the spring of 2009. The whole-delta short then costs the most.
- **The option may pay nothing after costs.** `covered-call-short-volatility` sold `SPY` against `CBOE-BXM` at a fixed share from 2002 to 2026, and earned less than bills. In a downtrend this rule holds nearly that book, with a better hedge.
- **Few downtrends.** Since 2007 there are perhaps four. A gain can come from 2008 alone.

## The sources

- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. *Financial Analysts Journal* 71(6). Reviewed in `docs/literature/covered-calls-uncovered.md`. Its sample ends on 31 December 2014 (`sample_end: 2014-12-31`), and it was published in November/December 2015 (`published: 2015`). It is the main source. It tests a covered call, which holds nearly the same position as a cash-secured put with one strike and expiry. Its target is always one half.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum. *Journal of Financial Economics* 104(2). Reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in 2009. It gives the 12-month window.
- **Huang, D., Li, J., Wang, L. and Zhou, G. (2020).** Time Series Momentum: Is It There? Reviewed in `docs/literature/time-series-momentum-is-it-there.md`. It is the critique.

No source tests the two together. That is this draw's own idea.

**Hindsight.** I read the results of the family's seven trials before this thesis, on the same years. I know that 2008 was a long fall in which a trend rule was out of stock, and that the hedge at one half lost 28.6% in that autumn. So no year is out of sample for me. The split at 2014 is only out of the main source's sample.

## What the dependency graph says

Neither `registry/graphs/all.json` nor `registry/graphs/suggested-edges.json` has an edge that names `SPY` or a `CBOE-` ticker, and neither `CBOE-PUT` nor `SPY` has a report in `docs/tickers/`. So this thesis uses no edge from the graph.

## The exact rule

- **Tickers:** `CBOE-PUT` and `SPY`. **Benchmark:** `CBOE-PUT` bought and held.
- **Rebalance:** weekly, on daily bars.
- **`CBOE-PUT`:** always 100% of capital.
- **The delta, δ:** as in `put-write-model-delta-hedged`, with no change. δ = 1 / (1 + e^(1.702 d)), with d = ln(S / K) / (σ√T). K is `SPY`'s close on the latest monthly expiry, T is the weekdays to the next expiry over 252, and σ is the last `VIXCLS` over 100.
- **The target, τ:** 0.5 if `SPY`'s return over the last 252 bars, dividends included, is above zero. Otherwise 0.
- **`SPY`:** τ − δ of capital. In an uptrend that is long above the strike and short below it. In a downtrend it is a short of the whole delta.
- **Parameters:** `trend: 252` is the paper's 12 months. The target of 0.5 is the revised unit's, and 0 is no stock. I tune none of them, and this draw will try no other value.

## The result expected, and what refutes it

I expect a volatility of 8% to 11% and a drawdown of 15% to 25%. I expect a net Sharpe ratio 0.05 to 0.20 above that of `CBOE-PUT` held. I give the claim about an even chance. I don't expect `paper trade`, because about 20 years hold too few downtrends.

The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held, in the harness's table.
- The monthly Sharpe ratio over bills is at or below that of `CBOE-PUT` held.
- The maximum drawdown is at or above 27.0%, that of the revised unit.
- The Sharpe ratio is at or below that of `CBOE-PUT` held after 2014, the end of the main source's sample.
- The Sharpe ratio over bills is at or below that of the target alone: half in `SPY` in an uptrend and bills otherwise, with no option. The put would then add nothing to a trend rule.
