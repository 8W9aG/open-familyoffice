# Gold as a stock holder's shelter for 15 days after a VIX spike

## In brief

- **Claim:** A stock holder who moves into gold for 15 trading days after each VIX spike beats holding stocks.
- **Rule:** Hold SPY, and hold GLD in its place for 15 trading days after each day when the VIX is more than one standard deviation above its 252-day mean.
- **Result:** Sharpe +0.48 against SPY's +0.51 from 2004 to 2026, with a drawdown of 36% against 52%; rejected.

## The claim

Gold is a safe haven for a stock holder, not a stand-alone holding (Baur and Lucey 2010). So hold `SPY`, and move the whole book into `GLD` for 15 trading days after each day on which the Cboe VIX is more than one standard deviation above its trailing 252-day mean. Over a full sample, this rotation earns a higher Sharpe ratio than `SPY` bought and held, with a smaller drawdown.

## What failed before

The family has three trials, and all three are rejected. Each chose between `GLD` and bills, and each was judged against `GLD` bought and held:

- `gold-vix-safe-haven` held `GLD` only on the days of a VIX z-score above 1. Net Sharpe ratio −0.03 against `GLD`'s +0.50.
- `gold-vix-safe-haven-hold15` held `GLD` for 15 days after each such day. Net Sharpe ratio +0.12 against `GLD`'s +0.50 in its record after this trial's family rerun. Its write-up gives the reason: a rule that holds gold a third of the time can't beat holding it all the time while gold drifts up 9.5% a year. It named the untested case: "The paper's safe haven is a hedge beside an equity book. A standalone gold-or-bills rule judged against gold held all the time does not test that role."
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

## The result

The test: `scripts/backtest.py gold-vix-safe-haven-spy-rotation`, on Yahoo Finance daily `GLD` and `SPY` bars and FRED `VIXCLS` from 2004-11-22 to 2026-12-03 (5,543 periods). Fills pay IBKR US stock costs. The returns are before UK tax. Then `--family` reran the three earlier trials, so that each record counts the family's four trials.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.882 against the level 0.95, over 4 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `SPY` buy-and-hold after costs and tax is −0.000084 a period.

| Metric | This trial, net | Buy and hold (`SPY`) |
| --- | --- | --- |
| Total | +518.2% | +614.8% |
| A year | +8.6% | +9.3% |
| Volatility | 16.4% | 16.8% |
| Sharpe ratio | +0.48 | +0.51 |
| Sortino ratio | +0.66 | +0.71 |
| Max drawdown | −35.8% | −52.3% |

The book is always fully invested, and holds `GLD` on about a third of the days, the share that `hold15`'s 33.8% exposure gives under the same trigger. Turnover is 3.7% a rebalance. Costs take 7% of the Sharpe ratio before costs. The beta to `SPY` is 0.40. Against the Fama–French five factors and momentum, the alpha is +4.5% a year with a standard error of 3.1%, so it is not significant.

**In the crises.** From the peak of 2007-10-09 to the trough of 2009-03-09, the rotation lost 2.2% while `SPY` lost 51.9%. From 2020-02-19 to 2020-03-23 it lost 3.1% against 29.3%. In 2022 it gave no shelter: −17.0% against −16.2%, because the VIX rose slowly in that year, and gold fell too.

**After the source.** Over the 5,284 periods after 2005-11-30, Baur and Lucey's sample end, the Sharpe ratio was +0.61 against `SPY`'s +0.61, and the mean excess was −0.001% a period. The 259 periods before it are too few to judge. The edge was absent after the source's date.

**The thesis did not hold.** Its safe-haven part held: the drawdown was a third smaller than `SPY`'s, and gold sheltered the book through 2008 and March 2020. But each refutation of the full claim holds: the net Sharpe ratio, +0.48, is below `SPY`'s +0.51, the deflated Sharpe ratio fails, and the mean excess over `SPY` is below zero. The cost is the one that the thesis named against it: the rule stays in gold for 15 days after each spike, so it misses much of the fast rebound in stocks that follows a VIX peak, and gold's return in those windows does not make up for it. Of the family's four trials, this one is the closest to its benchmark, because here gold replaces stocks only when they are risky, not bills when they are safe.

## What it did without

- **Bills as the shelter.** The test does not show how much of the drawdown cut comes from gold, and how much comes only from leaving `SPY`. A trial in another family, `SPY` or bills on the same trigger, would separate the two.
- **The published paper.** The sample end is the working paper's. #1079 asks for a full review of the published version.
- **A short history.** `GLD` starts in November 2004, so the test has only a year before the source's sample end, and misses the stress of 1987, 1998 and 2001. The `wanted` entry asks for the LBMA gold price.
- **An exit on the rebound.** The 15-day hold is kept from `hold15`, so that only the role changes. A shorter hold may keep less of the rebound loss, but it is a new trial in this family, and the DSR would count it.

## Literature issues opened

None. #1079 covers Baur and Lucey (2010), and `docs/literature/volatility-managed-portfolios.md` covers Moreira and Muir (2017).
