# Hedge stocks with Treasuries while the two move apart, and sell the put while they move together

Draw `draw-1228181818`: a revise draw for a monthly strategy in the options market. It revises `stock-hedge-bonds-or-puts`, as the second trial in that family. This thesis is committed before any test.

## The claim

Treasuries hedge stocks only while the two move apart. While they move together, don't pay for another hedge: cut the stock exposure and collect the price that others pay for theirs. So hold half in `SPY` and half in `IEF` while their correlation over the last three months is below zero. Otherwise hold `CBOE-PUT`: Treasury bills, with a one-month at-the-money put on the S&P 500 sold each month. This earns a higher net Sharpe ratio than `SPY`, than half `SPY` and half `IEF` held all the time, and than the revised unit.

## What failed in the revised unit

`stock-hedge-bonds-or-puts` held half `CBOE-PPUT`, stocks with a bought put, when the correlation was positive. Its Sharpe ratio was +0.663, against +0.667 for a fixed half `SPY` and half `IEF`. Its write-up gives two causes, and this unit changes one thing for each:

| What failed | What changes |
| --- | --- |
| The put cost more than it saved. On the put days, half `SPY` with half bills had a Sharpe ratio of +0.74, and the put book +0.62 | The put is sold, not bought |
| The signal was about nine months late in 2022, because it read a year of days | The window is three months, the one that the source uses for its daily rolling beta (its Figure 1) |

## The mechanism

- **The seller is paid for a real loss.** The buyer of an index put pays more than it returns on average: the variance risk premium. The seller earns that and takes the loss in a crash.
- **The demand should be larger when bonds don't hedge.** An investor whose Treasuries fall with stocks has one free hedge less. Some of them then buy puts, and a dealer who must hold the other side asks for more. This step is my own conjecture. No page in `docs/literature/` tests it.
- **The stock exposure stays about level.** An at-the-money put has a delta of about one half. So `CBOE-PUT` moves with stocks about as much as half `SPY` does, and the switch replaces only the bond half.
- **Who loses.** The buyers of puts, who accept a mean loss for protection.

Against it: a sold put loses in a fast fall just as the stock half does, so this book has no hedge at all in a crash. A slow fall such as that of 2022 is also bad for it. It keeps each month's loss and caps each month's gain, so it lags in a strong rise. And three months of days give a noisier sign than a year, so the rule trades more.

## The sources

- Campbell, J. Y., Sunderam, A. and Viceira, L. M. (2017). Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds. *Critical Finance Review* 6(2). Its review is `docs/literature/campbell-sunderam-viceira-bonds.md`. It finds that the covariance of Treasuries with stocks changes sign over time. Its sample ends in 2014Q4, and it was published on 2017-09-05. It tests no trading rule and no option.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It finds that realised variance on the S&P 500 is far below the rate that option prices imply. Its sample is January 1996 to February 2003.

**Related units.** `put-write-or-half-stocks` also swaps `CBOE-PUT` with half `SPY`, but by the level of the VIX, and was rejected. `ief-stock-bond-hedge` uses the same sign to hold `IEF` or bills, and was rejected.

**Hindsight.** This revision is chosen after I read the revised unit's result on almost the same days. That result says that the bought put lost to bills in the positive spells, and that the longest one, from October 2022 to May 2025, was a rise in stocks. Both facts favour a sold put. I also know that a faster signal would have left bonds earlier in 2022. So a good result here is weak evidence, and no span is fully out of sample. I haven't computed the return of `CBOE-PUT` in the positive months, nor any result with the three-month window.

## What the dependency graph says

`SPY`, `IEF` and `CBOE-PUT` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold none onto them. The report on `TLT` says that long Treasuries mostly moved against stocks, but not in 2022, which agrees with the thesis. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-PUT`, `SPY` and `IEF`. Benchmark: `SPY` bought and held.
- Rebalance: monthly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: the sign of the correlation of the daily price changes of `SPY` and `IEF` over 63 trading days. As in the revised unit, the rule compares the volatility of `SPY` ÷ `IEF` with that of `SPY` × `IEF`. The first is larger when the correlation is below zero.
- When the correlation is below zero: 50% `SPY` and 50% `IEF`. Otherwise: 100% `CBOE-PUT`, which holds its own bills.
- Parameters: `window: 63`, three months of trading days. `one: 1` tells the tickers apart in the grammar. This draw will try no other value.
- Costs: the registry's spread and roll cost of the index, and each fund's spread and fee.

## The result expected, and what refutes it

Expected: the put is sold in 20% to 35% of the months, in more and shorter spells than before. Volatility is about half of `SPY`'s, so the check on the mean excess return over `SPY` should fail even if the thesis holds.

The comparisons use fixed books with the same costs, on the same days, rebalanced monthly. The thesis is refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- It is at or below that of 50% `SPY` and 50% `IEF`.
- It is at or below that of `CBOE-PUT` held all the time.
- It is at or below that of the revised unit, `stock-hedge-bonds-or-puts`, on the days that both have.
- On the days with the put sold, `CBOE-PUT` has a Sharpe ratio at or below that of 50% `SPY` and 50% bills. Then the premium paid nothing for the risk.
