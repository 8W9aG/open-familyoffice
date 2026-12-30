# Sell fewer S&P 500 puts while the carry pair is turbulent

Draw `draw-1230230426`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A sold put on the S&P 500 pays less for its risk while the Australian dollar in yen is more volatile than normal.
- **Rule:** Each week, hold `CBOE-PUT` at min(1, m / σ), where σ is the pair's 21-day volatility and m its one-year median, with bills for the rest.
- **Result:** Sharpe +0.73 against CBOE-PUT's +0.55 from 2008 to 2026, with a drawdown of 22% against 37%; candidate.

## The claim

The Australian dollar in yen is the best-known carry pair: a high-rate currency held against a low-rate one. When its volatility is above its own normal level, investors who hold carry are cutting risk. The next weeks are then a bad time to be short puts on the S&P 500. So hold `CBOE-PUT` in full while the pair is calm, and at a smaller share as its volatility goes above normal. This earns a higher net Sharpe ratio than `CBOE-PUT` held.

## The mechanism

- **A sold put and a carry trade share one risk.** Both earn a small, steady premium, and both lose in the same crises. Funds that hold both may cut both when either one loses.
- **Currencies trade all day.** The pair moves in the Asian and European sessions, before New York opens. A shock that starts abroad can show there first.
- **It is a second reading of risk.** The volatility of the S&P 500 and the VIX already set the price of the put. The seller is paid more when they are high. The volatility of a currency pair is not a direct input to that price, so it may hold news that the premium doesn't pay for.
- **Who loses.** The seller who keeps a full position, and takes a premium set by stock volatility alone.

Against it:

- **It may be the same news.** Stock and currency volatility rise together in a crisis. Then this rule is a slow copy of `put-write-variance-managed`, which reads the index's own variance.
- **The premium is often best after a shock.** That unit's write-up found that `CBOE-PUT` earned most in moderate turbulence. A rule that cuts then gives up pay.
- **Currency volatility can be about currencies.** The Bank of Japan moved the yen in 2013, 2016, 2022 and 2024.
- **21 days look back.** The first fall of a crisis comes before the cut.

## The sources

- **Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012).** Carry Trades and Global Foreign Exchange Volatility. *Journal of Finance* 67(2). Reviewed in `docs/literature/carry-fx-volatility.md`. High-rate currencies lose when global currency volatility rises unexpectedly. Its data ends in August 2009, and the registry gives its publication as 2012-04-01. It relates the two in the same month. It does not test options on stocks, or a forecast.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. Reviewed in `docs/literature/volatility-managed-portfolios.md`. A position scaled down when its own variance is high earns more for each unit of risk. This rule borrows the scaling, and takes the volatility from another market.

The step from currency volatility to the sold put is this draw's own hypothesis. No source here states it.

**Hindsight.** I know that stocks fell in 2008, 2011, 2018, early 2020 and 2022, and that this pair fell hard in 2008 and in August 2024. I have read the summaries of all units on Cboe indices, and the result of `put-write-variance-managed`. I have computed no value of this signal, and no return on this rule.

## What the dependency graph says

`CBOE-PUT` and `USDJPY` have no report in `docs/tickers/`. `AUDUSD` has one, and this rule takes nothing from it. The draw suggests no edge. The thesis uses none.

## The exact rule

- Ticker: `CBOE-PUT`. Read without trading: `AUDUSD` and `USDJPY`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: weekly, on daily bars.
- The pair: `AUDUSD` times `USDJPY`.
- Signal: σ, the standard deviation of the pair's last 21 daily returns, and m, the median of σ over the last 252 days.
- Share: min(1, m / σ) in `CBOE-PUT`, and three-month Treasury bills for the rest. The book never levers up.
- Parameters: `month: 21`, the life of one put, and `year: 252`, so that a slow change in the pair's normal level drops out. `one: 1` only builds the product in the grammar. This draw will try no other value.
- Costs: the registry's roll cost and spread of the index.
- Family: its own. It revises no unit. `put-write-variance-managed` is the nearest neighbour, and it is a comparison below.

## The result expected, and what refutes it

Expected: a mean share of 85% to 92%, and below 50% only in 2008 and 2020. I expect a smaller drawdown than `CBOE-PUT`, and a Sharpe ratio within 0.08 of its. I expect the check on the excess over the benchmark to fail, because the book is never above 100%. The label may still be `candidate`, because `CBOE-PUT` itself beat bills.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is no smaller than that of a constant share of `CBOE-PUT` with the rule's volatility.
- The rule is at or below the median of random timing with the same exposure.
- The net Sharpe ratio is at or below that of `put-write-variance-managed` over the days that both cover. Then the currency pair adds nothing to the index's own variance.

## The test

`uv run python scripts/backtest.py put-write-carry-pair-volatility`, on 2026-12-30 UTC. It ran once, on daily bars from 2008-02-05 to 2026-12-29 (4,755 periods), with a weekly rebalance, costs and the monthly roll. It is one trial, in a family of its own. Nothing in the rule changed after the thesis.

I also rebuilt the share from the store's currency closes, apart from the harness. It agrees with the record's share when the closes are two sessions old, and the small gaps left are the drift within a week. So the rule read no later price.

## The result

**Verdict: `candidate`, and none of the thesis's four refutations came true. But most of the gain comes from 2008 and 2009.** The deflated Sharpe ratio is 0.999 against the level 0.95, over one trial. StepM rejects a zero alpha at a family-wise error of 10%. One check keeps it from `paper trade`: the excess after costs and tax. The rule's monthly Sharpe ratio over bills beats the benchmark's by 0.021, with a one-sided p of 0.31.

All returns are net of costs and before UK tax.

