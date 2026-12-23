# Commodity ETFs or Treasuries, by the growth of futures open interest

Draw `draw-1223230310`: revise `commodity-open-interest-growth`, commodities, quarterly.

## Thesis

**Claim.** Commodities earn more, and Treasuries earn less, after the open interest of commodity futures has grown faster than usual. So a book that holds commodity ETFs while that growth is above its five-year mean, and 7–10 year Treasuries while it is not, earns a higher Sharpe ratio than the five funds in equal shares.

**What failed in the parent.** `commodity-open-interest-growth` held four commodity ETFs while the growth was high, and bills while it was not. Its Sharpe ratio was +0.36 against the benchmark's +0.30, but it was rejected for three reasons: a deflated Sharpe ratio just under 0.95, no significant alpha, and no excess over the benchmark. It was in the market only 44% of the time, so for more than half of the test the signal earned the bill rate. This revision keeps the predictor, its window, its history and the commodity funds unchanged. It changes only what the book holds when the predictor is low.

**Mechanism.** Hong and Yogo read a rise in open interest as news of more economic activity that prices have not yet taken in, because the speculators who would trade on it have limited capital. More activity means higher commodity prices, and also higher inflation and higher interest rates, which lower the price of a bond. When open interest grows slower than usual, the news is of less activity, lower inflation and lower rates, which raise the price of a bond. So the quarters in which the parent sat in bills should be the better quarters for Treasuries. The losers are the bond holders who sell too early in a slowdown, and the commodity holders who stay in it. The main risk is a rise in rates while open interest falls, as when a central bank tightens and hedgers cut their positions at the same time.

**Sources.**

- Hong, H. and Yogo, M. (2012), "What does futures market interest tell us about the macroeconomy and asset prices?", *Journal of Financial Economics* 105(3), 473–490 (#1792). Its commodity sample ends on 31 December 2008, as the parent's write-up states, and it was published in 2012. The parent quotes its result on commodity returns.
- The paper's claim on bonds is from memory: its abstract says that commodity market interest also predicts bond returns and the short rate. This run was unattended and read no web page, so I did not check the wording, the sign or the size. The sign that this rule uses, low interest before high bond returns, follows from the mechanism above.

The backtest is split at 2008-12-31, the source's sample end.

**What was already known.** I read the parent's result before I wrote this, so its commodity leg is not a fresh test: only the Treasury leg is new. I also know that Treasuries did well in 2008, 2011, 2014 and 2019 and badly in 2022. I have not looked at which of those quarters the predictor puts in Treasuries. The family now has two trials, and the deflated Sharpe ratio counts both.

**The dependency graph.** The graph reads only series with a `value` field, so no Commitments of Traders report is in it (`docs/tickers/COT-CL.md`). The rule uses no edge. None of the five funds has a ticker report.

**Rule.** At the start of each quarter:

- Read the open interest, in contracts, of eight futures in the CFTC's legacy report (`cftc-cot`), each report only from its release. Take each one's growth over 52 reports. Average the growths inside metals (GC, SI, HG) and inside grains (ZC, ZW, ZS), and add the two averages to energy (CL) and livestock (LE).
- While that sum is above its mean of the last 260 reports, hold DBA, DBE, DBB and SLV in equal shares. Otherwise hold IEF with the full book.
- `year: 52`, `history: 260` and `three: 3` are the parent's. `one: 1` only names which fund a condition speaks of. No parameter was tuned.
- The benchmark is the five funds in equal shares.

**Expected result.** A net Sharpe ratio above the benchmark's and above the parent's +0.36, with a drawdown no larger than the parent's 32%.

**Refuted if** any of these holds:

- The net Sharpe ratio is not above the benchmark's, or not above the parent's over the same dates.
- IEF's mean excess over bills is no higher in the quarters when the predictor is low than in those when it is high. Then the Treasury leg earns only the usual premium of a bond, and the predictor says nothing about bonds.
- The mean excess over the benchmark after 31 December 2008 is not above 0.
