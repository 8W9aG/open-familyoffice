# Sell calls only when a VIX that is high against policy news has begun to fall

Draw `draw-1231213318`: a revise draw for a daily strategy in the options market. It revises `option-side-vix-over-policy-news` and is trial 3 of the family of `option-side-policy-uncertainty`. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with one option trade beside it. Own VIX calls by default. Sell calls on stocks only when two things are true: the VIX is high against US policy news by the standard of the last year, and the VIX has begun to fall. This earns a higher net Sharpe ratio than the two option trades held in equal shares.

## What failed in the first two trials, and what this one changes

| Trial | What it did | What failed |
| --- | --- | --- |
| 1, `option-side-policy-uncertainty` | Sold calls while the news was uncertain | It sold its VIX calls as each crash began |
| 2, `option-side-vix-over-policy-news` | Sold calls while the VIX was high against the news | It kept the VIX calls in 2008. In 2020 it sold them on 20 February, as the fall began, and lost 32.4% while `CBOE-VXTH` gained 27.6% |

Both rules left the calls on a sign that stress had arrived. Neither asked if the stress was still growing. In trial 2 this follows from the ratio itself: the VIX rises faster than the count of articles, so each crash makes options look dear.

This trial keeps trial 2's ratio and its windows, and adds one condition. The rule may sell calls only while the median VIX of the last 5 trading days is at or below its median of the last 21.

## The mechanism

A VIX that is high against the news has two phases.

- **Fear grows.** The VIX rises from week to week. Its price for the next month can still be too low, because sellers of volatility are slow to ask for more. Cheng (2019) reports that the premium in VIX futures doesn't rise at once when risk rises. The owner of a VIX call should keep it here.
- **Fear passes.** The VIX falls from its peak, and is still high for the news. Investors who were hurt still buy protection. The VIX call then loses value as the VIX falls, and the seller of a call on stocks collects a rich premium.

**Who is on the other side.** In the first phase, it is the seller of VIX calls who asks too little. In the second, it is the investor who buys options after the fall.

Against it:

- **Stocks rebound when the VIX falls.** `CBOE-BXMD` then caps the rise. `CBOE-VXTH` holds all of it, and loses at most about 1% a month on its calls. This is the strongest case against the rule: the second phase may be the worst time to sell a call.
- **The index may own no calls in a panic.** `CBOE-VXTH` buys none while the VIX future is above 50. New calls bought in the first phase are also dear in cash terms.
- **Slow falls.** In a long bear market the VIX rises and falls many times. The rule then switches often, and each switch costs.
- **A near neighbour failed.** `buy-write-vix-spike-easing` leaves `CBOE-BXMD` for bills while a high VIX rises. Its Sharpe ratio was +0.55 against +0.57. `vix-calls-when-curve-flat` found that VIX calls bought under stress cost more than others outside March 2020.

## The sources

- **Kelly, B., Pástor, L. and Veronesi, P. (2016).** The Price of Political Uncertainty: Theory and Evidence from the Option Market. *Journal of Finance*. Reviewed in `docs/literature/review-4274.md`, from the draft of 12 July 2015. Its sample runs through 2012. It reports that options that span political events cost more. It is the source of the family's idea, that policy news should show in the price of options. It tests no rule like this one.
- **Cheng, I.-H. (2019).** The VIX Premium. *Review of Financial Studies* 32(1). Reviewed in `docs/literature/review-4395.md`, from its abstract, appendix and code notes. It says that a rise in risk need not raise the expected profit from selling volatility. It studies VIX futures, and not VIX calls. The review warns that an index alone can't recover the premium.

The condition on the VIX's direction is this unit's own.

**Hindsight.** This idea comes from trial 2's result on the same years. I know that the VIX rose from 20 February to the middle of March 2020, so the new condition will probably keep the VIX calls through that crash. I know that `CBOE-VXTH` gained 27.6% in that span. So a better Sharpe ratio than trial 2's is likely by construction, and is no evidence. I also know that `put-write-vix-curve-easing` did well with a like condition, and that two crashes carried it. For this reason the tests below include one with both crashes left out. I have computed no value of the new condition and no return on this rule.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-VXTH` have no report in `docs/tickers/`. The draw suggests no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-BXMD` and `CBOE-VXTH`. **Benchmark:** the two bought and held in equal shares, as in the first two trials.
- **Rebalance:** daily, on daily bars.
- **Dear for the news:** FRED's `VIXCLS` divided by FRED's `USEPUINDXD`, each the newest value known at the bar. Its median over the last 21 bars is above its median over the last 252. This is trial 2's condition.
- **Easing:** the median of the last 5 values of `VIXCLS` is at or below the median of its last 21.
- **Position:** all in `CBOE-BXMD` while both are true. Otherwise, all in `CBOE-VXTH`.
- **Parameters:** `month: 21` and `year: 252` are trial 2's. `week: 5` is one trading week, the same span as the family of `put-write-vix-curve` uses for the VIX's direction. Medians, so that one day's jump causes no switch. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- **Timing:** before the news index's first ALFRED vintage on 2014-03-27, the harness estimates each release at the usual lag.
- **Costs:** the registry's roll cost and spread of each index.
- **Sample:** from April 2006. `CBOE-BXMD` has older bars than `CBOE-VXTH`, so the rule holds bills on some days until spring 2007, as trial 2 did.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` on 25% to 40% of days, and 10 to 20 switches a year. I expect a Sharpe ratio above trial 2's +0.50, for the reason under hindsight, and within 0.10 of that of equal shares. I expect no check on the excess over the benchmark to pass.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-VXTH` alone.
- On the days when the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-VXTH` on average.
- On the days when the ratio is high and the VIX is not easing, which are the days that this trial moves, `CBOE-VXTH` returned no more than `CBOE-BXMD` on average.
- The net Sharpe ratio is at or below that of equal shares with September to November 2008 and 20 February to 23 March 2020 left out of both. Then two crashes, and not the signal, make the result.
