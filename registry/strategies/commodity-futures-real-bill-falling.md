# Commodity futures while the real bill yield falls

Draw `draw-1224220640`: an explore draw for a quarterly strategy in the commodities market. This thesis was committed before any test.

## The claim

Commodity futures earn more than bills while the US real short rate falls, and little or nothing more while it rises. At the start of each quarter, hold eight CME Group commodity futures (`CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`) in equal shares while the real three-month bill yield is below its value a year earlier. The real yield is the bill yield less the last twelve months' CPI inflation. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than the eight futures held all the time.

## The mechanism

- The real short rate is a cost of holding a physical commodity. When it falls, it costs less to keep oil in a tank, grain in a silo or metal in a warehouse, and less to leave oil in the ground. So holders keep more off the market, and the spot price rises.
- A low real rate also makes bills a worse place to keep money. Some investors then buy real assets.
- The real rate falls in two ways: the Fed cuts, or inflation rises faster than the bill yield. The second is a time when the Fed is behind inflation. Units that read only the nominal rate, such as `commodity-futures-restrictive-policy`, can't tell it from a tightening.
- Who loses: producers who sell futures to hedge while the Fed is behind inflation, and investors who hold bills at a real yield that falls.
- Why a trader can still earn it after the fact: rate cycles and inflation both move slowly, so a one-year fall in the real rate often continues for some quarters. This is the weak link. If the price jumps at once when the rate falls, nothing is left. Frankel's overshooting model even says that a price above its long-run level should then fall slowly.
- A second weak point: in a recession, the Fed cuts and the real rate falls while demand for raw materials falls too. The rule can then hold the futures through a crash.

## The sources

- Frankel, J. A. (2006). *The Effect of Monetary Policy on Real Commodity Prices*. NBER Working Paper 12713, December 2006. Issue #3824 asks for its review and gives these details. This run read no outside source, so the paper's text and numbers were not checked, and its sample end is not given. The backtest splits at the publication year, **2006**.
- Gorton and Rouwenhorst (2006), [Facts and Fantasies about Commodity Futures](../../docs/literature/commodity-futures-facts.md): the premium of an equal-weighted index of commodity futures, and its positive correlation with inflation at long horizons.
- Related units here, all with a different signal:
  - `commodity-futures-restrictive-policy` and its family hold the same eight futures while the nominal rate rises. This thesis often takes the other side.
  - `commodities-in-inflation` and its revisions read inflation without the interest rate.
  - `gold-real-yield` and its family read the ten-year real yield, and hold only gold.

I had seen the results of these units before I wrote this rule. I also know the broad history of commodity prices, such as the rise of 2021 to 2022. So the period before today is not fully out of sample for the idea, although the parameters were set with no test.

## What the dependency graph says

The reports on `CL` and `CPIAUCSL` (`docs/tickers/`, section 4) say that the latest build has no usable edge for them. The file `registry/graphs/suggested-edges.json` is empty. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, Yahoo Finance's front months, back-adjusted at each roll by the harness.
- Datasets: `fred` / `DTB3` (daily) and `fred` / `CPIAUCSL` (monthly), each read as known at the time.
- Horizon: `quarterly`.
- Parameters: `days: 252` (daily bill yields, about a year), `year: 12` (monthly CPI values), `percent: 0.01` (turns a CPI growth rate into percentage points).
- Condition: the change of `DTB3` over `days` is below the change over `year` months of twelve-month CPI inflation. That is the same as a real yield below its value a year earlier. There is no threshold.
- Sizing: `weights: equal`, `side: long`. One eighth in each future when the condition holds, else bills.
- Benchmark: the default, the eight futures held long in equal shares.

This is one trial, with the parameters set before any test.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than the benchmark's, and a smaller maximum drawdown. The rule should hold the futures in 2007 to early 2008, 2010 to 2011 and 2021 to early 2022, and hold bills in much of 2005 to 2006, 2013, 2015, 2018 and 2022 to 2023. Yahoo's futures start in about 2000, so there are about 105 quarters and only a few cycles. The deflated Sharpe ratio may fail only because of that.

Refuted if either of these is true:

- The net Sharpe ratio is not above the benchmark's.
- The basket's mean quarterly return in the quarters that the rule holds is not above its mean in the other quarters.
