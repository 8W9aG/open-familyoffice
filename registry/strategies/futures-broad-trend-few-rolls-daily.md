# Broad futures on a daily 64/256-day trend, only contracts that roll at most six times a year

Draw `draw-0102075826`: a revise draw for a daily strategy in the futures market. It revises `futures-broad-trend-slow-daily`, as trial 2 of its family. This thesis was committed before any test.

## The claim

The parent's slow trend was mostly paid away in rolls, not in trades. The same 64/256-day trend, with the same sizing, beats three-month Treasury bills after costs when it holds only the contracts that roll at most six times a year.

## What failed in the parent, and what this changes

The parent was **rejected**: Sharpe ratio +0.12 over bills, deflated Sharpe ratio 0.741, and costs of 59% of its Sharpe ratio before costs. Its write-up blamed the wide estimated spreads. I measured the costs of each contract on the parent's own bars before I chose this revision. I read only costs and volatility, and no return by contract.

- **Most of the cost is rolls.** The harness charges two fills at each roll, as Carver (2023) does. The table gives the cost of only holding a contract: its rolls a year, times its mean estimated spread, over its annual volatility. The unit is Sharpe ratio a year.

| Contracts | Rolls a year | Roll cost a year | In Sharpe ratio |
| --- | --- | --- | --- |
| `NG`, `CL`, `HO` | 12 | 9.8% to 14.6% | 0.24 to 0.27 |
| `HE` | 8 | 3.8% | 0.16 |
| `ZS` | 7 | 3.3% | 0.14 |
| The other sixteen | 4 to 6 | 0.5% to 3.8% | 0.04 to 0.12 |

- **The parent held one contract for its first two years.** Platinum's bars start in 1997 and the others' in 2000. So the book of 1998 to 2000 was platinum alone, at close to 100% gross. That is not a diversified trend.

This trial makes two changes, one for each failure. The signal, the sizing and the buffer stay the same.

1. **The contracts.** It leaves out each contract with more than six listed months a year: `CL`, `HO`, `NG`, `HE` and `ZS`.
2. **The start.** It holds nothing until `ZN` has 256 bars. `ZN` is the last of the sixteen to start except `LE`, so the book starts in 2001 with at least fifteen contracts.

**This revision carries hindsight.** The count of rolls comes from each contract's calendar, which was known before 2000. The same five contracts also had the highest roll costs on the bars before 2009. But I chose to cut by rolls after I saw the parent's costs. I also saw the parent's return by year. The platinum-only years 1999 and 2000 were good ones, so the second change probably lowers the result. I know too that other trend units in the registry did better on financial futures than on commodities, and that this cut raises the financial share from 5 of 21 to 5 of 16.

## The mechanism

- **Why a slow trend should pay:** news about policy, growth and supply reaches prices slowly. Hedgers trade to be rid of a risk, and large investors rebalance on a schedule. Both sell to or buy from the trend follower at a price that lags the news.
- **Who loses:** hedgers who pay for protection, and investors who rebalance into falling markets.
- **Why the roll count matters:** a trend forecast earns about the same for each unit of risk in any contract, as far as anyone can tell in advance. The cost to hold does not. Carver drops an instrument whose costs take more than a third of its likely Sharpe ratio before costs. A cost of 0.25 a year needs a likely Sharpe ratio of 0.75 on one contract, which no source here claims for a single trend.
- **The case against:** energy trends differ from the other sectors' trends. Without them the book is less diversified. Huang, Li, Wang and Zhou also find that much of the profit of time-series momentum is the assets' mean return, and not predictability (`docs/literature/time-series-momentum-is-it-there.md`).

## The sources

- **Main source:** Carver, R. (2023), *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`). It gives the trend speed, the forecast sizing, the 20% risk target, the buffer, the double charge at a roll and the speed limit on costs. It states no single sample end. It was published in **2023**.
- Hurst, Ooi and Pedersen (2017), *A Century of Evidence on Trend-Following Investing* (`docs/literature/century-of-trend-following.md`). Its sample ends in 2016.
- Moskowitz, Ooi and Pedersen (2012), *Time Series Momentum* (`docs/literature/time-series-momentum.md`). Its sample ends in 2009.
- The parent, `futures-broad-trend-slow-daily`, for the two failures above.

## What the dependency graph says

`registry/graphs/suggested-edges.json` suggests no edge. This thesis uses none. Each contract trades on its own price, and `ZN`'s price only says when the book may start.

## The exact rule

- **Tickers:** `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `CC`, `CT`, `KC`, `SB`, `LE`, from Yahoo Finance's daily continuous front months. The harness adjusts them by ratio at each roll.
- **Score:** `mean(price, 64) / mean(price, 256) - 1`, each day.
- **Condition:** `mean(ticker(ZN), 256) > 0`. It has no value before `ZN` has 256 bars, and it is true after that.
- **Sizing:** the score over its trailing 250-day mean absolute value, capped at ±2, times a unit at 20% annual volatility over 250 days, split across the contracts. Gross exposure is at most 2. A 10% buffer leaves small changes alone.
- **Benchmark:** `cash`. No parameter is tuned, and every shared one is the parent's.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of +0.2 to +0.5, a maximum drawdown below 35%, and costs of 30% to 45% of the Sharpe ratio before costs. The deflated Sharpe ratio will probably still fail, because 25 years are short for a Sharpe ratio that small.

Refuted if any of these is true:

1. The Sharpe ratio over bills after costs is not above zero.
2. It is not above the parent's on the same days.
3. Costs take as large a share of the Sharpe ratio before costs as the parent's 59%, or more.
4. The record's `exposure null p-value` is above 0.10. Then random timing with the same exposure does as well.
