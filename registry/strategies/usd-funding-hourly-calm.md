# Long the dollar against the yen and the franc while hourly volatility is low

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
