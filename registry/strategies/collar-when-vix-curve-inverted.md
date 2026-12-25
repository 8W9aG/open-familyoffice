# Buy the put at the cheap end of the VIX curve

Draw `draw-1225101945`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A holder of protected stocks should buy one-month puts while the VIX curve slopes up, and hold a collar while it is inverted.
- **Rule:** Each day, hold `CBOE-PPUT` while the VIX is below the three-month index, and `CBOE-CLL` otherwise.
- **Result:** Sharpe +0.60 against +0.70 for the two in equal shares from 2009 to 2026, with a drawdown of 21% against 20%; candidate.

## The claim

Always hold the S&P 500 with a put 5% below the market. Let the VIX curve choose the life of that put. While the VIX is below Cboe's three-month volatility index, hold `CBOE-PPUT`, which buys a one-month put each month. While the VIX is at or above it, hold `CBOE-CLL`, the 95-110 collar, which buys a three-month put each quarter and sells a one-month 110% call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

Both indices hold the same stocks and a put at 95%. They differ in which month's options they trade.

- **When the curve slopes up,** volatility for this month costs less than volatility for three months. The one-month put is then the cheap one, and `CBOE-PPUT` buys it.
- **When the curve is inverted,** volatility for this month costs more. `CBOE-CLL` owns the three-month put, whose price rises less with the front of the curve, and it is the seller of the one-month option, not its buyer.
- **Who is on the other side.** Investors who want protection at once, after a fall has started, pay the most for the nearest month. In an inverted curve, the collar sells them that month's volatility. The buyer of `CBOE-PPUT` is one of them.

Against it:

- **The options are fixed between rolls.** `CBOE-PPUT` buys once a month and `CBOE-CLL` once a quarter. So on most days the curve describes the price of a new option, not of the one that the index holds.
- **The stock exposure differs too.** The strike of the collar's put can be up to three months old. After a fall that put is in the money and the collar has little exposure. After a rise it is far out of the money. This can matter more than the curve.
- **The call at 110% is worth little.** It is far from the market in a calm month, so the collar earns much only when volatility is high.
- **Rebounds.** The curve inverts after a fall. If stocks rebound at once, the collar's old put holds it back, and its call caps the month at about 10%.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the claim that buyers of S&P 500 volatility pay a premium on average. It covers one 30-day horizon, and leaves the term structure to later work. So it doesn't support the choice between one month and three.
- Simon, D. and Campasano, J. (2014). The VIX Futures Basis. I name it from memory and have not read it for this draw. Issue #4095 asks for its review. It is related work, and not the ground for this rule.

No source that I have read states this rule. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that the curve inverted in August 2011, August 2015, February 2018 and March 2020, and that stocks rebounded fast after March 2020. I have read the write-ups of `put-write-vix-curve` and `sell-calls-uptrend-buy-puts-downtrend`. The first found that the curve predicted the risk of `CBOE-PUT` and not a loss. The second found that `CBOE-PPUT` lost 11.8% from 2020-02-20 to 2020-03-23, and that puts paid in few quarters. No strategy here has held `CBOE-CLL`, and I have computed no return of it.

## What the dependency graph says

`CBOE-CLL` and `CBOE-PPUT` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-CLL` and `CBOE-PPUT`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Condition: FRED's `VIXCLS` below FRED's `VXVCLS`, the three-month index. When it is true, all in `CBOE-PPUT`. Otherwise, all in `CBOE-CLL`.
- Timing: FRED posts both indices late, and the harness reads each only from then. So the signal is about two sessions old at the trade.
- Parameters: `one: 1` tells the two tickers apart in the grammar: a ticker's price over its own price is 1. There is no threshold and no smoothing. This draw will try no other value.
- Costs: the registry's roll cost and spread of each index.
- Sample: from 2009-10-16, when `CBOE-CLL` starts.

**Two doubtful days.** The registry says that `CBOE-CLL` has moves of 3% to 4% on 2015-12-21 and 2019-01-11 that its rule doesn't explain. The write-up will say what the rule held on each, and give the result without those two days.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` on about nine days in ten, and one switch every few weeks. The Sharpe ratio is near that of `CBOE-PPUT` alone, and I expect no check on the excess over the benchmark to pass, because the inverted days are few.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-PPUT` alone and `CBOE-CLL` alone.
- On the days when the rule holds `CBOE-CLL`, that index returned no more than `CBOE-PPUT` on average.
- On the days when the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-CLL` on average.

## The test

`uv run python scripts/backtest.py collar-when-vix-curve-inverted`, on 2026-12-25. It ran on daily values from 2009-10-20 to 2026-12-24 (4,325 periods). It charges each index's roll and spread. It is one trial, in a family of its own.

## The result

