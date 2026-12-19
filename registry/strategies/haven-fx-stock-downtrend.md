# The yen and the franc while US stocks are below their level a year ago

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
