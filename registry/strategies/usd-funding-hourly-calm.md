# Long the dollar against the yen and the franc while hourly volatility is low

## In brief

- **Claim:** Leaving `USDJPY` and `USDCHF` while their hourly volatility is high keeps the carry and misses part of the jumps.
- **Rule:** Each hour, hold each pair long while its volatility over 120 hours is below that over 6,000 hours, else bills.
- **Result:** Sharpe −0.14 against the held pairs' +0.15 from 2004 to 2026, with a drawdown of 39% against 38%; rejected.

## The claim

The yen and the Swiss franc have low interest rates, so a dollar holder who sells them earns carry. That carry is paid for one risk: the two currencies jump when currency volatility rises. A rule that holds `USDJPY` and `USDCHF` long only while each pair's own hourly volatility is low keeps most of the carry and misses part of the jumps. So its Sharpe ratio after costs is above that of the same two pairs bought and held.

## The mechanism

Menkhoff, Sarno, Schmeling and Schrimpf (2012) find that high-rate currencies earn more because they lose when global currency volatility rises unexpectedly. Low-rate currencies gain then. Traders who borrow in yen and francs must buy them back when their risk limits bind, and their orders push the price further. The rule tries to leave before that unwinding ends. The traders who lose to it are those who hold until a limit forces them out.

The timing part needs one more fact: volatility clusters. A pair whose hours were volatile this week is likely to be volatile next week. The return for that risk must not rise in step, or the exit gives up as much carry as it saves. The paper doesn't test this timing rule. It is this unit's own claim.

**Why hourly.** A week has five daily returns and about 120 hourly ones. So an hourly bar estimates a pair's volatility within a week, where a daily rule needs a month. The rule can leave some hours after a shock, not weeks.

**What came before.** These units used the same idea with slower or other signals, and all were rejected:

- `yen-calm-filter` and its revisions hold `USDJPY` by the level of the VIX, once a day.
- `fx-carry-calm-dollar` and `fx-carry-dollar-vol-rising` hold a sorted carry book by the volatility of the dollar index, once a month.
- `eurusd-carry-calm-fx` holds one pair by its own 21-day volatility, once a month.
- `haven-fx-after-es-shock-hourly` buys the yen and the franc after one bad hour in stock futures.

None reads a currency pair's own hourly volatility. The record of these units makes a rejection likely here too. This unit is not a revision of one of them, so its deflated Sharpe ratio doesn't count their trials. A reader must weigh a pass with that in mind.

## The sources

- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Carry trades and global foreign exchange volatility. *Journal of Finance* 67(2), 681–718 ([review](../../docs/literature/carry-fx-volatility.md)). Its data end in August 2009, and it was published in 2012. So the harness splits the backtest at 2009-08-31.
- The ticker report on `USDCHF` ([report](../../docs/tickers/USDCHF.md), `data_through: 2026-12-22`) was read before this thesis. It says that the price fell 1.99% a year from 2003, that the rate gap averaged about 1.8 points a year, and that the pair did not reliably fall on turbulent days. So the author knew that the franc half of the trade had earned about nothing when held. The rule doesn't come from that report.

## The dependency graph

The `USDCHF` report finds no usable edge into the pair in the latest build. `USDJPY` has no report. The rule reads only each pair's own bars, so it rests on no edge.

## The exact rule

- **Tickers:** `USDJPY` and `USDCHF`, on Dukascopy's hourly mid bars from 2003.
- **Gate:** hold a pair while the standard deviation of its last 120 hourly changes (`short`, about one trading week) is below that of its last 6,000 (`long`, about one year). Both windows were chosen before the test and are not tuned.
- **Side and size:** long only, in equal shares of the pairs held. With one pair held, that pair takes the whole book. With none, the book is in three-month bills.
- **Costs:** each fill pays the bar's own quoted spread or the registry's minimum, whichever is wider, and IBKR's commission. A held pair earns or pays its carry.
- **Benchmark:** the two pairs bought and held in equal shares.

