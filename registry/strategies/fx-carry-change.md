# Currencies whose rate gap widened over the last quarter, held a quarter

Draw `draw-1203002241`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

A currency whose short rate rose against the other currency's over the last quarter earns more over the next quarter. This is a different signal from the level of the rate gap that `g10-fx-carry` ranks on. At the start of each quarter, rank the seven dollar pairs with known rates (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY) by the change in their carry over the last 63 daily bars. Hold the two pairs whose carry rose the most long and the two whose carry fell the most short. The net Sharpe ratio is above 0 and above the benchmark's.

## The mechanism

A central bank raises rates over several quarters, not in one step, and the market prices the full path slowly. So a rate gap that has started to widen tends to keep widening, and the currency gains from the rising carry and from the next moves of the path that the market did not price yet. Those who lose are investors who anchor on the current rate gap, and hedgers and official holders who don't trade on rates. A rise in the rate gap can also come from a stressed currency, where a central bank defends its exchange rate with higher rates. Then the signal holds the falling currency.

## The sources

- Ang and Chen, "Yield Curve Predictors of Foreign Exchange Returns", a working paper (SSRN 1542822). Per the search snippets that could be read, changes in interest rates and in term spreads predict excess currency returns, for up to 12 months. **Its text could not be read here.** SSRN refused the fetch, and the Columbia copy timed out. So this thesis does not take its rule, its sample end or its publication date from it, and the spec has no `source`.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" (`docs/literature/carry.md`): the level of carry predicts currency returns.
- `g10-fx-carry`: the carry level on the same seven pairs, quarterly.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates (#1081) and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Score: `difference(carry, lag(carry, quarter))` with `quarter: 63`, the change in each pair's base rate less its quote rate, as known at each bar, over about one quarter of daily bars.
- Sizing: `side: long_short`, `top: 2`, equal weights.
- Benchmark: the default buy-and-hold.
- No source split: the main source's dates could not be read.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above the benchmark's, and a low correlation with the carry level of `g10-fx-carry`. The OECD rates are monthly, and G10 rates moved little from 2009 to 2021. So in those years many pairs' changes are 0 or tied, and the signal is weak.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, or the deflated Sharpe ratio is below the harness's level.
