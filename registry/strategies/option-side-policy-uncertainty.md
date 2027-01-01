# Sell calls while policy uncertainty is high, buy VIX calls while it is low

Draw `draw-1225113612`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling calls pays while policy news is uncertain, and owning VIX calls pays while it is quiet.
- **Rule:** Each day, hold `CBOE-BXMD` while the 30-day mean of the US policy uncertainty index is above its one-year median, and `CBOE-VXTH` otherwise.
- **Result:** Sharpe +0.46 against +0.57 for the two in equal shares from 2006 to 2026, with a drawdown of 47% against 45%; candidate.

## The claim

Always hold the S&P 500 with one option trade beside it. Let the news about economic policy choose the side of that trade. While US policy uncertainty is above its normal level of the last year, hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. While it is below, hold `CBOE-VXTH`, which spends 0% to 1% of its value each month on one-month VIX calls. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **When policy is uncertain,** investors can't diversify the risk of a new law, tariff or budget fight. Pástor and Veronesi's model says that they ask to be paid for it. If that pay is also in the price of options, the seller of a call collects it.
- **When policy news is quiet,** few investors want protection, so VIX calls should cost least. The book then owns them, before the next shock.
- **Who is on the other side.** In uncertain times, it is the investor who buys options because of the headlines. In quiet times, it is the seller of VIX calls who collects a small premium and forgets the jump.
- **Why both sides hold stocks.** The model puts a premium in stocks too when policy is uncertain. So the rule never leaves stocks, and only the option trade changes.

Against it:

- **The signal is late in a crash.** Policy news follows a crisis. If uncertainty rises while the fall is under way, the rule sells its VIX calls before they have paid in full.
- **A sold call loses in a rebound.** Uncertainty is highest near the bottom of a fall. `CBOE-BXMD` then caps the rise that follows.
- **The price may already be right.** High uncertainty can be followed by high volatility. Then the dear option is worth its price.
- **The stock exposure differs a little.** A sold call lowers the book's exposure to stocks, so a rise in stocks helps `CBOE-VXTH` by more than the option trade says.
- **The rule doesn't see the option's price.** It reads only words in newspapers. The VIX may hold all that they say.

## The sources

- **Pástor, L. and Veronesi, P. (2013).** Political Uncertainty and Risk Premia. *Journal of Financial Economics* 110(3), December 2013. Reviewed in `docs/literature/political-uncertainty-risk-premia.md`, from its abstract and a summary. It says that political uncertainty commands a risk premium, which is larger in a weak economy, and that it raises volatility. It tests stocks and not options. The review states no sample end, so I give none.
- **Kelly, B., Pástor, L. and Veronesi, P. (2016).** The Price of Political Uncertainty: Theory and Evidence from the Option Market. *Journal of Finance*. I name it from memory and have not read it for this draw. As I recall it, options whose lives span elections and summits are dearer. That is the nearest evidence to this rule. It studies dated events, and not a daily count of news.
- **Baker, S., Bloom, N. and Davis, S. (2016).** Measuring Economic Policy Uncertainty. *Quarterly Journal of Economics*. Also named from memory. It is the source of the index that the rule reads.

