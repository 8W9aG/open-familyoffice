# Each G10 dollar pair held on the side whose daily returns skew negative

Draw `draw-1209072909`: an explore draw for a daily strategy in the FX market. This thesis is committed before any test.

## The claim

Each day, hold each of the seven G10 US dollar pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`) on the side whose daily returns over the last year skew negative. A pair whose 252-day skewness is below 0 is held long, and a pair whose skewness is above 0 is held short, so the book always holds the crash-prone side. Weights are inverse to 63-day volatility, at unit gross. Over the sample, the book should earn more than three-month bills after spreads, with carry included.

## The mechanism

A currency that falls in sudden, large steps and rises in small ones has negatively skewed returns. Investors who fear a crash ask a premium to hold it: a long position there sells crash insurance. The best-known case is the carry trade, whose high-rate currencies fall fast when funding dries up ("going up by the stairs and down by the elevator"). The side that holds the negative skew should earn that premium over time, and pay for it in the crashes. Who loses to it: hedgers and risk-averse holders who pay to be on the positively skewed side, such as investors who buy the yen or the franc as a haven.

The rule reads skewness, not the rate differential, so it is not the same trade as `g10-fx-carry`. When skew and carry agree, it repeats carry; when they don't, it tests skew alone.

## The sources

- Brunnermeier, M. K., Nagel, S. and Pedersen, L. H. (2008). Carry trades and currency crashes. *NBER Macroeconomics Annual* 23. NBER working paper w14473. Its page did not answer when fetched for this thesis, so neither its sample end nor its publication day is used here (open issue #1612 will review it).
- Rafferty, B. (2012). Currency returns, skewness and crash risk. SSRN 2022920. Its page refused the fetch (HTTP 403), so its rule and dates are not read here. A literature issue is opened for it.
- The two sources are the motivation only. No dates were read, so the spec has no `source` and no after-source split.
- Fernandez-Perez, Frijns, Fuertes and Miffre (2018) give the same signal for commodities (`commodity-etf-skewness`, issue #2030). Their 252-day window of daily returns is taken here, untuned.

## The exact rule

- Tickers: the seven G10 dollar pairs above, Yahoo daily closes, each earning its OECD three-month carry (#1081).
- Horizon: `daily`.
- Parameters: `zero: 0`, `window: 252`, `vol: 63`.
- Score: `0 − skewness(price, 252)`.
- Sizing: `weights: inverse_volatility` over 63 bars, `side: sign`, gross 1.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: a small positive return over bills, Sharpe about 0.2 to 0.4, with drawdowns in the 2008 carry crash. A Sharpe at or below 0, or a return over bills that the costs of the daily rebalance remove, refutes it.
