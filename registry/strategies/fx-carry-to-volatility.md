# Currency carry per unit of volatility, quarterly

Draw `draw-1204100901`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Ranking seven dollar pairs on carry over volatility picks better currency trades than carry alone.
- **Rule:** Each quarter, rank the pairs by carry over 63-day volatility, and hold the top two long and the bottom two short.
- **Result:** Sharpe +0.05 against the benchmark's +0.24 from 2004 to 2026, with a drawdown of 33% against 14%; rejected.

## The claim

A pair's carry divided by its volatility predicts its next quarter's return better than its carry alone. At the start of each quarter, rank the seven dollar pairs with known rates (AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY) by their carry over their volatility of daily returns in the last 63 bars. Hold the two pairs with the highest ratio long and the two with the lowest short. The net Sharpe ratio is above 0, above the benchmark's, and above `g10-fx-carry`'s, which ranks the same pairs on the carry level only.

## The mechanism

Carry is the return that a pair earns if its spot rate does not move. The pair's volatility is the size of the spot moves that can take that return away. So carry over volatility is the pair's Sharpe ratio if the spot rate has no drift, and a rank on it prefers a rate gap that is cheap to hold. A pair with a large rate gap and a large volatility, such as a commodity currency before a crash, has a high carry rank but a lower ratio rank. Those who lose to the rule are the investors who sort on the rate gap alone and hold the volatile high yielders. They are the ones whom a volatility shock forces to sell (Menkhoff, Sarno, Schmeling and Schrimpf 2012, `docs/literature/carry-fx-volatility.md`).

## The sources

- Denis, Descombes and de La Guéronnière, "Carry trades and volatility risk", Banque de France, Eco Notepad post No. 433, published 2026-02-11. The note defines the carry-vol ratio as "3-month yield differential for each currency pair, divided by its implied 3-month volatility". It says that comparing carry-vol ratios can find better trades than rate differentials alone. Its G10 strategy holds three high yielders long and three low yielders short. It states no rebalancing rule and no sample end. So the spec gives only its publication date, and almost all of the backtest is before that date.
- Koijen, Moskowitz, Pedersen and Vrugt (2018), "Carry" (`docs/literature/carry.md`): the level of carry predicts currency returns. `g10-fx-carry` tests it on these pairs.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility" (`docs/literature/carry-fx-volatility.md`): carry loses when FX volatility rises.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates (#1081) and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Score: `ratio(carry, volatility(price, quarter))` with `quarter: 63`. Carry is the base currency's OECD 3-month interbank rate less the quote currency's, as known at the bar. Volatility is the standard deviation of the pair's daily returns over the last 63 bars, about three months.
- Sizing: `side: long_short`, `top: 2`, equal weights. The note's G10 strategy holds three long and three short of ten currencies. With seven pairs, three and three would leave only one pair out, so the rule keeps `g10-fx-carry`'s two and two, which makes the two directly comparable.
- Benchmark: the default buy-and-hold.
- Source: the note, published 2026-02-11, with no sample end.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0, above the benchmark's and above `g10-fx-carry`'s, with a smaller worst drawdown than `g10-fx-carry`'s. The ratio and the carry level choose the same pairs most of the time, so the two strategies' returns will have a high correlation.

Refuted if the net Sharpe ratio is at or below 0, at or below the benchmark's, or the deflated Sharpe ratio is below the harness's level. If it passes those but its Sharpe ratio is not above `g10-fx-carry`'s, the volatility adds nothing to carry here.

## The result

The harness says **rejected**. It ran on 2004-01-02 to 2026-12-03, 5,964 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission.

| | Strategy, net | Buy and hold | `g10-fx-carry`, net |
| --- | --- | --- | --- |
| Return a year | +1.7% | +2.6% | +2.3% |
| Sharpe ratio | +0.02 | +0.22 | +0.10 |
| Worst drawdown | -33.7% | -10.4% | -30.5% |

- **The thesis did not hold.** The net Sharpe ratio is barely above 0, and below the benchmark's and `g10-fx-carry`'s. The deflated Sharpe ratio is 0.54, under the level of 0.95. StepM does not reject zero alpha, and the mean excess over the benchmark is below 0. The worst drawdown is larger than `g10-fx-carry`'s, not smaller.
- **The volatility adds nothing to carry here.** The correlation of its daily returns with `g10-fx-carry`'s is 0.95. So the ratio picks the same pairs as the carry level in most quarters, and where it differs, it does worse.
- **Costs are not the cause.** They take 9% of its Sharpe ratio before costs, within Carver's limit of a third.
- **By era** (return a year, not over bills): about -2.6% from 2004 to 2008, which includes the carry crash of 2008, +1.4% from 2009 to 2021, and +7.0% from 2022, when rate gaps were wide again. Choosing an era after the test would be fitting.
- **After the source:** the split at the note's publication, 2026-02-11, leaves 212 daily periods after it. The Sharpe ratio is +2.82 there, against +1.71 for the benchmark. That is less than a year, so it is no evidence. Before the date, the Sharpe ratio is +0.19, against +0.69 for the benchmark.
- **The benchmark holds six pairs, not seven:** Yahoo's AUDUSD bars start after the first day, so buy-and-hold leaves AUDUSD out (#1184).

## What it had to do without

- **Implied volatility.** The source divides by each pair's 3-month implied volatility. The repo has no FX option data, so the rule uses 63-day realised volatility. Realised volatility sees a shock only after it starts, and an implied volatility can rise before one. The spec's `wanted` names this data.
- **Market rates.** The OECD's 3-month interbank rates are monthly averages, published with a lag, so carry lags the market.
- **More currencies.** The source's G10 strategy holds three of ten currencies each way. The repo has seven dollar pairs, so a rank moves between few choices.
- **The short leg's costs.** The harness charges a default borrow fee of 0.20% a year on short pairs, which a real FX forward does not pay, and it doesn't tax the short positions.

## Literature issues opened

- Issue #1955: Denis, Descombes and de La Guéronnière (2026), "Carry trades and volatility risk", Banque de France.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.96% | +1.95% |
| Sharpe ratio, net | +0.054 | +0.054 |
| Maximum drawdown | -33.0% | -33.0% |
| Costs, of capital | 2.3% | 2.3% |
| Deflated Sharpe ratio | 0.603 | 0.602 |

The verdict does not change.
