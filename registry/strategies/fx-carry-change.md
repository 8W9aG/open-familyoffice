# Currencies whose rate gap widened over the last quarter, held a quarter

Draw `draw-1203002241`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** A currency whose short rate rose against the other's over the last quarter earns more over the next quarter.
- **Rule:** Each quarter, rank seven dollar pairs by the change in their carry over 63 days. Hold the top two long and the bottom two short.
- **Result:** Sharpe +0.10 against the benchmark's +0.24 from 2004 to 2026, with a drawdown of 14% against 14%; rejected.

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

## The result

The harness says **rejected**. It ran on 2004-01-02 to 2026-12-02, 5,963 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +1.1% | +2.6% | -1.7% |
| Sharpe ratio | -0.07 | +0.22 | -0.37 |
| Worst drawdown | -29.9% | -10.4% | -43.8% |

- **The thesis did not hold.** The net Sharpe ratio is below 0 and below the benchmark's. The deflated Sharpe ratio is 0.82, under the level of 0.95, StepM does not reject zero alpha, and the mean excess over the benchmark is below 0.
- **Costs take 40% of its Sharpe ratio before costs,** over Carver's limit of a third. Its turnover is low, but each quarter's rank changes often, because the monthly rates make many pairs' changes small and close.
- **By era** (return a year, not over bills): +3.3% from 2004 to 2008, -1.1% from 2009 to 2021, when G10 rates sat near zero and their changes were mostly 0, and +5.8% from 2022, when central banks raised rates at different speeds. So the signal works only while rates move. The last span is too short to rest a claim on, and choosing the era after the test would be fitting.
- **It is not the carry level again:** the correlation of its daily returns with `g10-fx-carry`'s is 0.00.
- **The benchmark holds six pairs, not seven:** Yahoo's AUDUSD bars start after the first day, so buy-and-hold leaves AUDUSD out (#1184).
- There is no out-of-sample split, since the main source's dates could not be read.

## What it had to do without

- **The source's text.** SSRN refused the fetch and the Columbia copy timed out. So the lookback of 63 bars and the two-long, two-short sort are this thesis's own choices, not the paper's.
- **Market rates.** The OECD's 3-month interbank rates are monthly averages, published with a lag. So a quarter's change is three monthly steps, and it lags the market. Daily rates or 3-month forward points would show a rate change as the market prices it.
- **More currencies.** Seven pairs give two long and two short slots, so one pair's move decides much of the book.

## Literature

- Issue #1498: Ang and Chen, "Yield Curve Predictors of Foreign Exchange Returns".

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.95% | +1.93% |
| Sharpe ratio, net | +0.052 | +0.048 |
| Maximum drawdown | -24.9% | -25.0% |
| Costs, of capital | 4.6% | 5.2% |
| Deflated Sharpe ratio | 0.598 | 0.592 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.93% | +2.29% |
| Sharpe ratio, net | +0.048 | +0.103 |
| Maximum drawdown | −25.0% | −14.4% |
| Deflated Sharpe ratio | 0.592 | 0.689 |

The verdict does not change.