**Verdict: `candidate`, and the thesis is refuted.** The label rests on the deflated Sharpe ratio, 0.993 against the level 0.95 over one trial. That check compares the rule with bills, and both indices hold stocks in a long rise. The checks on what the rule adds fail:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.053 below that of the two in equal shares (one-sided p 0.91).
- **StepM** does not reject zero alpha at a family-wise error rate of 10%.
- **Shared pool:** it does not qualify.

The first and last columns are the harness's record. The middle two hold one index throughout, in the harness's own simulator, with the same costs. All returns are net of costs and before UK tax.

| 2009 to 2026 | The rule | `CBOE-PPUT` alone | `CBOE-CLL` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +298.4% | +420.5% | +288.6% | +354.4% |
| Return a year | +8.4% | +10.1% | +8.2% | +9.2% |
| Volatility | 12.2% | 12.6% | 11.2% | 11.6% |
| Max drawdown | −21.3% | −22.2% | −17.7% | −20.1% |
| Sharpe ratio over the bills, my computation | +0.59 | +0.71 | +0.63 | +0.69 |

The last row uses one formula for all four columns, the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.60 for the rule and +0.70 for equal shares.

**Did the thesis hold? No.** Three of its four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, a gap of −0.09 (95% interval −0.18 to −0.01) |
| Sharpe ratio above that of the better index alone | **No**, a gap of −0.11 to `CBOE-PPUT` (−0.21 to −0.02) |
| `CBOE-CLL` returned more on the days that the rule held it | **No**, 5.6 bp a day less, over 340 days |
| `CBOE-PPUT` returned more on the days that the rule held it | Yes, 0.3 bp a day more, over 3,985 days. This is about one standard error |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons.

**The collar lost on the days that were meant for it.** The gap of 5.6 bp a day is 14% a year at that rate, with a standard error of 8%. So the sign is against the thesis, at about 1.8 standard errors.

- **One spell is the largest part.** From 2020-02-27 to 2020-04-28 the curve was inverted. `CBOE-PPUT` gained 9.0% and `CBOE-CLL` 0.7%.
- **The next largest are also spells around a fall.** They are May 2010, August 2011 and December 2018. In each, `CBOE-PPUT` did better by 4 to 5 percentage points.
- **By count it was even.** The collar did better in 59 of the 112 spells. Its gains were small, at most 1.3 points, and its losses were large.

**A probable reason, not tested.** The thesis named it as a risk: the options are fixed between rolls. `CBOE-PPUT` sets a new strike each month, near the fallen market, so it can take part in a rebound. The collar keeps a strike up to three months old, and its call caps the month. This would make the strikes matter more than the price of volatility at the front of the curve. The index values alone can't separate the two.

**The switches cost return, but they don't explain the loss.** The rule switched 224 times, and 90 of the 112 collar spells lasted three days or fewer. With no cost for the switches, the return would be 8.9% a year in place of 8.4%, and the Sharpe ratio +0.63. That is still below equal shares.

By span, the Sharpe ratio over the bills by the same formula:

| Span | The rule | `CBOE-PPUT` | `CBOE-CLL` | Equal shares |
| --- | --- | --- | --- | --- |
| October 2009 to 2014 | +0.68 | +0.90 | +0.66 | +0.81 |
| 2015 to 2019 | +0.63 | +0.68 | +0.80 | +0.75 |
| 2020 to 2026 | +0.54 | +0.61 | +0.53 | +0.59 |

The rule is below equal shares in each span.

**The two doubtful days don't matter to the rule.** On 2015-12-21 and on 2019-01-11 it held `CBOE-PPUT`. `CBOE-CLL` moved −2.7% and +4.1% on them. Without the two days, every Sharpe ratio above changes by less than 0.01.

**What I expected and what came.** The rule held `CBOE-PPUT` on 92% of days, as expected. It switched about once in four weeks, also as expected. I expected a Sharpe ratio near that of `CBOE-PPUT` alone. It was clearly below.

## What it did without

- **The prices of the options.** The curve gives the price of volatility at the money and beyond, over all strikes. The rule needs the price of a 95% put at one month and at three months, and of a 110% call. The skew can make the put dear when the curve says it is cheap.
- **The curve on the day of the trade.** With FRED's posting time, the signal is about two sessions old, and half of the collar spells lasted two days or fewer.
- **A crash before 2020.** `CBOE-CLL` starts in October 2009, so the sample holds no 2008. One spell in 2020 carries much of the result.
- **A roll cost for each month.** `roll_bps` is a mean of 2008 to 2026, so it is too low in a crisis.

## Literature issues opened

None. Carr and Wu (2009) has a review in `docs/literature/`, and #4095 already asks for one of Simon and Campasano (2014). No new source was read: this was an unattended run.
