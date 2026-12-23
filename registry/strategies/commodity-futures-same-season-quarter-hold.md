# Commodity futures: rank the seasons once a quarter, and hold the book for the season

Draw `draw-1223220514`: a revise draw for a monthly strategy in the futures market, on `commodity-futures-same-season-net-of-mean`. The family's root is `commodity-futures-same-month`. It has six members, and all six were rejected. This is the seventh trial. This thesis was written before any test.

## What failed in the earlier units

The family's write-ups report these results:

- `commodity-futures-same-month` and `commodity-futures-same-season` ranked eight contracts on one month and then on three months of past years. Costs took 260% and 97% of their Sharpe ratios before costs.
- `commodity-futures-same-season-broad` ranked sixteen contracts, and `commodity-futures-same-season-inverse-vol` held all sixteen at equal risk. Neither beat bills.
- `commodity-futures-same-season-net-of-mean`, the unit that this one revises, took each contract's own five-year mean out of the score. It returned −7.2% a year, with a Sharpe ratio of −0.69. Before costs its Sharpe ratio was about +0.3, the first sign of an edge from the change of signal. Costs took 316% of that.
- `commodity-futures-same-season-own-mean` is its twin, with the same result.

So the signal net of the mean may rank something, and the book trades too much to keep it. One reason is a mismatch. The score ranks a contract on its return over the **next three months** of past years. But the book ranks again after **one month**, and it closes a position when the window has moved on by a third. It pays for a three-month forecast and then holds it for one month.

## The claim

The seasonal score net of the mean forecasts a three-month return. So a book that ranks the sixteen contracts once a quarter, and holds the same names for the three months that the score describes, keeps the edge before costs. It pays much less in costs, and earns more than bills after them.

## The mechanism

The source of the return is the family's. Planting, harvest, the driving season, the heating season and the feedlot cycle fall in the same months each year. Hedgers trade on that calendar and pay the speculators who take the other side. The seasonal hedgers lose to the rule, because they pay for insurance.

The revision is about the holding period. A forecast of a three-month return is earned over three months. The first month's part is no larger than the others' unless the window's best month comes first. So a new rank each month adds trades, and adds information only where the window that moves on by a month has a better forecast. Holding for the whole window gives up that part and saves the trades.

There are reasons to expect little:

- The score's Sharpe ratio before costs was about +0.3 in the base unit, and the family's edge after July 2011 is below zero.
- A quarter's book is older by up to two months when it is held to the end.
- The rolls of the held contracts cost the same whether the names change or not.
- The harness estimates a future's spread from the ranges of its daily bars, which overstates it (#1659). A lower turnover makes the result depend less on that estimate, but does not remove it.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source, as for the earlier units. The family gives its sample end as 2011-07-31 and its publication as 2014, and this unit keeps those dates. The paper was not read for this family, and it is open as #1651.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. Not read. It is open as #1652.

This run is unattended, so no source outside the repo was read. The rule is this family's own, not either paper's.

## What the dependency graph says

The reports in `docs/tickers/` for `CL`, `HO`, `PL`, `ZC`, `SB` and `CC` each say that the latest build has no usable edge for the contract. The other ten contracts have no report. So the thesis uses no edge, and no edge in those reports disagrees with it. The reports also hold month-of-the-year tables that read the full history. This rule does not use them.

## The exact rule

- **Tickers:** the family's sixteen, `CL`, `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT` and `CC`. They are Yahoo Finance's continuous front-month series, on weekday bars.
- **Score:** the base unit's, with no change. It is the sum of the daily returns over the next 63 bars in each of the past five years, less a quarter of the sum of the daily returns over the past 1,260 bars.
- **The one change:** the score is read at the first bar of the calendar quarter, `period_first(score, quarter)` with `quarter: 3`. So the ranks are set on the first tick of January, April, July and October, and they stay the same until the next quarter.
- **Sizing:** `long_short`, top 4, equal weights. The book holds 12.5% long in each of the four highest scores and 12.5% short in each of the four lowest. Its gross exposure is 1.
- **Rebalance:** monthly, the draw's horizon. In the second and third month of a quarter, the names stay and the shares go back to 12.5%.
- **Parameters:** the base unit's, and `quarter: 3`. The value is not tuned: 3 months is the length of the score's own window. One trial, the seventh in the family.
- **Benchmark:** `cash`, because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a turnover about half of the base unit's, a Sharpe ratio before costs near its +0.3, and a Sharpe ratio after costs between −0.4 and +0.1. That is better than the base unit, and probably still a rejection.
- **The claim is refuted** by a mean excess return over bills at or below 0 after costs. It is also refuted by a mean excess at or below 0 after 2011-07-31, the source's sample end (the harness's `after the source` check).
- **The mechanism of the revision is refuted** if the Sharpe ratio before costs is at or below 0. Then the score's forecast does not last for the season that it describes, and the slower book saves costs on nothing.
