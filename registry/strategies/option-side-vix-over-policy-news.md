# Buy VIX calls while the VIX is low against policy news, sell calls while it is high

Draw `draw-1231195903`: a revise draw for a daily strategy in the options market. It revises `option-side-policy-uncertainty` and is trial 2 of that family. This thesis is committed before any test.

## In brief

- **Claim:** Owning VIX calls pays while the VIX is low against policy news, and selling calls pays while it is high.
- **Rule:** Each day, hold `CBOE-BXMD` while the 21-day median of the VIX over the US policy uncertainty index is above its one-year median, and `CBOE-VXTH` otherwise.
- **Result:** Sharpe +0.50 against +0.57 for the two in equal shares from 2006 to 2026, with a drawdown of 39% against 45%; candidate.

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

## The test

`uv run python scripts/backtest.py option-side-vix-over-policy-news`, on 2026-12-31 UTC. It ran on daily values from 2006-04-04 to 2026-12-29 (5,214 periods). It charges each index's roll and spread. It is trial 2 of its family. I changed nothing in the rule after the thesis.

**One departure from the thesis.** I wrote that the sample starts in spring 2007. The run starts in April 2006, because `CBOE-BXMD` has older bars and its half of the rule works at once. `CBOE-VXTH` needs 252 bars first. So on 121 days up to 2007-03-20 the rule held bills. From 2007-04-04, the comparison is the same: +0.43 against +0.52 for equal shares, by the formula below.

## The result

**Verdict: `candidate`, and the thesis is refuted by all four of its tests.** The label rests on the deflated Sharpe ratio, 0.986 against the level 0.95 over two trials. That check compares the rule with bills, and both indices hold stocks in a long rise. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.058 below that of the two in equal shares (one-sided p 0.91).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it does not qualify. The null test gives p 0.998.
- **Factors:** its alpha after the Fama–French five factors and momentum is −0.7% a year, with a standard error of 1.5%.

The first and last columns are the harness's record. I computed the middle two from the indices' values, less their roll costs. All returns are net of costs and before UK tax.

| 2006 to 2026 | The rule | `CBOE-BXMD` alone | `CBOE-VXTH` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +385% | +432% | +546% | +491% |
| Return a year | +7.9% | +8.4% | +9.4% | +8.9% |
| Volatility | 16.0% | 16.6% | 16.4% | 15.2% |
| Max drawdown | −38.8% | −47.1% | −43.3% | −45.1% |
| Sharpe ratio over the bills, my computation | +0.45 | +0.46 | +0.52 | +0.53 |

The last row uses one formula for all four columns: the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.50 and +0.57, because it also adjusts for autocorrelation.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, a gap of −0.08 (95% interval −0.35 to +0.14) |
| Sharpe ratio above that of the better index alone | **No**, a gap of −0.08 to `CBOE-VXTH` (−0.49 to +0.24) |
| `CBOE-BXMD` returned more on the days that the rule held it | **No**, 0.9 bp a day less, over 2,687 days (−6.5 to +2.6) |
| `CBOE-VXTH` returned more on the days that the rule held it | **No**, 0.3 bp a day less, over 2,406 days (−2.7 to +2.9) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0. So the data don't show that the signal is harmful, only that it gave no help.

**Note, 2026-12-31.** `option-side-policy-news-vix-easing` is trial 3 of this family. The deflated Sharpe ratio over three trials is 0.975, and the verdict is still `candidate`.

**Against the first trial.** On the same dates and by my formula, this rule has +0.45 and the first trial +0.40. Its drawdown is 39% against 47%. I tested no interval for that gap, and both are below equal shares.

**It kept its VIX calls in one crash and sold them in the other.**

| Span | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| September to November 2008 | −8.0% | −30.6% | −3.2% | −17.8% |
| 20 February to 23 March 2020 | −32.4% | −32.3% | +27.6% | −5.3% |

- **In 2008** the rule held the calls from 23 September to 30 October. This is where the lower drawdown comes from.
- **In 2020** it moved to `CBOE-BXMD` on 20 February, as the fall began, and stayed there until 6 April. The switch cost it the whole gain of the calls.
- **Two crashes, two opposite answers.** So the better result in 2008 is no evidence that the signal finds cheap calls.

**The crashes don't explain all of it.** These are the Sharpe ratios by my formula with some months left out. I chose the months because the first trial's write-up did.

| Months left out | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| March 2020 | +0.52 | +0.53 | +0.42 | +0.48 |
| October 2008 | +0.44 | +0.53 | +0.52 | +0.56 |
| Both | +0.51 | +0.61 | +0.41 | +0.52 |

Without both months, the sold calls earned 1.1 bp a day more on their days, and the VIX calls lost 1.2 bp a day on theirs. So outside the crashes, a VIX that was low for the news did not mark a good time to own calls.

By span, by the same formula:

| Span | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| April 2006 to 2009 | +0.25 | +0.08 | +0.12 | +0.09 |
| 2010 to 2014 | +0.99 | +0.81 | +0.96 | +0.93 |
| 2015 to 2019 | +0.48 | +0.68 | +0.39 | +0.55 |
| 2020 to 2026 | +0.31 | +0.48 | +0.70 | +0.68 |

- **After the source's sample.** To the end of 2012, the harness gives the rule +0.61 against +0.42 for equal shares. After it, the rule has +0.65 against +0.89, and a mean excess of −0.011% a day. So the `after the source` warning fires. These split figures don't subtract the bill rate.
- **With real vintages only.** The good years are also the years with estimated release times and revised news counts. From 2014-03-27, by my formula, the rule has +0.37 and equal shares +0.66.

**The switches cost a part.** With no cost for the switches, the return would be 8.4% a year in place of 7.9%, and the Sharpe ratio +0.47 by my formula. That is still below equal shares.

**What I expected and what came.** I expected `CBOE-BXMD` on 40% to 55% of days, and it was 52%. I expected 8 to 15 switches a year, and there were about 11. I expected a Sharpe ratio within 0.10 of that of equal shares, and the gap was 0.06 in the record. I expected 2017 to give no return on the calls. The rule held them on 160 of 251 days, and `CBOE-VXTH` made 21.8% that year against 15.9% for `CBOE-BXMD`.

## A check of the signal

I rebuilt the signal from the stored vintages, apart from the harness. From 2015 it chose the same index on 97% of days, and on 92% of days up to March 2014. The rebuild uses simpler release times for the VIX and for the news before 2014. The days that differ are mostly near the threshold: the two medians are 3% apart there, against 19% on the other days. On four days that I read inside the harness, it held the index that its own medians name.

The news index is revised a lot. From its first vintage on, the last value of a day differs from its first by 19% at the median. The rule reads each value as it was known on the day of the decision.

## What it did without

- **The price of a VIX call.** The VIX stands in for it. The repo holds no VIX option chain (`vix-option-quotes` under `wanted`).
- **The index as people saw it before 2014.** Those values are later revisions, read at an estimated lag.
- **More crashes.** The sample has two, and the rule's result in each decides much of the total.

## Literature issues opened

None. Each source that the thesis cites has a review in `docs/literature/`. No new source was read: this was an unattended run.
