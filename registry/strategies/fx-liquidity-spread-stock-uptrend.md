# The risky G10 currencies against the havens while US stocks are above their level a year ago

## In brief

- **Claim:** The Australian and New Zealand dollars beat the yen and the franc, after carry and costs, while US stocks are above their level a year ago.
- **Rule:** Each month, hold AUDUSD, NZDUSD, USDJPY and USDCHF long in equal shares while SPY's close is above its close 252 bars before, else bills.
- **Result:** Return +2.6% a year against bills' +2.3% from 1996 to 2026, with a Sharpe of +0.07 and a drawdown of 27%; rejected.

## The claim

At the start of each month, hold AUDUSD, NZDUSD, USDJPY and USDCHF long in equal shares while SPY's close is above its close 252 daily bars before. Hold three-month Treasury bills otherwise. The book is long the Australian and New Zealand dollars and short the yen and the Swiss franc, with no net US dollar position. Over the whole sample, this earns more than bills after spreads and carry. It also earns a higher Sharpe ratio than the four pairs bought and held, with a smaller largest loss.

## The mechanism

The Australian and New Zealand dollars usually pay a higher short rate than the yen and the franc. Investors borrow the low-rate currencies to hold the high-rate ones, and earn the gap. The gap pays them for a risk: when liquidity dries up, they close the trade together, and the high-rate currencies fall against the low-rate ones. Mancini, Ranaldo and Wrampelmeyer (2013) measure this risk with a liquidity factor. The Australian and New Zealand dollars load on it positively (0.330 and 0.230), and the franc and the yen negatively (−0.200 and −0.382). These are the four currencies of this book.

A long rise of stocks is a time of good liquidity and calm markets, and such states last. So the rule takes the liquidity risk while a crash is less likely, and leaves when stocks have fallen for a year. The payers are importers, central banks and hedgers who hold the yen and the franc for safety, and pay the rate gap for it. The weak point is speed: a crash can come before a year's stock return turns negative.

## The sources

- Mancini, Ranaldo and Wrampelmeyer (2013), "Liquidity in the Foreign Exchange Market: Measurement, Commonality, and Risk Premiums", *The Journal of Finance* 68(5) ([review](../../docs/literature/fx-liquidity.md)). Its data run from January 2007 to December 2009, so the sample end is 2009-12-31. Published: 2013. The paper gives the four currencies and their signs. It does not test a stock trend as a gate, which is this thesis's own step. The review also warns that the paper never estimates the premium.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility" ([review](../../docs/literature/carry-fx-volatility.md)). High-rate currencies lose, and low-rate ones gain, when FX volatility rises unexpectedly. It supports the mechanism and is not the main source.
- This run is unattended, so no other source was searched for.

The four currencies are chosen with the paper's loadings, which come from 2007 to 2009. So the backtest before 2010 holds a choice that no one could have made from this paper then. The span after 2009 is the fair test.

**Related units.** `haven-fx-stock-downtrend` (rejected) holds the yen and the franc long while the same stock return is negative. This rule trades the other state, with the opposite side and two more currencies. That result was known when this thesis was written. `g10-fx-carry-high-vix` and `fx-carry-calm-dollar` (both rejected) gate a carry sort on volatility. `aud-calm-filter` (rejected) holds one risky currency while the VIX is low. `fx-illiquid-minus-liquid` (rejected) ranks currencies on volatility as a stand-in for illiquidity. None of them holds fixed legs with a stock trend as the state, so this is a new family.

## What the dependency graph says

Of the four pairs, only USDCHF has a ticker report ([USDCHF](../../docs/tickers/USDCHF.md), section 4). It says that the latest build has no usable edge into USDCHF. It also says that the pair's daily correlation with SPY is only −0.022, so the franc leg may add little stock risk. The draw suggested no edge. The rule uses none.

## The exact rule

