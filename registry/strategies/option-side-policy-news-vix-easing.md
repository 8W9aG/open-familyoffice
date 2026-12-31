# Sell calls only when a VIX that is high against policy news has begun to fall

Draw `draw-1231213318`: a revise draw for a daily strategy in the options market. It revises `option-side-vix-over-policy-news` and is trial 3 of the family of `option-side-policy-uncertainty`. This thesis is committed before any test.

## In brief

- **Claim:** Selling calls pays only when a VIX that is high against policy news has begun to fall, and owning VIX calls pays at other times.
- **Rule:** Each day, hold `CBOE-BXMD` while the VIX is high against the US policy uncertainty index and falling, both by medians, and `CBOE-VXTH` otherwise.
- **Result:** Sharpe +0.58 against +0.57 for the two in equal shares from 2006 to 2026, with a drawdown of 39% against 45%; candidate.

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

## The test

`uv run python scripts/backtest.py option-side-policy-news-vix-easing --family`, on 2026-12-31 UTC. It ran on daily values from 2006-04-04 to 2026-12-29 (5,214 periods). It charges each index's roll and spread. It is trial 3 of its family. I changed nothing in the rule after the thesis. The rule held bills on 158 days up to 2007-03-23, because `CBOE-VXTH` did not have a year of bars yet.

## The result

**Verdict: `candidate`, and the thesis is refuted.** Four of its five tests pass. The fifth fails: without the two crashes, the rule is worse than equal shares. The label rests on the deflated Sharpe ratio, 0.990 against the level 0.95 over three trials. That check compares the rule with bills, and both indices hold stocks in a long rise. The checks on what the rule adds are mixed:

- **Excess after costs and tax:** it fails. The rule's monthly Sharpe ratio over the bills is 0.054 below that of the two in equal shares (one-sided p 0.95).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it qualifies. The null test gives p 0.008. That test doesn't leave out the crash of 2020, so it does not answer the fifth test.
- **Factors:** its alpha after the Fama–French five factors and momentum is +2.7% a year, with a standard error of 3.0%.

The first and last columns are the harness's record. Trial 2 is its own record on the same days. I computed the two single indices from their values, less their roll costs. All returns are net of costs and before UK tax.

| 2006 to 2026 | The rule | Trial 2 | `CBOE-BXMD` alone | `CBOE-VXTH` alone | Equal shares |
| --- | --- | --- | --- | --- | --- |
| Total | +560% | +385% | +432% | +546% | +491% |
| Return a year | +9.5% | +7.9% | +8.4% | +9.4% | +8.9% |
| Volatility | 15.7% | 16.0% | 16.6% | 16.4% | 15.2% |
| Max drawdown | −39.3% | −38.8% | −47.1% | −43.3% | −45.1% |
| Sharpe ratio over the bills, my computation | +0.55 | +0.45 | +0.46 | +0.52 | +0.53 |

The last row uses one formula for all columns: the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.58 for the rule and +0.57 for equal shares, because it also adjusts for autocorrelation.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | Yes, a gap of +0.02 (95% interval −0.18 to +0.22) |
| Sharpe ratio above that of the better index alone | Yes, a gap of +0.02 to `CBOE-VXTH` (−0.08 to +0.12) |
| `CBOE-BXMD` returned more on the days that the rule held it | Yes, 0.8 bp a day more, over 1,514 days (−1.2 to +2.7) |
| `CBOE-VXTH` returned more on the days that this trial moved | Yes, 3.3 bp a day more, over 1,139 days (−4.1 to +15.3) |
| Sharpe ratio above that of equal shares without the two crashes | **No**, +0.55 against +0.66, a gap of −0.12 (−0.25 to +0.01) |

The gaps use my formula, and come from unrounded figures. The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0, so the four passes are no evidence that the signal works.

**The crash of 2020 makes the gain over trial 2.** The thesis said that this was likely by construction, and it came.

| Span | The rule | Trial 2 | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- | --- |
| September to November 2008 | −3.8% | −8.0% | −30.6% | −3.2% | −17.8% |
| 20 February to 23 March 2020 | +23.7% | −32.4% | −32.3% | +27.6% | −5.3% |
| 3 January to 12 October 2022 | −28.1% | −23.3% | −21.8% | −28.9% | −25.4% |

