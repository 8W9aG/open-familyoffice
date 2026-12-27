# The yen and the franc while US stocks are below their level a year ago

## In brief

- **Claim:** The yen and the franc gain against the dollar while US stocks are below their level a year ago, so holding them only then beats bills.
- **Rule:** Each month, hold JPYUSD and CHFUSD in equal shares while SPY's close is below its close 252 bars before, else bills.
- **Result:** Return +2.2% a year against bills' +2.3% from 1996 to 2026, with a Sharpe of +0.01 and a drawdown of 15%; rejected.

## The claim

At the start of each month, hold JPYUSD and CHFUSD (the yen and the Swiss franc, bought with US dollars) in equal shares while SPY's price is below its price 252 daily bars before. Hold three-month Treasury bills otherwise. Over the whole sample, this earns more than bills after spreads and carry, and it earns a higher Sharpe ratio than the two pairs bought and held, with a smaller largest loss.

## The mechanism

The yen and the franc are the two low-rate funding currencies of the G10 for most of the sample. Investors borrow them to hold higher-rate assets. When stocks fall for a long time, losses and margin calls make these investors close the trades, so they buy back the yen and the franc, and the two currencies gain. Menkhoff, Sarno, Schmeling and Schrimpf (2012) find that low-rate currencies gain when global FX volatility rises, and that high-rate currencies lose. A long fall of stocks comes with high volatility, and volatility is persistent, so a fall that has gone on for a year tells that the bad state is likely to go on. The rule holds the funding currencies only in that state. In the other state, which is most of the time, it holds bills and does not pay the negative carry of a long yen or franc position. The investors who hold carry trades through a bear market lose to the rule. Mancini, Ranaldo and Wrampelmeyer (2013) add that low-rate currencies hedge FX liquidity risk, and liquidity is poor in a bear market.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2) ([review](../../docs/literature/carry-fx-volatility.md)). Sample end: August 2009 (2009-08-31). Published: 2012. The paper sorts currencies on their rate and tests a volatility factor. It does not test this rule: the step from its finding to a timing rule on two pairs, with a stock trend as the state, is this thesis's own. The spec's `source` gives `sample_end: 2009-08-31` and `published: 2012`, so the span after August 2009 is out of sample.
- Mancini, Ranaldo and Wrampelmeyer (2013), "Liquidity in the foreign exchange market" ([review](../../docs/literature/fx-liquidity.md)): low-rate currencies hedge FX liquidity risk. It supports the mechanism and is not the main source.
- This run is unattended, so no other source was searched for.
- Related units: `haven-fx-weekly-continuation` (each pair's own five-day trend, weekly, rejected), `fx-havens-fed-holdings-growth` (the Fed's holdings, weekly, rejected), `g10-fx-carry-high-vix` (the carry sort gated on the VIX). None of them reads a stock trend at a monthly horizon, so this is a new family.

## What the dependency graph says

No ticker report covers JPYUSD or CHFUSD. The draw suggested five edges from the build as of 2020-01-01: from USDCHF and FRED's DEXSZUS to CHFUSD, and from DEXJPUS to JPYUSD, each daily at lags of 4 or 5 with a negative sign, which is the same price quoted the other way. It also suggested FRED's US three-month rate to CHFUSD at a lag of two months (tested by `chf-us-rate-easing`), and Altria's stock (MO) to JPYUSD at a lag of two days with a positive sign. None of them is a stock-market trend at a monthly horizon, so the rule uses none of them, and the thesis neither agrees nor disagrees with them.

## The exact rule