**Hindsight.** I know that policy uncertainty was high in autumn 2008, in August 2011, in the spring of 2020 and in the spring of 2025. I also know that `CBOE-VXTH` made most of its gain over `SPY` in 2008 and in March 2020, from the write-up of `put-write-with-vix-calls`. I have read the write-ups of `collar-when-vix-curve-inverted` and `option-overlay-momentum`. I have counted the rows of the uncertainty index, and I have computed no return on this rule and no value of its signal.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-VXTH` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. The uncertainty index was not in any build. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-VXTH`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: FRED's `USEPUINDXD`, the daily news-based Economic Policy Uncertainty index for the United States, which has a value on all seven days of the week.
- Condition: the mean of its last 30 values above the median of its last 365 values. When it is true, all in `CBOE-BXMD`. Otherwise, all in `CBOE-VXTH`.
- Parameters: `month: 30`, because each option lives for one month and because the daily value is noisy. `year: 365`, because the level of the index drifts over the years. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Timing: each value is read from the day after its ALFRED vintage. The first vintage is 2014-03-27. The harness gives each earlier value an estimated release, at the index's usual lag. Those earlier values are the ones that the authors had revised by 2014.
- Costs: the registry's roll cost and spread of each index.
- Sample: from about April 2006, when `CBOE-VXTH` starts.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` on 40% to 55% of days, and about 10 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-VXTH` alone.
- On the days when the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-VXTH` on average.
- On the days when the rule holds `CBOE-VXTH`, that index returned no more than `CBOE-BXMD` on average.

## The test

`uv run python scripts/backtest.py option-side-policy-uncertainty`, on 2026-12-25. It ran on daily values from 2006-04-04 to 2026-12-24 (5,212 periods). It charges each index's roll and spread. It is one trial, in a family of its own. After #4271 changed how the harness fills a purchase, I ran it again as of the same time, and the record was identical. I changed nothing in the rule after the thesis.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.982 against the level 0.95 over one trial. That check compares the rule with bills, and both indices hold stocks in a long rise. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.067 below that of the two in equal shares (one-sided p 0.92).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it does not qualify. The null test gives p 0.81.

The first and last columns are the harness's record. The middle two hold one index throughout, in the harness's own simulator, with the same costs. All returns are net of costs and before UK tax.

| 2006 to 2026 | The rule | `CBOE-BXMD` alone | `CBOE-VXTH` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +327% | +432% | +549% | +493% |
| Return a year | +7.3% | +8.4% | +9.4% | +9.0% |
| Volatility | 16.6% | 16.6% | 16.4% | 15.2% |
| Max drawdown | −47.4% | −47.1% | −43.3% | −45.1% |
| Sharpe ratio over the bills, my computation | +0.40 | +0.46 | +0.53 | +0.53 |

The last row uses one formula for all four columns, the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.46 for the rule and +0.57 for equal shares. They are higher because the record also adjusts for autocorrelation, and the rule's daily returns have one of −0.14. The order is the same.

**Note, 2026-12-31.** `option-side-vix-over-policy-news` is trial 2 of this family. The deflated Sharpe ratio over two trials is 0.978, and the verdict is still `candidate`. `option-side-policy-news-vix-easing` is trial 3. Over three trials it is 0.961, and the verdict is still `candidate`. The rerun of that day ends on 2026-12-29, and the figures here are from the first run.

**Did the thesis hold? No.** All four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, a gap of −0.13 (95% interval −0.38 to +0.09) |
| Sharpe ratio above that of the better index alone | **No**, a gap of −0.13 to `CBOE-VXTH` (−0.55 to +0.26) |
| `CBOE-BXMD` returned more on the days that the rule held it | **No**, 1.0 bp a day less, over 3,354 days (−6.0 to +2.4) |
| `CBOE-VXTH` returned more on the days that the rule held it | **No**, 0.7 bp a day less, over 1,858 days (−2.6 to +1.5) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons. Each one holds 0. So the data don't show that the signal is harmful, only that it gave no help.

**The rule sold its VIX calls just before they paid.** This is the first risk that the thesis named, and it came in both crashes:

| Span | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| September to November 2008 | −30.6% | −30.6% | −3.2% | −17.8% |
| 20 February to 23 March 2020 | −31.1% | −32.4% | +27.6% | −5.3% |

In 2020 the rule moved between the two indices three times in the week before 26 February. It then held `CBOE-BXMD` until 13 May. The news about policy rose with the crash, and not before it.

**Two months don't explain all of it.** These are the Sharpe ratios by my formula with some months left out. I chose the months after I saw the result.

| Months left out | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| March 2020 | +0.46 | +0.53 | +0.42 | +0.49 |
| October 2008 | +0.47 | +0.53 | +0.52 | +0.56 |
| Both | +0.54 | +0.61 | +0.41 | +0.52 |

Without both months, the rule is 0.02 above equal shares and still 0.07 below `CBOE-BXMD` alone. In that case the sold calls earned 1.4 bp a day more on their days. The VIX calls still lost 0.7 bp a day on theirs, and neither crash month fell on those days. So quiet policy news did not mark a good time to own them.

**The signal told risk, and not the pay for it.** `CBOE-BXMD` had a volatility of 18.7% on the days of high uncertainty and 11.9% on the others. Options may well be dearer on those days, but what followed was wilder too. This backtest can't say which part was larger, because it holds no option prices.

**The switches cost a part.** The rule switched 232 times. With no cost for the switches, the return would be 7.7% a year in place of 7.3%, and the Sharpe ratio +0.43 by my formula. That is still below equal shares.

By span, the Sharpe ratio over the bills by the same formula:

| Span | The rule | `CBOE-BXMD` | `CBOE-VXTH` | Equal shares |
| --- | --- | --- | --- | --- |
| April 2006 to 2009 | −0.02 | +0.08 | +0.12 | +0.09 |
| 2010 to 2014 | +0.92 | +0.81 | +0.96 | +0.93 |
| 2015 to 2019 | +0.67 | +0.68 | +0.39 | +0.55 |
| 2020 to 2026 | +0.32 | +0.48 | +0.71 | +0.69 |

- **After the source.** After Pástor and Veronesi (2013) was published, the harness gives the rule a Sharpe ratio of +0.72 against +0.83 for equal shares. The mean excess is −0.006% a day. So the `after the source` warning fires. These split figures don't subtract the bill rate.
- **With real vintages only.** From 2014-03-27, by my formula, the rule has +0.48 and equal shares +0.66. So the result doesn't rest on the estimated release times.

**What I expected and what came.** I expected `CBOE-BXMD` on 40% to 55% of days, and it was 64%. A probable reason is that a mean is often above a median when a series has high peaks. I expected about 10 switches a year, and there were 11. I expected a Sharpe ratio within 0.10 of that of equal shares. The gap was 0.11 in the record and 0.13 by my formula.

## What it did without

- **The prices of the options.** The rule needs to know whether a call or a VIX call is dear against the volatility that follows. It reads only a count of news articles.
- **The index as people saw it before 2014.** ALFRED's first vintage is 2014-03-27. The values before then are later revisions, read at an estimated lag. So the run up to 2014 is not a true test in time.
- **Measured costs of the VIX calls.** The repo holds no VIX option chain, so the roll cost and the spread of `CBOE-VXTH` are estimates (`vix-option-quotes` under `wanted`).
- **Live history.** `CBOE-VXTH` launched in 2011, so Cboe back-tested its values of 2008.
- **More crashes.** The sample has two, and they decide most of the gap.

## Literature issues opened

- Issue #4274 asks for a review of Kelly, Pástor and Veronesi (2016), on the price of political uncertainty in options.
- Issue #4275 asks for a review of Baker, Bloom and Davis (2016), the source of the index.

Pástor and Veronesi (2013) has a review in `docs/literature/`. No new source was read: this was an unattended run.
