# Commodity momentum across sixteen futures, held a quarter

A revision of `commodity-momentum` (draw-1209211713), trial 6 of the family `commodity-momentum`.

## What failed before

`commodity-momentum` ranked four futures (CL, GC, HG, SI), held the best one long and the worst one short, and lost 97%. Its write-up names two causes: the cross-section was four futures, two of them precious metals that move together, against the paper's 31. And Yahoo's continuous series jump at each roll (#464). The four later trials in the family dropped the short leg and the ranking: long-only, then six-month risk-adjusted, then time-series momentum, then forecast sizing. All were rejected. No trial has tested the paper's own form, a long-short sort, on a broad cross-section. Sixteen commodity futures are now registered, so that test can be done.

This revision changes only the cross-section and the number held on each side. It keeps the 252-day ranking, the quarterly holding, the equal weights and the long-short book. The roll gaps stay, because no registered dataset gives back-adjusted series or expired contracts (#464, `registry/README.md`).

## The claim

At the start of each quarter, rank sixteen commodity futures on their return over the last 252 daily bars. Hold the top four long and the bottom four short, in equal weights, for the quarter. This book earns a positive return over bills after costs.

## The mechanism

The same as in `commodity-momentum`. Commodities with high past returns tend to be in backwardation, with low inventories, where hedgers pay a premium to sell forward. Those with low past returns tend to be in contango, with high inventories (Gorton and Rouwenhorst, `docs/literature/commodity-futures-facts.md`). Prices also react slowly to news about supply and demand. The losers are hedgers who pay for insurance, and investors who buy laggards or sell winners too early.

A sort on four futures holds one long and one short, so one commodity's news decides each quarter. A sort on sixteen across energy, metals, grains, softs and livestock holds four each side, from several sectors. So the idiosyncratic risk falls, and the premium, if it is there, shows more clearly.

## The sources

- Miffre, J. and Rallis, G. (2007). Momentum strategies in commodity futures markets. *Journal of Banking & Finance* 31(6), 1863–1886. It sorts 31 commodity futures into quintiles on past returns of 1 to 12 months and holds them for 1 to 12 months. It finds 13 profitable momentum strategies. Only its abstract and indexed summaries were read, as for `commodity-momentum`. They don't state the sample end, so none is given here. The backtest splits at its publication, 2007.
- Asness, Moskowitz and Pedersen (2013), `docs/literature/value-momentum-everywhere.md`: momentum earns a premium in commodity futures, as in other asset classes.
- Gorton and Rouwenhorst (2006), `docs/literature/commodity-futures-facts.md`: the link between returns, inventories and the futures premium.

## The exact rule

- Tickers: `CL`, `NG`, `HO` (energy), `GC`, `SI`, `HG`, `PL` (metals), `ZC`, `ZW`, `ZS` (grains), `KC`, `SB`, `CT`, `CC` (softs), `LE`, `HE` (livestock). Yahoo Finance's continuous front-month series.
- Horizon: quarterly. The rule acts at the start of each quarter.
- Score: `return(price, lookback)`, with `lookback: 252`.
- Sizing: long the best 4 and short the worst 4 (`side: long_short`, `top: holdings`, `holdings: 4`), equal weights, gross 1. Four of sixteen is the paper's quintile, rounded up.
- Benchmark: `cash`, the three-month bill rate. A long-short book has no long market exposure, so bills are its fair comparison. 1/N of sixteen futures held long would measure the commodities' direction, which the book doesn't hold.
- `family: commodity-momentum`.

## The result expected, and what refutes it

Expected: a positive mean return over bills after costs, and a Sharpe ratio between 0.1 and 0.4, lower than the paper's because of costs and the roll gaps.

Refuted if the mean return after costs is at or below the bill rate, or the deflated Sharpe ratio is below the harness's level. The family now has six trials, so the deflation is stronger, and a rejection is the likely result even if the return is positive.

The roll gaps put a risk on both sides. NG, HE, LE and the grains have large seasonal gaps between contract months. A 252-day return covers one year, so it crosses each roll of the year once, and the season of a quarter doesn't change a ticker's rank much. But a future that stays in contango or in backwardation has gaps of one sign each year, and the score counts them. And the P&L of each quarter includes the gaps that no one could trade.