| 2008 to 2026 | The rule | `CBOE-PUT` held |
| --- | --- | --- |
| Total | +312.4% | +265.7% |
| Return a year | +7.8% | +7.1% |
| Volatility | 10.4% | 13.9% |
| Sharpe ratio | +0.73 | +0.55 |
| Max drawdown | −21.6% | −37.2% |

The tables below are my own computations from the record's daily returns. Their Sharpe ratios are over bills, times √252, so their level is below the record's. Intervals come from a bootstrap of the paired returns in blocks of 63 days, with 4,000 draws, and are not adjusted for the number of comparisons.

| Refuted if | Result |
| --- | --- |
| Sharpe ratio at or below that of `CBOE-PUT` | **Not refuted.** +0.63 against +0.46, a gap of 0.18 (95% interval 0.00 to 0.36) |
| Drawdown no smaller than a constant share of the same volatility | **Not refuted.** 21.6% against 28.4%, at a constant 74% |
| At or below the median of random timing | **Not refuted.** The 96th percentile (p 0.04), so it qualifies for the shared pool |
| Sharpe ratio at or below `put-write-variance-managed` on common days | **Not refuted, but by almost nothing.** +0.63 against +0.60, a gap of 0.03 (−0.19 to +0.26) |

**Without 2008 and 2009, little is left.** I chose these spans after I saw the result.

| Span | The rule | `CBOE-PUT` | `put-write-variance-managed` |
| --- | --- | --- | --- |
| 2008 to 2009 | +0.77 | +0.12 | +0.58 |
| 2010 to 2015 | +0.81 | +0.74 | +0.52 |
| 2016 to 2019 | +0.43 | +0.55 | +0.46 |
| 2020 to 2026 | +0.57 | +0.47 | +0.76 |
| 2010 to 2026 | +0.62 | +0.56 | +0.60 |

From 2010 the gap to `CBOE-PUT` is about 0.05, with a 95% interval of −0.04 to +0.14. The harness's own split says the same. After the source's sample ended in August 2009, the Sharpe ratio is +0.95 against +0.89, without subtracting bills. The mean excess is then slightly negative, −0.003% a day. So the edge is not confirmed after the source's date.

**What the signal did in each fall:**

| Span | The rule | `CBOE-PUT` | Mean share |
| --- | --- | --- | --- |
| 2 September to 20 November 2008 | −12.0% | −33.2% | 42% |
| 22 July to 3 October 2011 | −10.9% | −14.6% | 70% |
| October to 24 December 2018 | −14.8% | −15.3% | 92% |
| 20 February to 23 March 2020 | −21.6% | −28.9% | 68% |
| 24 March to December 2020, a rebound | +25.2% | +40.4% | 81% |
| 4 January to 12 October 2022 | −9.7% | −13.9% | 80% |
| 19 February to 8 April 2025 | −11.8% | −15.1% | 88% |

- **2008 is the case that the thesis describes.** The pair was turbulent before the worst weeks of October, so the share was already low. It is one case.
- **2020 was too fast.** The rule cut late, and then held less through the rebound.
- **2018 was a fall in stocks alone.** The pair stayed calm, and the rule lost as much as the index.

**A sold put did not pay less in every turbulent state.** The excess of `CBOE-PUT` over bills was −29% a year on the 208 days with a share below 50% (standard error 38%). It was +9% (12%) at a share of 50% to 75%, +4% (6%) from 75% to the cap, and +9% (3%) at the cap. No state's mean is clearly below another's. The volatility did differ, from 34% in the lowest group to 9% at the cap. So the signal predicts risk, and there is no proof that it predicts return.

**The currency pair is not clearly special.** After the result, I put `CBOE-PUT`'s own 21-day volatility in the same formula, with no costs for its trades. From March 2009, the first day that it covers, its Sharpe ratio is +0.87, against +0.80 for this rule and +0.72 for the index. The interval of the gap to this rule contains zero. This control is a look after the test, not a trial of a unit. It says that the index's own volatility does the same work.

**A late signal is a worse signal.** With the record's shares delayed by a further 5, 10 and 21 sessions, and no costs for the trades, the Sharpe ratio falls from +0.64 to +0.59, +0.57 and +0.49. That fits a signal with short-lived news about risk.

**What I expected and what came.** I expected a mean share of 85% to 92%, and it was 90%. I expected a share below 50% only in 2008 and 2020, and that was wrong: it happened in ten of the years, on 68 days in 2008, 29 in 2020 and 5 to 19 in each of the others. I expected a smaller drawdown, and it came. I expected a Sharpe ratio within 0.08 of the index's, and the gap was larger, at 0.18. I expected the check on the excess to fail, and it did.

**What this says for the next trial.** The scaling cut the risk of a sold put, as `put-write-variance-managed` also did. A second market's volatility did not clearly add to the index's own. A revision should show a gain outside 2008 and 2009, or it only fits that crisis again.

## What it had to do without

- **The years before 2008.** Cboe's `PUT` file starts in 2007, and the signal needs a year. So the sample has two large crashes, and no 1998, in which the yen carry trade also broke.
- **Fresh currency prices.** The rule acts on closes that are two sessions old, though currencies trade until the hour of the order.
- **Global currency volatility.** The source averages many currencies. This rule reads one pair.
- **A Friday bar.** Since 2010 Yahoo dates its currency bars from Sunday to Thursday, so a Friday repeats the last close. That lowers σ and m alike, so it nearly cancels in the ratio.
- **A roll cost for each month.** The registry's cost is a mean of 2008 to 2026, so it is too low in a crisis.

## Literature issues opened

None. Both sources have reviews in `docs/literature/`. No new source was read: this was an unattended run.