The rule can't avoid a jump that comes from calm, such as the end of the Swiss franc's floor on 2015-01-15. That one bar also raises the long window's volatility for the next year, so the gate is then open almost always.

## The result expected, and what refutes it

Expected: a smaller drawdown than the held pairs, a similar return, and so a slightly higher Sharpe ratio. A pass of the deflated Sharpe ratio at 0.95 is unlikely, because the held pairs earned little.

Refuted if the Sharpe ratio after costs is not above that of the two pairs held. Also refuted if the timing earns nothing: the return in the market is not above that of random entries with the same exposure (the harness's exposure null).

## The result

The test: `scripts/backtest.py usd-funding-hourly-calm`, on hourly bars from 2004-04-19 to 2026-12-25 (141,660 periods). The figures are net of costs and carry, and before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.247 against the level 0.95. The monthly Sharpe ratio is 0.087 below the benchmark's after costs and tax (one-sided p = 0.99).

| Metric | Strategy | The two pairs held |
| --- | --- | --- |
| Total | +13.8% | +86.0% |
| A year | +0.6% | +2.8% |
| Volatility | 7.0% | 8.4% |
| Sharpe ratio over bills | −0.14 | +0.15 |
| Max drawdown | −39.1% | −37.8% |

**The thesis is refuted, on both tests set before the run.** The Sharpe ratio is below that of the held pairs. The harness's exposure null puts the rule at percentile 0, so its hours in the market were no better than random ones.

**Costs explain only part of it.** The rule was in the market 81% of the hours, and its costs came to 33.6% of the starting capital, about 1.5% of it a year. Adding that back gives roughly 2% a year before costs, still below the held pairs' 2.8%. So the timing itself did not help.

**It cut some shocks and missed recoveries.** From September to December 2008 the rule lost 7.1% against 9.2% for the held pairs. From 20 February to the end of March 2020 it lost 0.2% against 2.6%. But in 2013 it lost 0.5% while the held pairs gained 7.7%. In 2022 it was in the market 34% of the hours, and gained 3.6% against 11.0%. The dollar rose in that year while volatility was high. In 2010 and 2011 the pairs fell mostly while the gate was open: the rule lost 16.4% and 9.6%, against 12.0% and 3.4%.

**One expectation was wrong.** The thesis said that the rule couldn't avoid the end of the franc's floor on 2015-01-15. The book held nothing in that hour, when the held pairs lost 7.4%. That is one event, and it doesn't show that the gate foresees jumps.

**After the source.** After 2009-08-31, the harness's split gives a Sharpe ratio of +0.14 against the held pairs' +0.45. The rule was behind before that date too, at +0.05 against +0.17. These ratios are the split's own, and are not comparable with the table's.

## Two runs, one change

The backtest was run twice, and the rule changed between the runs.

1. **The first run had no trading buffer.** While both pairs were held, it reset each to exactly half of the book every hour. Each small trade paid IBKR's minimum commission of USD 2. The book started at USD 100,000 and lost all its capital by 2010-11-16. The verdict was rejected.
2. **The second run is the one recorded.** It adds `buffer: 0.10`: a held share stays while its target differs by at most a tenth of it. `aud-nzd-sydney-session-votes` uses the same value for the same reason. No other value was tried, and the windows did not change.

The buffer was chosen after a result was seen, so this is a second trial. The recorded deflated Sharpe ratio counts one trial, so it is slightly too high. The verdict is rejected in both runs.

## What it had to do without

- **Fresh bars for the last hours.** Dukascopy's server refused the first run's update with a 503 error, so that run read the bars already stored, up to 2026-12-25.
- **A forward-looking volatility.** The gate reads past volatility only. Implied volatility on the two pairs would show the risk that options price. No dataset is listed under `wanted`, because the timing lost before costs and nothing here suggests that a better measure would change that.

## Literature

The paper has a review already ([carry-fx-volatility](../../docs/literature/carry-fx-volatility.md)), so no new literature issue was opened.
