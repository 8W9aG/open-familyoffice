# The euro follows the asset managers' slow buying in euro futures

Draw `draw-1217014438`: an explore draw for a weekly strategy in the FX market. Its suggested ideas on CADUSD and its graph edges into JPYUSD and CHFUSD are each tested already (`cad-decision-days-gap-trend`, `cad-rate-gap-change`, `cad-out-in-turbulent`, `cad-oil-catch-up`, `jpy-follows-gold-weekly`, `haven-fx-weekly-continuation`, `chf-us-rate-easing`). So this test takes a weekly signal that no strategy reads yet: the asset managers' net position in euro futures, from the CFTC's Traders in Financial Futures report (`cftc-cot` symbol `tff.6E`). This thesis was written before any test, and this run read no web pages (an unattended run, #1528).

## In brief

- **Claim:** A month of asset managers' buying in euro futures predicts a stronger euro against the dollar over the next week.
- **Rule:** Each week, hold EURUSD long when the asset managers' net share of euro-futures open interest rose over four reports, and short when it fell.
- **Result:** Return -2.6% a year against bills' +1.6% from 2010 to 2026, with a Sharpe of -0.50 and a drawdown of 56%; rejected.

## The claim

When asset managers added to their net long position in euro futures over the last four weekly reports, the euro rises against the dollar over the next week. When they cut it, the euro falls. So each week, hold EURUSD long when the asset managers' net share of open interest is higher than four reports before, and short when it is lower. The book earns more than bills, after carry and costs.

## The mechanism

Asset managers are pension funds, insurers, mutual funds and their managers. They hedge or add currency exposure slowly, on committee decisions and on hedge-ratio reviews, and they spread a large change over weeks so as not to move the price. So a change in their position over the last month is often only part of a larger change, and the rest of it is still to come. Order flow in currencies moves the price (the order-flow literature that Evans and Lyons started), and flow that persists should move the price in the same direction over the next week. The ones who lose are the dealers and the short-horizon traders who sell to the slow buyer at a price that hasn't yet moved to where the whole order takes it.

This differs from `eurusd-speculator-extremes` and its weekly revision, which read the legacy report's non-commercials (mostly leveraged funds) at an extreme level of their position. This rule reads a different group, the asset managers, and the change in their position, not its level. So it is a new unit, not a trial of that family.

The risk is the other reading: the asset managers' change is the hedge of a move that is already in the price, so the position follows the price and predicts nothing. The test can't tell the two apart from its sign alone, but a result near zero supports this reading.

## The sources

- The order-flow mechanism comes from Evans and Lyons, "Order flow and exchange rate dynamics", *Journal of Political Economy*, 2002. This run read no page of it, so the thesis gives no sample end or publication date for it, and the spec gives none. A literature issue asks for its review.
- `docs/literature/fx-liquidity.md` (Mancini, Ranaldo and Wrampelmeyer) gives the costs and their rise in a crisis. EUR/USD is the cheapest pair to trade.
- `docs/literature/currency-momentum.md` (Menkhoff, Sarno, Schmeling and Schrimpf 2012) says that price momentum in liquid currencies is close to zero after costs. So a gain here, if any, must come from the flow, not from the price's own trend.
- The CFTC's Traders in Financial Futures report. Its history before July 2010 came out on 3 December 2010, so the rule has no signal before then (`registry/datasets/cftc-cot.yaml`).

## What the dependency graph says

The repo has no research report on EURUSD (`docs/tickers/EURUSD.md` doesn't exist). The build as of 2020-01-01 has four edges into `yahoo-finance/EURUSD=X`: from 6E=F, DX-Y.NYB and fred/DEXUSEU, each a quote of the same rate at another time, and none from a COT series. So the thesis uses no edge of the graph, and it sets no `edges`.

## The exact rule

- Ticker: EURUSD, Yahoo Finance's daily close of the euro in dollars. It earns the euro rate less the dollar rate as carry, and pays its quoted spread and IBKR's FX commission.
- Signal: `cftc-cot` symbol `tff.6E`, the asset managers' net position (`asset_net`, long less short) divided by open interest (`open_interest`). Each report is read only from its release.
- Score: that share now less its value `reports: 4` reports before, which is about a month.
- Sizing: `side: sign`. Hold EURUSD long with the whole book when the score is above zero, and short when it is below.
- Horizon: weekly. The rule reads the latest released report at each weekly rebalance.
- Benchmark: cash (three-month bills), because the book is long or short the pair and has no fixed side.
- The value 4 was chosen before the test and is not tuned. No other value is tried in this run.

## The result expected, and what refutes it

Expected: a small positive excess return over bills, with a Sharpe ratio below 0.3. EUR/USD is the most liquid pair, so any slow-flow premium in it should be small.

Refuted if the mean excess return over bills is at or below zero after carry and costs, or if the harness's verdict is not a candidate. A clearly negative excess would support a contrarian reading, that the asset managers are the slow side that pays for liquidity at turns, and it would suggest that rule as a new trial in this unit's family. The signal starts in late 2010, so the sample has about 16 years of weekly bars.

## The test and the result

`uv run python scripts/backtest.py eurusd-asset-manager-flow` ran the spec once, on weekly bars from 2010-12-07 to 2026-12-16 (4,172 daily periods), with no other parameter value tried. From `backtests/eurusd-asset-manager-flow.json`:

| Measure | The rule | Bills |
| --- | --- | --- |
| Return a year, net | -2.5% | +1.6% |
| Total return, net | -33.4% | +29.7% |
| Volatility a year | 8.2% | 0.1% |
| Sharpe ratio | -0.49 | — |
| Maximum drawdown | -55.1% | 0.0% |
| Deflated Sharpe ratio (PSR in the market) | 0.026 | — |

The book was long or short the pair at all times (time in market 1.0), and turned over about 10% a period. Its beta to the stock market is near zero (-0.007), and the FF5 and momentum factors explain almost nothing of it (R² 0.002). The exposure null puts it at the 0th percentile of random books with the same exposure (p = 1.0).

**Verdict: rejected.** The thesis failed. The mean excess over bills is below zero, which is the refutation that the thesis set, and the verdict is not a candidate. The loss is larger than the costs alone explain: the rule lost money before its spread and commission too, so the asset managers' change in position doesn't lead the euro by a week in the direction that the thesis expected. That fits the risk named above, that the asset managers' position follows the price, or the contrarian reading, that they are the slow side at turns. The second reading is a new trial in this unit's family, and this run didn't test it. A test of it now would be fitted to this result, so it must count as trial 2 of the family.

The spec has no `source`, because the main source (Evans and Lyons 2002) was not read in this run and the thesis gives no dates for it. So there is no `after the source` check.

## What the unit had to do without

- **One pair.** The repo's COT data cover only one currency future, 6E. A rule over seven currency futures would not be a bet on one pair's 16 years.
- **A short sample.** The TFF report's history is known only from December 2010, so the test has about 16 years of weekly signals.
- **Futures positions, not spot flows.** Asset managers trade most of their currency in the spot and forward markets, which the CFTC doesn't report. Their futures position is only a part of their flow, and it may be the part that hedges.

## Literature issues opened

- Issue #3330: Evans and Lyons (2002), order flow and exchange rate dynamics.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.51% | -2.61% |
| Sharpe ratio, net | -0.485 | -0.500 |
| Maximum drawdown | -55.1% | -55.8% |
| Costs, of capital | 2.0% | 3.1% |
| Deflated Sharpe ratio | 0.026 | 0.023 |

The verdict does not change.
