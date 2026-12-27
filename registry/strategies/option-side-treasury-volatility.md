# Buy puts while stock options are cheap against Treasury volatility, sell calls while they are dear

Draw `draw-1227140452`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A put on the S&P 500 is worth its price while stock options are cheap against Treasury volatility, and a sold call pays while they are dear.
- **Rule:** Each month, hold `CBOE-PPUT` while the VIX over `IEF`'s 21-day volatility is at or below its one-year median, else `CBOE-BXMD`.
- **Result:** Sharpe +0.46 against +0.57 for the two in equal shares from 2003 to 2026, with a drawdown of 50% against 44%; candidate.

## The claim

Always hold the S&P 500 with one option trade beside it, and let the Treasury market say whether options are cheap. At the start of each month, divide the VIX by the volatility of `IEF` (7-10 year Treasuries) over the last 21 trading days. While that ratio is at or below its median of the last 252 days, stock options are cheap against the bond market's risk: hold `CBOE-PPUT`, which buys a one-month 95% put each month. Otherwise they are dear: hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **Stocks and Treasuries share causes of risk.** News on growth, inflation, the central bank and funding moves both. A Treasury market that moves a lot says that this news is uncertain.
- **The two markets may not price it at the same time.** The VIX comes mostly from the recent moves of stocks. If traders of index options look first at stocks, a rise in bond volatility can reach option prices late. Then a put is sold too cheaply.
- **When the VIX is high against bond volatility,** the fear belongs to stocks alone, and buyers of protection may have paid too much. Then the seller of an option keeps the premium for variance.
- **Who is on the other side.** In the first state, it is the seller of index puts who sets the price from calm stocks. In the second, it is the investor who pays for options after a fall in stocks.

Against it:

- **Bond volatility can be about bonds.** In 2013 and in 2022 to 2023, Treasuries moved on the central bank's policy. A put bought for that reason can expire with no value.
- **The ratio falls also when stocks are calm.** A low VIX in a steady rise makes the ratio low. The put is then cheap in price, and still dear against what follows.
- **The ratio is highest after a crash in stocks,** when a sold call caps the rebound.
- **The bought put loses on average.** Over long samples `CBOE-PPUT` returned less than `CBOE-BXMD`, so the signal must be good to pay for the months in puts.
- **Neighbours failed.** The registry has rules that choose the side of this option trade by the variance premium, by credit spreads, by jobless claims and by the trend. In none did the bought put pay in the state that called for it.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. Reviewed in `docs/literature/variance-risk-premiums.md`. It reports that sellers of S&P 500 variance earned a premium on average. It does not look at bonds.
- **Israelov, R. and Nielsen, L. N. (2015).** Covered Calls Uncovered. Reviewed in `docs/literature/covered-calls-uncovered.md`. It splits a covered call into stocks, short volatility and a timing part that earns nothing.

Neither states this rule, and I know of no reviewed source here that does. The link from Treasury volatility to option prices is this draw's own hypothesis. So the spec has no `source`, and the backtest has no split at a source's date.

**Hindsight.** I know that stocks fell in 2007 to 2009, 2011, 2018, early 2020 and 2022, and that bond volatility was high in 2008, in March 2020 and in 2022 to 2023. I have read the summaries of all the registry's units on Cboe indices, and the full write-ups of `option-side-credit-spread` and `buy-puts-only-in-confirmed-downtrend`. The first says that what failed was the price of the put, which is why this rule reads a price. I have computed no value of this signal and no return on this rule.

## What the dependency graph says