In 2020 the rule still moved to `CBOE-BXMD` on 20 February, and went back to the VIX calls on 27 February. I chose the span of 2022 after the test, as an example of a slow fall. There the VIX rose and fell many times, and the VIX calls did not pay.

| Days left out | The rule | Trial 2 | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- | --- |
| 20 February to 23 March 2020 | +0.50 | +0.59 | +0.60 | +0.47 | +0.55 |
| September to November 2008 | +0.60 | +0.50 | +0.62 | +0.57 | +0.64 |
| Both | +0.55 | +0.67 | +0.79 | +0.50 | +0.66 |

**Outside the crashes, the new condition did harm.** On the 1,139 days that this trial moved to the VIX calls, `CBOE-VXTH` returned 2.4 bp a day less than `CBOE-BXMD` when both crashes are left out (95% interval 0.8 more to 5.3 less). So a rising VIX did not, in general, mark a time when VIX calls were cheap. It marked the two times when they paid many times their cost.

**The sold calls did a little better on their days.** Without the crashes, `CBOE-BXMD` still earned 1.0 bp a day more than `CBOE-VXTH` on the days that the rule held it. But it earned 1.7 bp a day more on the other days too. So the days that the rule chose were no better for sold calls than the rest.

By span, by the same formula:

| Span | The rule | Trial 2 | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- | --- |
| April 2006 to 2009 | +0.18 | +0.25 | +0.08 | +0.12 | +0.09 |
| 2010 to 2014 | +1.05 | +0.99 | +0.81 | +0.96 | +0.93 |
| 2015 to 2019 | +0.46 | +0.48 | +0.68 | +0.39 | +0.55 |
| 2020 to 2026 | +0.62 | +0.31 | +0.48 | +0.70 | +0.68 |

- **After the source's sample.** To the end of 2012, the harness gives the rule +0.59 against +0.42 for equal shares. After it, the rule has +0.76 against +0.89, and a mean excess of −0.002% a day. So the edge did not hold, and the `after the source` warning fires. These split figures don't subtract the bill rate.
- **With real vintages only.** From 2014-03-27, by my formula, the rule has +0.58 and equal shares +0.66.
- **One year carries the total.** The rule made 110.8% in 2020 against 53.5% for equal shares. It trailed equal shares in each year from 2021 to 2026.

**The switches cost a part.** With no cost for the switches, the return would be 10.1% a year in place of 9.5%, and the Sharpe ratio +0.58 by my formula.

**What I expected and what came.** From April 2007, `CBOE-BXMD` was held on 29% of days, inside the 25% to 40% that I expected. There were about 14 switches a year, inside 10 to 20. The Sharpe ratio came in above trial 2's and within 0.10 of equal shares, as expected. The check on the excess over the benchmark fails, also as expected.

## What the family says now

Three trials have read policy news to choose the side of an option trade. None beat equal shares outside the two crashes by more than 0.02, and this one is worse there than trial 2. The sample holds two crashes in which VIX calls paid, and a change of the rule can only fit those two again. A fourth trial needs a new kind of data, such as the prices of the VIX options, and not a new condition on the same series.

## A check of the signal

I rebuilt the new condition from the stored VIX, apart from the harness, and joined it to the days on which trial 2 held `CBOE-BXMD`. With a lag of three trading days from the VIX's date to the day of the return, it chose the same index on 99% of days. Lags of two and four days agree less, at 95% and 97%. That lag fits FRED's posting time and a fill at the next close, and it shows no look-ahead. It is also a real cost to the rule: in February 2020 it acted a week after the fall began.

## What it did without

- **The price of a VIX call.** The VIX stands in for it. The repo holds no VIX option chain (`vix-option-quotes` under `wanted`).
- **The VIX on its own day.** FRED posts it late.
- **The news index as people saw it before 2014.** Those values are later revisions, read at an estimated lag.
- **More crashes.** The sample has two, and they decide the result.

## Literature issues opened

None. Both sources that the thesis cites have a review in `docs/literature/`. No new source was read: this was an unattended run.
