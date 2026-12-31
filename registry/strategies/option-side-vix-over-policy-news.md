# Buy VIX calls while the VIX is low against policy news, sell calls while it is high

Draw `draw-1231195903`: a revise draw for a daily strategy in the options market. It revises `option-side-policy-uncertainty` and is trial 2 of that family. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with one option trade beside it. Choose the side of that trade by the price of options against the news about economic policy, and not by the news alone. While the VIX is low against US policy uncertainty, by the standard of the last year, hold `CBOE-VXTH`, which spends 0% to 1% of its value each month on one-month VIX calls. While it is high, hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## What failed in the first trial, and what this one changes

The first trial held `CBOE-BXMD` while the 30-day mean of the policy index was above its one-year median, and `CBOE-VXTH` otherwise. All four of its tests failed. Its write-up gives three reasons:

| What failed | What this trial does |
| --- | --- |
| The rule never saw an option's price. High uncertainty told risk, and not the pay for it. | It divides the VIX by the policy index, so it sells only when options are dear for the news. |
| It sold its VIX calls when the news got worse, just before they paid. | News that gets worse before the VIX moves now lowers the ratio, so the rule buys or keeps the calls. |
| It held `CBOE-BXMD` on 64% of days, because a mean of a series with high peaks is often above its median. | It compares a median with a median. |

## The mechanism

- **Uncertain policy should make options dear.** Kelly, Pástor and Veronesi report that options whose lives span elections and summits cost more. So a rise in policy uncertainty should show in the VIX.
- **When it doesn't show, protection may be cheap.** Uncertainty is high in the news and the VIX is low. Traders of options set their price mostly from the recent moves of stocks, and stocks have been calm. A buyer of VIX calls then pays the price of a calm market in an uncertain one.
- **When the VIX is high and the news is not,** the fear comes from the fall in stocks itself. Buyers of protection may then overpay, and the seller of a call keeps the difference.
- **Who is on the other side.** In the first state, it is the seller of VIX calls who looks only at calm stocks. In the second, it is the investor who buys options after a fall.

Against it:

- **The market may be right.** A low VIX beside loud news can mean that the news doesn't matter for stocks. The calls then expire with no value, month after month.
- **The rule still sells its calls in a crash.** The VIX rises faster than the count of articles, so the ratio rises in a crash. The rule then moves to `CBOE-BXMD`. The one-month median slows this move, and may not slow it enough. `CBOE-BXMD` then falls with stocks, or caps the rebound.
- **The VIX is not the price of a VIX call.** That price also depends on the VIX futures and on the volatility of the VIX. The repo holds neither for the options in `CBOE-VXTH`.
- **`CBOE-VXTH` sizes its own calls by the VIX futures.** It buys none while that price is very low or very high. So on some days of a low ratio it holds only stocks.
- **A near neighbour failed.** `option-side-treasury-volatility` divides the VIX by the volatility of Treasuries, and buys puts while the ratio is low. All four of its tests failed.

## The sources

- **Kelly, B., Pástor, L. and Veronesi, P. (2016).** The Price of Political Uncertainty: Theory and Evidence from the Option Market. *Journal of Finance*. Reviewed in `docs/literature/review-4274.md`, from the draft of 12 July 2015. Its sample runs through 2012. It reports that one-month at-the-money puts that span a political event cost about 5.1% more. It studies dated events, and it tests no rule like this one.
- **Pástor, L. and Veronesi, P. (2013).** Political Uncertainty and Risk Premia. *Journal of Financial Economics*. Reviewed in `docs/literature/political-uncertainty-risk-premia.md`. It says that political uncertainty raises volatility and commands a risk premium. It tests stocks and not options.
- **Baker, S., Bloom, N. and Davis, S. (2016).** Measuring Economic Policy Uncertainty. *Quarterly Journal of Economics*. Reviewed in `docs/literature/measuring-economic-policy-uncertainty.md`. It is the source of the index. The review notes that the index rises with the VIX, often after prices have moved.

The step from these to a ratio of the VIX and the news is this unit's own.

**Hindsight.** I have read the first trial's result in full, and this trial is a response to it. I know that `CBOE-VXTH` made most of its gain in 2008 and in March 2020. I also know that in 2017 the VIX was very low while policy uncertainty was high, and that stocks stayed calm for that year. So I expect the rule to pay for calls in 2017 with no return. I have computed no value of this ratio and no return on this rule.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-VXTH` have no report in `docs/tickers/`. The draw suggests no edge. The thesis uses none.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-VXTH`. Benchmark: the two bought and held in equal shares, the harness's default, as in the first trial.
- Rebalance: daily, on daily bars.
- Signal: at each bar, FRED's `VIXCLS` divided by FRED's `USEPUINDXD`, each the newest value known at that bar.
- Condition: the median of the ratio over the last 21 bars above its median over the last 252 bars. When it is true, all in `CBOE-BXMD`. Otherwise, all in `CBOE-VXTH`.
- Parameters: `month: 21`, because each option lives for about one month. `year: 252`, one year of bars, as in the first trial. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Medians, and not means: one day with few articles gives a very high ratio, and a median ignores it.
- Timing: before the index's first ALFRED vintage on 2014-03-27, the harness estimates each release at the usual lag. Those values are later revisions.
- Costs: the registry's roll cost and spread of each index.
- Sample: from about spring 2007, one year of bars after `CBOE-VXTH` starts.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` on 40% to 55% of days, and 8 to 15 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-VXTH` alone.
- On the days when the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-VXTH` on average.
- On the days when the rule holds `CBOE-VXTH`, that index returned no more than `CBOE-BXMD` on average.