`CBOE-BXMD`, `CBOE-PPUT` and `IEF` have no report in `docs/tickers/`. The draw suggests no edge. The thesis uses none.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`. Read without trading: `IEF`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: monthly, on daily bars.
- Signal: FRED's `VIXCLS` divided by the standard deviation of `IEF`'s last 21 daily returns. The two are in different units, which doesn't matter: the ratio is compared only with its own past.
- Condition: the ratio at or below its median of the last 252 trading days. When it is true, all in `CBOE-PPUT`. Otherwise, all in `CBOE-BXMD`.
- Parameters: `month: 21`, because each option lives for about one month. `year: 252`, one year, so that a slow change in either market's level drops out. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Costs: the registry's roll cost and spread of each index.
- Sample: from the second half of 2003, one year after `IEF` starts.

## The result expected, and what refutes it

Expected: `CBOE-PPUT` in 40% to 60% of months, and about 4 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-PPUT` alone.
- In the months that the rule holds `CBOE-PPUT`, that index returned no more than `CBOE-BXMD` on average.
- In the months that the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-PPUT` on average.

## The test

`uv run python scripts/backtest.py option-side-treasury-volatility`, on 2026-12-27 UTC. It ran on daily values from 2003-09-03 to 2026-12-24 (5,863 periods), with a monthly rebalance. It charges each index's roll and spread. It is one trial, in a family of its own. I changed nothing in the rule after the thesis. I added the `wanted` entries after the result, and ran the spec again so that the record matches the file.

## The result

**Verdict: `candidate`, and the thesis is refuted by all four of its tests.** The label is not a sign of an edge. It rests on the deflated Sharpe ratio, 0.987 against the level 0.95 over one trial. That tests the return against bills, and both indices hold stocks in a long rise. Every check on what the timing adds fails:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over the bills is 0.073 below that of the two in equal shares (one-sided p 0.999).
- **StepM** does not reject a zero alpha at a family-wise error of 10%.
- **Shared pool:** it does not qualify. The rule is at the 14th percentile of random timing with the same exposure (p 0.86).
- **Factors:** its alpha after the Fama–French five factors and momentum is −2.6% a year, with a standard error of 0.8%.
- **Drawdown:** 50.2% is over the cap of 50%. The check passes only because the rule, scaled down to the benchmark's volatility, falls 44.3%.

The first and last columns come from the harness's record. The middle two are Cboe's index values, less the registry's roll cost of 1.1 bp on each third Friday. All returns are net of costs and before UK tax.

| 2003 to 2026 | The rule | `CBOE-BXMD` alone | `CBOE-PPUT` alone | Equal shares |
| --- | --- | --- | --- | --- |
| Total | +402% | +598% | +484% | +549% |
| Return a year | +7.2% | +8.7% | +7.9% | +8.4% |
| Volatility | 16.0% | 16.0% | 13.3% | 13.7% |
| Max drawdown | −50.2% | −47.1% | −42.1% | −44.3% |
| Sharpe ratio over the bills, my computation | +0.40 | +0.49 | +0.50 | +0.52 |

The last row uses one formula for all four columns, the mean over the standard deviation of daily returns over bills, times √252. The record's own figures are +0.46 for the rule and +0.57 for equal shares. The rule is worse than each of its parts on the return, the drawdown and the Sharpe ratio.

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of equal shares | **No**, by −0.12 (95% interval −0.23 to 0.00) |
| Sharpe ratio above that of the better index alone | **No**, by −0.10 to `CBOE-PPUT` (−0.32 to +0.14) |
| `CBOE-PPUT` returned more while the rule held it | **No**, 1.0 bp a day less, over 2,913 days (−2.1 to +0.1) |
| `CBOE-BXMD` returned more while the rule held it | **No**, 0.1 bp a day less, over 2,950 days (−2.6 to +2.1) |

The intervals come from a circular block bootstrap of the paired daily returns, in blocks of 63 days, with 4,000 draws. They are not adjusted for the number of comparisons, and all four contain 0 or touch it. So the record says that the signal did not help. It doesn't prove that the opposite rule would.

**The ratio found calm stocks, not cheap puts.** `CBOE-BXMD` had a volatility of 12.3% on the days that the rule held the put, and 18.9% on the days that it held the sold call. The ratio's numerator and denominator both did what they should: in the months in puts, the VIX averaged 18.1 against 19.9, and `IEF`'s volatility 7.2% against 5.3%. But a turbulent Treasury market did not lead to a fall in stocks. The put was bought mostly in quiet months, when it expired with no value. The thesis named this risk before the test.

**The rule sold calls into each crash.** Stock fear rises faster than bond volatility, so the ratio jumps in a crash and calls options dear:

| Span | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Share of days marked for puts |
| --- | --- | --- | --- | --- |
| 2 September to 20 November 2008 | −38.1% | −38.1% | −16.5% | 0% |
| 20 February to 23 March 2020 | −32.3% | −32.3% | −11.8% | 0% |
| January to September 2022 | −17.5% | −21.6% | −20.9% | 78% |
| March to December 2009, a rebound | +46.4% | +54.8% | +31.6% | 60% |

- **October and November 2008, and March 2020,** were the three months in which the put gained most on the sold call, by 13 to 16 points each. The rule held the sold call in all three.
- **2022** is the case that the thesis describes: bond volatility rose first, and the rule lost about 4 points less than either index. It is one case.

By span, the Sharpe ratio over the bills by the same formula:

| Span | The rule | `CBOE-BXMD` | `CBOE-PPUT` | Equal shares |
| --- | --- | --- | --- | --- |
| September 2003 to September 2007 | +0.63 | +0.83 | +0.50 | +0.67 |
| October 2007 to February 2009 | −1.17 | −1.03 | −1.49 | −1.32 |
| 2010 to 2019 | +0.71 | +0.75 | +0.81 | +0.81 |
| 2020 to 2026 | +0.42 | +0.48 | +0.61 | +0.58 |

I chose the spans in these two tables after I saw the result.

**The switches are not the cause.** The rule switched 112 times, 4.8 a year. With no cost for them, the return would be about 7.4% a year in place of 7.2%, still below each index.

**What I expected and what came.** I expected the put in 40% to 60% of months, and it was 139 of 280. I expected about 4 switches a year, and there were 4.8. I expected a Sharpe ratio within 0.10 of that of equal shares, and it was 0.11 below. I expected no check on the excess to pass, and none did.

**What this says for the next trial.** With credit spreads, jobless claims, the variance premium and the trend, this is one more signal that did not find when a bought put pays. A rule with the sides reversed would hold the put in 2008 and 2020, but I know that now. It would be fitted to those months, and it would need evidence from another market to be worth a trial.

## What it did without

- **The bond market's option prices.** The rule compares the VIX, which looks ahead, with `IEF`'s volatility, which looks back 21 days. The MOVE index would compare two option prices (`move-index` under `wanted`).
- **A fresh `IEF` close.** On the bars of a Cboe index, the harness reads Yahoo's closes one day late (#4289). A copy of the signal that I computed from the raw series, two sessions before each month starts, agrees with the rule's side in 95% of months. With one session, it agrees in 90%. The delay is no look-ahead.
- **The years before 2003.** `IEF` starts in July 2002, so the sample has no 1987, 1998 or 2000 to 2002.
- **The option costs before 2008.** The harness charges one mean roll cost from 2008 to 2026, which is too low in a crisis.

## Literature issues opened

None. Both sources have reviews in `docs/literature/`. No new source was read: this was an unattended run.
