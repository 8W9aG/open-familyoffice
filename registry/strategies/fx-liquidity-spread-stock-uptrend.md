# The risky G10 currencies against the havens while US stocks are above their level a year ago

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