- Tickers: JPYUSD and CHFUSD. A held pair earns its base short rate less the US one each day (the tickers' `rates`), so a long yen or franc position pays the carry.
- Rebalance: monthly, on daily bars.
- Signal: `return(series(yahoo-finance.SPY, Close), year) < $zero`, with `year: 252` and `zero: 0`. It reads SPY's close (not adjusted for dividends) on SPY's own bars, as visible at each bar. SPY is read only as a signal and is not held.
- While the signal holds, hold JPYUSD and CHFUSD in equal shares, long. Otherwise hold bills.
- Benchmark: the two pairs in equal shares, bought and held (1/N).
- No parameter was tuned. Twelve months is the usual lookback of time-series momentum, and zero is the natural bar.

## The result expected, and what refutes it

Expected: the rule holds the pairs in 2001 to 2003, 2008 to 2009, short spells in 2011, 2015 to 2016 and 2018 to 2019, 2020 and 2022. It should gain in 2008, when the yen rose by about a fifth against the dollar. It may lose in 2022, when the Fed raised its rate fast and the yen fell while stocks fell, and in the spells where the stock fall ended soon after the signal turned on. The book is in bills for about four fifths of the time, so its volatility is low.

Refuted if the net return a year is not above bills', or if the net Sharpe ratio is not above that of the two pairs bought and held. Also refuted if the mean excess over the benchmark after 2009-08-31 (the `after the source` check) is not above zero.

## The test

`uv run python scripts/backtest.py haven-fx-stock-downtrend`, on daily bars from 1996-11-04 to 2026-12-17 (7,829 bars), monthly rebalance. Each held pair earns its own short-rate gap as carry and pays its spread and IBKR's FX commission. The record is `backtests/haven-fx-stock-downtrend.json`.

The first run held nothing: its spec named SPY in the rule but not under `datasets`, so the rule never saw SPY's series, never had a value, and every month held bills. The harness gave no error. The spec now lists `{dataset: yahoo-finance, symbol: SPY}`, as `gold-dollar-trend-12m` does for its dollar index. The rule and its parameters did not change. The empty run counts as a trial too.

## The result

**Rejected.** The net return was +2.2% a year against bills' +2.3%, with a Sharpe ratio of +0.01 and a largest loss of 15%. The two pairs bought and held in equal shares returned +1.0% a year, with a Sharpe of −0.08 and a largest loss of 41%. So the rule beat the pairs bought and held, but only because it held bills four fifths of the time: it was in the pairs on 22% of the bars, and in those bars its mean return was about zero (in-market Sharpe +0.001, PSR 0.51). The exposure null test puts it at the 60th percentile of random entries with the same time in the market (p = 0.40). The deflated Sharpe ratio is 0.51 against the level of 0.95.

The thesis did not hold. Its first test, a return above bills', fails. Its second, a Sharpe above the pairs bought and held, passes, but a rule that holds bills most of the time passes it whatever its signal. The year-by-year returns show why the signal does not work:

| Year | Bars held | The rule | The two pairs bought and held |
| --- | --- | --- | --- |
| 2001 | 261 | −10.0% | −10.0% |
| 2002 | 239 | +6.3% | +11.7% |
| 2003 | 153 | −1.0% | +12.2% |
| 2008 | 235 | +11.1% | +16.0% |
| 2009 | 218 | +1.1% | −0.7% |
| 2016 | 110 | +7.1% | +0.4% |
| 2022 | 174 | +1.8% | −7.4% |

The yen and the franc fell in 2001 while stocks fell, so the first year of the 2001 to 2003 bear market lost 10%. The rule then left in 2003, the year in which the two currencies gained the most, because SPY had turned up. A trailing year of stock returns comes late: the funding currencies gain at the start of a crisis, as in 2008, and the rule enters after it.

**After the source.** Split at the paper's sample end, 2009-08-31: before it, the rule's Sharpe was +0.50 against the benchmark's +0.42, with a mean excess over the benchmark of −0.006% a bar. After it, the Sharpe was +0.52 against −0.09, with a mean excess of +0.010% a bar. These Sharpe ratios are the record's split figures, on the raw returns, not on the excess over bills. So the edge over the benchmark is after the source date only, and it comes from holding bills while the pairs fell from 2012 to 2015 and in 2022, not from the signal.

## What it had to do without

- SPY's close, with no dividends, stands in for a total return of US stocks. It does not change the sign of a year's change much.
- The OECD rates that give the carry are monthly, and for JPYUSD no rate was known yet in 375 of its 1,714 held bars (the record's `FX carry` check), so those bars earn no carry.
- The paper's state is innovations in global FX volatility, which the registry does not compute. The stock trend is a slower proxy.

## Wanted

None. A daily global FX volatility index would test the paper's own state, but the data that makes it (spot rates of many currencies) is mostly free on FRED, so it is a harness task, not a dataset. No `wanted` entry is recorded.

## Literature issues

None opened. Both sources have reviews in `docs/literature/` (`carry-fx-volatility.md`, `fx-liquidity.md`).

## Related units

The `yen-calm-filter` family (`yen-calm-filter`, `yen-stress-exit`, `yen-stress-trend-exit`, all rejected) tests the yen as a haven with the VIX on USDJPY, daily. This unit uses a stock trend, the franc too, and a monthly horizon, so it is a new family. Both families find that a stress signal does not time the haven currencies after carry.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.20% | +2.19% |
| Sharpe ratio, net | +0.005 | +0.004 |
| Maximum drawdown | -15.0% | -15.0% |
| Costs, of capital | 1.3% | 1.5% |
| Deflated Sharpe ratio | 0.512 | 0.510 |

The verdict does not change.
