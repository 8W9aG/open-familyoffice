# Hedge stocks with Treasuries while the two move apart, and sell the put while they move together

Draw `draw-1228181818`: a revise draw for a monthly strategy in the options market. It revises `stock-hedge-bonds-or-puts`, as the second trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** While Treasuries stop hedging stocks, it pays to sell a put, not to buy one.
- **Rule:** Each month, hold half `SPY` and half `IEF` while their three-month correlation is below zero, else `CBOE-PUT`.
- **Result:** Sharpe +0.67 against SPY's +0.57 from 2007 to 2026, with a drawdown of 26% against 55%; candidate.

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

## The result

The test: `scripts/backtest.py stock-hedge-bonds-or-sold-puts`, on Cboe's daily index values and Yahoo Finance's daily bars, from 2007-02-02 to 2026-12-24 (5,006 periods). The stored bars of `CBOE-PUT` start on 2007-01-03, because Cboe's file has only 7 rows before then. So the sample is more than three years shorter than the revised unit's. It is the second trial in the family.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over two trials. That tests the return against bills, and most books that hold stocks for 20 years would pass it. The check against the benchmark fails: after costs and tax, the monthly Sharpe ratio over the bills is 0.047 below `SPY`'s (one-sided p 0.84).

The table is net of costs and before UK tax, on the same days. The first two rows are the harness's record. The revised unit's row is its own record, cut to these days. The others are the fixed books that the thesis names, plus the bought put, in the harness's simulator with the same costs. They trade back to their weights each month.

| Book | A year | Volatility | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| This rule | +7.2% | 9.2% | +0.674 | −26.2% |
| `SPY` | +10.2% | 19.6% | +0.571 | −55.4% |
| Half `SPY`, half `IEF` | +6.9% | 9.1% | +0.640 | −26.2% |
| `CBOE-PUT` | +6.8% | 13.8% | +0.515 | −37.2% |
| The revised unit | +6.8% | 8.7% | +0.651 | −26.2% |
| Half `SPY`, half bills | +6.2% | 9.6% | +0.565 | −31.3% |
| Half `CBOE-PPUT`, half bills | +4.8% | 6.9% | +0.511 | −22.1% |

**Did the thesis hold? No.** One of its five refutations came true, by a hair. It is the one that tests whether the put's premium paid for its risk:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above `SPY`'s | Yes, +0.674 against +0.571 |
| Above half `SPY` and half `IEF` | Yes, +0.674 against +0.640 |
| Above `CBOE-PUT` held all the time | Yes, +0.674 against +0.515 |
| Above the revised unit, on the same days | Yes, +0.674 against +0.651 |
| On the put days, `CBOE-PUT` above half `SPY` and half bills | **No**, +0.660 against +0.663 |

**No gap is clear of zero.** The intervals are at 95%, from a circular block bootstrap with blocks of 21 days, on Sharpe ratios with no adjustment for autocorrelation:

| Gap in Sharpe ratio to | Interval |
| --- | --- |
| `SPY` | −0.05 to +0.28 |
| Half `SPY`, half `IEF` | −0.09 to +0.15 |
| `CBOE-PUT` | −0.05 to +0.42 |
| The revised unit | −0.11 to +0.13 |

So the four tests that passed are weak evidence too, and the revision isn't shown to be better than the unit it revises.

**The put days.** The rule sold the put on 1,048 days, 21% of the sample, in 12 spells over 50 months. On those days joined end to end:

| Book on the put days | A year | Volatility | Sharpe ratio | Max drawdown |
| --- | --- | --- | --- | --- |
| `CBOE-PUT` | +9.1% | 9.1% | +0.660 | −10.3% |
| Half `SPY`, half `IEF` | +7.2% | 8.7% | +0.457 | −12.8% |
| Half `SPY`, half bills | +8.2% | 7.5% | +0.663 | −8.5% |
| Half `CBOE-PPUT`, half bills | +6.4% | 6.2% | +0.495 | −6.4% |

- **Leaving bonds helped, and the option added nothing.** Half `SPY` with plain bills did as well for its risk as the sold put did. The sold put earned a mean of 0.06 percentage points a month more than that book, with a standard error of 0.16.
- **Selling did better than buying, but not clearly.** The mean gap to the bought-put book was +0.21 percentage points a month, with a standard error of 0.21.
- **The conjecture on demand has no support here.** If investors paid more for puts when bonds stop hedging, the seller's gain over half `SPY` should show it. It doesn't.

**The faster signal was still late in 2022.** It was positive from March to August 2021, went back to bonds, and turned again only in July 2022. The rule lost 15.2% in 2022, the revised unit 17.7%, and the fixed `SPY` and `IEF` book 16.5%. So three months in place of a year saved a little, and most of the fall came first.

**No crash came in a put spell.** The rule held bonds through the whole fall of 2007 to 2009 and through the Covid crash. `CBOE-PUT` lost 35.0% in the first and 28.9% in the second. So the main risk of a sold put, a crash while bonds don't hedge, isn't in this sample. The Sharpe ratio on the put days is flattered by that.

**After the source.** By the harness's split at the end of 2014, which does not subtract the bills, the Sharpe ratio after it was +0.95 against `SPY`'s +0.87. The mean excess was −0.023% a period, so the harness warns that the edge was absent. That span holds 923 of the 1,048 put days, so it is nearly the whole test of the switch.

**What I expected and what came.** The time with the put sold (21%) was in the 20% to 35% that I expected, in more and shorter spells. The volatility and the failed excess check were as expected.

## What it did without

- **A crash with a positive correlation.** The 1990s would add more positive spells, but only with both `wanted` entries: older values of the PutWrite index, and Treasury returns from before `IEF`.
- **The years before 2007.** The positive spells of 2005 and 2006 are in the revised unit's sample, and not in this one.
- **A separate test of each change.** The put's side and the window changed together. The table of put days compares the books on one signal, but no run tests the new window with the old put. That would be another trial.
- **Costs by year.** The roll cost of `CBOE-PUT` is a mean of 2008 to 2026, so it is too low for a crisis.

## Literature issues opened

None. Each source has a review in `docs/literature/`. No new source was read: this was an unattended run.
