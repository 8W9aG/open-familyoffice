# Gold as a stock holder's shelter for 15 days after a VIX spike

## The claim

Gold is a safe haven for a stock holder, not a stand-alone holding (Baur and Lucey 2010). So hold `SPY`, and move the whole book into `GLD` for 15 trading days after each day on which the Cboe VIX is more than one standard deviation above its trailing 252-day mean. Over a full sample, this rotation earns a higher Sharpe ratio than `SPY` bought and held, with a smaller drawdown.

## What failed before

The family has three trials, and all three are rejected. Each chose between `GLD` and bills, and each was judged against `GLD` bought and held:

- `gold-vix-safe-haven` held `GLD` only on the days of a VIX z-score above 1. Net Sharpe ratio −0.03 against `GLD`'s +0.49.
- `gold-vix-safe-haven-hold15` held `GLD` for 15 days after each such day. Net Sharpe ratio +0.11 against `GLD`'s +0.49. Its write-up gives the reason: a rule that holds gold a third of the time can't beat holding it all the time while gold drifts up 9.5% a year. It named the untested case: "The paper's safe haven is a hedge beside an equity book. A standalone gold-or-bills rule judged against gold held all the time does not test that role."
- `gold-out-after-stock-shock` held `GLD` except in the 15 days after an extreme fall in `SPY`. Net Sharpe ratio +0.16 against `GLD`'s +0.50.

This revision tests the role that the paper gives gold. It keeps `hold15`'s trigger unchanged: the VIX z-score above 1 on at least one of the last 15 values. It changes what the book holds outside those windows, from bills to `SPY`, and the benchmark, from `GLD` to `SPY`. The trigger is a VIX z-score, not a stock-return shock, so that the change from `hold15` is only the role.

## The mechanism

Two effects act in the same direction.

- **Flight to safety.** In equity stress, investors sell stocks and buy gold. Baur and Lucey find that gold's return does not fall with extreme stock falls, so a book that is in gold during stress does not take the fall.
- **Volatility clustering.** A VIX spike is followed by days of high equity volatility, while the expected return of stocks does not rise in proportion (Moreira and Muir 2017). A book that holds less equity risk in those windows gets a better ratio of return to risk.

Who loses to it: the stock holders who sell late in a panic, and the buyers of gold who pay for the safe haven after the window ends.

Against it: Baur and Lucey also find that an investor who buys gold on the day of a shock and holds it loses money over the next 15 days, and stocks often recover quickly after a VIX peak. If so, the rotation gives up the recovery and holds gold while it falls back.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. Its working paper (IIIS Discussion Paper No. 198, December 2006), which `gold-out-after-stock-shock` read, gives the data as daily prices "from November, 30 1995 until November 30, 2005". The sample end used is 2005-11-30, and the publication date used is 2010, the published version's year. #1079 asks for a full review of the published version.
- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *The Journal of Finance* 72(4), 1611–1644. `docs/literature/volatility-managed-portfolios.md` reviews it. It is the reason to expect a gain from leaving stocks in high-volatility windows, not the source of the rule.
- The 252-day window, the threshold of 1 and the 15-day hold are kept from `gold-vix-safe-haven-hold15`, so that only the role changes.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares) and `SPY` (SPDR S&P 500), from Yahoo Finance.
- Datasets: `fred` / `VIXCLS`.
- Horizon: `daily`.
- Parameters: `one: 1`, `window: 252`, `threshold: 1`, `hold: 15`, `zero: 0`.
- Stress: `mean(zscore(series(fred.VIXCLS), window) > $threshold, hold) > $zero`. That is, the VIX z-score was above 1 on at least one of the last 15 VIX values.
- Condition (`when`): hold `GLD` when stress is true, and hold `SPY` when it is false. A ticker is known by its price over `GLD`'s or `SPY`'s being exactly 1, as in `gold-out-after-stock-shock`.
- Signal (`score`): `price`.
- Sizing: `weights: equal`, `side: long`. So the book is 100% in one of the two tickers each day.
- Benchmark: `SPY` bought and held.

## The result expected, and what refutes it

Expected: `GLD` held about a third of the days, as in `hold15`. A net Sharpe ratio above `SPY`'s, and a maximum drawdown well below `SPY`'s 55%, because the book is in gold through most of 2008 and March 2020.

Refuted if the net Sharpe ratio is not above `SPY` buy-and-hold's, if the deflated Sharpe ratio, counted over the family's four trials, fails 0.95, or if the mean excess return over `SPY` after costs and tax is at or below zero. A drawdown no smaller than `SPY`'s would refute the safe-haven part of the claim on its own.