- Tickers: AUDUSD, NZDUSD, USDJPY and USDCHF, each held long. A held pair earns its base short rate less its quote short rate (the tickers' `rates`).
- Rebalance: monthly, on daily bars.
- Signal: `return(series(yahoo-finance.SPY, Close), year) > $zero`, with `year: 252` and `zero: 0`. SPY is read only as a signal, and is not held.
- While the signal holds, hold the four pairs at a quarter each. Otherwise hold bills.
- Benchmark: the four pairs in equal shares, bought and held (1/N).
- No parameter was tuned. A year is the usual lookback of time-series momentum, and zero is the natural line.

## The result expected, and what refutes it

Expected: the rule holds the book for about three quarters of the time. It should be out for most of late 2008 and early 2009. It should lose in short shocks that start from a rising market, such as August 2015 and early 2020. A net Sharpe ratio over bills of about 0.2 to 0.3 is plausible.

Refuted if any of these is true:

- the net return a year is not above bills'.
- the net Sharpe ratio is not above that of the four pairs bought and held.
- the mean excess over the benchmark after 2009-12-31 (the `after the source` check) is not above zero.

## The test

`uv run python scripts/backtest.py fx-liquidity-spread-stock-uptrend`, on daily bars from 1996-11-04 to 2026-12-23 (7,836 bars), with a monthly rebalance. Each held pair earns its own short-rate gap as carry, and pays its spread and IBKR's FX commission. The figures are net of costs and before UK tax, except the verdict's excess and Sharpe gap over the benchmark, which are after UK tax. The record is `backtests/fx-liquidity-spread-stock-uptrend.json`. It is the only trial.

**The recorded benchmark is wrong.** USDJPY is the only pair with bars before September 2003. When the other pairs list, the harness's buy and hold resets USDJPY to 100% of the book on top of their shares. So it is levered, up to about 1.75 times the book (#4138). It shows +5.5% a year and a Sharpe ratio of +0.34. I ran the harness again in memory with the shares saved at each listing, and committed no record of that run. The table and the text call that benchmark "corrected". The verdict is "rejected" with either one.

**Note, 2026-12-24 (#4138): the record now has the corrected benchmark.** The harness saves the shares at each listing, and a rerun gives buy and hold +189.8%, not +404.9%. That is the benchmark that this text calls "corrected". This rule's own returns and its verdict, rejected, did not change.

## The result

**Rejected.** The deflated Sharpe ratio is 0.66 against the level of 0.95, and it doesn't read the benchmark.

| Span | The rule, a year | Corrected benchmark, a year | Bills, a year | Rule's Sharpe | Corrected benchmark's Sharpe |
| --- | --- | --- | --- | --- | --- |
| 1996-11 to 2026-12, all | +2.6% | +3.6% | +2.3% | +0.07 | +0.20 |
| 1996-11 to 2006-05, not all four pairs listed | +2.2% | +3.9% | +3.6% | −0.11 | +0.08 |
| 2006-05 to 2026-12, all four pairs | +2.8% | +3.5% | +1.7% | +0.25 | +0.30 |
| 2010 to 2026, after the source's sample | +2.0% | +3.0% | +1.6% | +0.12 | +0.29 |

Against the thesis's three tests:

- **A return above bills': passed, by 0.3 points a year.** That is too small to tell from zero.
- **A Sharpe ratio above the four pairs bought and held: failed.** It is +0.07 against +0.34 as recorded, and against +0.20 corrected.
- **A mean excess after 2009-12-31 above zero: failed.** It is −0.019% a bar as recorded, and −0.004% corrected.

So the thesis did not hold. The largest loss was 27%, the same as the corrected benchmark's, because both held USDJPY alone in 1998. From May 2006, with all four pairs, it was 10% against 18%.

**The gate is slow in both directions.** It did its work in 2008: the rule made +1.2% while the corrected benchmark lost 12.9%. But it stayed out for most of 2009, and missed a rebound: +1.4% against +15.9%. The two years nearly cancel. In short shocks it left after the loss and missed the recovery, as in 2015 (−7.1% against −4.0%) and 2020 (−2.5% against +1.7%). Against random entries with the same time in the market, the rule is at the 11th percentile with the corrected benchmark. So the timing did a little worse than chance.

**What the book earned was carry and bills, not timing.** Held all the time since May 2006, the four pairs had a Sharpe ratio of +0.30, which is also too small to tell from zero over 20 years.

## What it had to do without

- **The early years test another book.** USDCHF has bars from 2003-09-18, NZDUSD from 2003-12-02 and AUDUSD from 2006-05-17. Before then the rule held one to three pairs, so it had a net long US dollar position. Only the span from May 2006 tests the thesis's dollar-neutral book. I found this after the test, so that span is a description and not a new trial.
- For USDJPY, a short rate wasn't known yet in 1,074 of its 6,122 held bars, so those bars earn no carry.
- SPY's close, without dividends, stands in for US stocks. The paper's own state is FX liquidity from EBS quotes, which the registry doesn't have. `fx-illiquid-minus-liquid` already records that dataset under `wanted`.

## Literature issues

None opened. Both sources have reviews in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.60% | +2.59% |
| Sharpe ratio, net | +0.075 | +0.074 |
| Maximum drawdown | -26.6% | -26.6% |
| Costs, of capital | 3.5% | 3.8% |
| Deflated Sharpe ratio | 0.659 | 0.657 |

The verdict does not change.
