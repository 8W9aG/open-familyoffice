# Commodity futures while the labour market is tight

Draw `draw-1224170521`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-while-unemployment-falls`, as trial 3 of its family. This thesis was committed before any test.

## The claim

Commodity futures earn more than bills while the US labour market is tight, and not while it is only getting better. At the start of each quarter, hold eight commodity futures in equal shares while the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then) is at or below its mean over the last ten years. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than the eight futures held long in equal shares.

## What failed in the parent, and what this changes

The parent held five commodity ETFs while unemployment was at or below its value a year earlier. Its verdict was **rejected**: Sharpe -0.17 against the five funds' +0.12 from 2006 to 2026. Trial 2, `commodities-unless-unemployment-jumps`, was also rejected: Sharpe +0.21 against +0.12, with all of its gain from one exit in 2008. This trial changes two things.

- **The signal is a level, not a change.** The parent bought from late 2010, when unemployment was falling but still very high. It then held bills from October 2023, when unemployment was rising but still low. In both cases the change and the level disagreed, and the change was wrong. A fall from a high level says that idle capacity is being used up. It does not say that capacity is short.
- **The sample is longer.** The DB funds start in 2007, so the first two trials saw two recessions. Yahoo's futures start in 2000. They add the recession of 2001 and the rise in commodity prices from 2002 to 2007. The parent asked for this under `wanted`.

**This revision carries hindsight.** I chose the level after I read the parent's table of spans, so I know that it avoids part of the fall after 2010 and holds the funds from 2023. I also expect it to hold bills for much of 2002 to 2005 and from mid-2020 to 2021, when commodities rose. The years 2000 to 2006 are new to the family. The family's deflated Sharpe ratio counts three trials.

## The mechanism

- The theory of storage says that the premium on a commodity future depends on stocks in a way that is not linear. When stocks are low, a holder of the physical good values it highly, and futures earn more. When stocks are ample, a further change in demand matters little (`docs/literature/commodity-futures-fundamentals.md`).
- A tight labour market comes late in an expansion, after demand has been high for years. Stocks should then be low. Early in an expansion, unemployment falls but stocks and idle capacity are still large.
- Who loses: producers who sell futures to hedge when stocks are low, and so pay for insurance when it is dear.
- The weak points are known. US unemployment is a gauge of US demand only, and it says nothing about supply. Prices also recover before the labour market is tight, so the rule misses the first part of each recovery. In 2014, unemployment was near its ten-year mean, because that mean held the recession. So the rule can hold the futures through the fall in oil that year.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013). *The Fundamentals of Commodity Futures Returns*. Review of Finance 17(1) (`docs/literature/commodity-futures-fundamentals.md`). It was published in **January 2013**. The page gives no sample end, so this thesis gives none. The backtest splits at the publication. The page read the abstract and a summary, not the full paper. The paper links premiums to stocks. The link from unemployment to stocks is this thesis's own.
- `commodities-while-unemployment-falls` and `commodities-unless-unemployment-jumps` are the first two trials of the family.

## What the dependency graph says

`docs/tickers/CL.md` and `docs/tickers/ZC.md` say that the latest build has no usable edge for either. The other six futures have no report. This thesis uses no edge from the graph.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, from Yahoo Finance. They are the eight futures of `commodity-futures-restrictive-policy`, taken as they are.
- Dataset: `fred` / `UNRATE`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `smooth: 3` and `decade: 120` (monthly values), and `zero: 0`. None is tuned.
- Condition: `difference(mean(series(fred.UNRATE), smooth), mean(series(fred.UNRATE), decade)) <= $zero`.
- Sizing: `weights: equal`, `side: long`, an eighth each when the condition holds, else bills.
- Benchmark: the default, the eight futures held long in equal shares.

## The result expected, and what refutes it

Expected: the rule holds the futures for about half to two thirds of the time. Its Sharpe ratio is above the benchmark's, and its maximum drawdown is smaller, because it holds bills from 2008 to about 2013. The deflated Sharpe ratio will probably fail, because there are only about four spells of a tight labour market in the sample.

Refuted if either of these is true:

1. The net Sharpe ratio is not above that of the eight futures.
2. The eight futures' mean quarterly return is not higher in the quarters held than in the other quarters.
