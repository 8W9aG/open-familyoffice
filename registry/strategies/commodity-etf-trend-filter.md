# Faber's trend filter on five commodity ETFs, checked daily

Draw `draw-1202031847`: an explore draw for a daily strategy in the commodities market. This thesis was written before any test.

## The claim

A commodity below its 10-month average tends to keep falling, and one above tends to keep rising. So hold each of five commodity ETFs with a fifth of the book while its close is above its 210-day mean, and leave that fifth in bills while it is below. This keeps most of the commodities' return with a much smaller drawdown than holding all five.

## The mechanism

Commodity prices move in long trends, through supply that takes years to respond and through investors who chase them. A falling market's losses come in long spells, and a simple filter is out of the market for most of them. The ones who lose to the rule are those who hold through long falls, and those who sell to it as it re-enters a rise.

## The sources

- Faber, M. T. (2007). A quantitative approach to tactical asset allocation. *The Journal of Wealth Management*, Spring 2007. The volume and pages weren't checked. Working paper SSRN 962461, with updates in 2009 and 2013. Only summaries were read: on five asset classes from 1973, including the GSCI, holding each class only while its monthly close is above its 10-month simple moving average gave equity-like returns with bond-like volatility and drawdown. The rule checks monthly.
- `docs/literature/century-of-trend-following.md` (Hurst, Ooi and Pedersen), on trend following across a century and many markets.

## The exact rule

- Tickers: DBA (agriculture), DBB (base metals), DBE (energy), GLD (gold) and SLV (silver).
- Horizon: daily. Faber checks monthly, so this tests his filter checked each day. It reacts faster but may whipsaw more.
- Signal: hold a ticker while `price > mean(price, window)`, with `window: 210` daily bars, about 10 months.
- Sizing: equal weights capped at `cap: 0.2`, so each held ticker has a fifth of the book and each one out of the market leaves its fifth in bills, as in Faber's allocation.
- Benchmark: the default, 1/N of the five held long.

## The result expected, and what refutes it

Expected: a lower return than 1/N but a higher Sharpe ratio and a much smaller drawdown, as Faber reports.

Refuted if the Sharpe ratio is at or below 1/N's, or the maximum drawdown isn't smaller than 1/N's, or the deflated Sharpe ratio is below the harness's level.
