# Gold safe-haven timing on VIX spikes, held 15 days

Draw `draw-1203164818`: a revise draw for a daily strategy in the commodities market. It revises `gold-vix-safe-haven`, as a new trial in its family. This thesis is committed before any test.

## The claim

Gold's safe-haven bid after an equity stress spike lasts about 15 trading days (Baur and Lucey 2010). So hold `GLD` for 15 trading days after each day on which the Cboe VIX is more than one standard deviation above its trailing 252-day mean, and hold three-month Treasury bills otherwise. Holding through the whole window, in place of leaving on the first day under the threshold, catches the bid that comes after the spike and cuts the churn around the threshold.

## What failed before

`gold-vix-safe-haven` held `GLD` only on the days when the VIX z-score was above 1. It was rejected: net Sharpe ratio +0.20 against `GLD`'s +0.59, and a deflated Sharpe ratio of 0.822. Its 141 stress spells were 6.4 days long on average, so it left gold well before the paper's 15-day horizon, and each spell paid for an entry and an exit. Costs took 61% of its Sharpe ratio before costs. Its write-up named a fixed 15-day hold as the next trial in this family. This revision makes only that change.

## The mechanism

Baur and Lucey (2010) find that gold is a safe haven after extreme negative stock returns, but only for about 15 trading days, after which the bid fades. Investors who sell equities in a panic move part of the money into gold, and that flow continues for some days after the volatility peak. A rule that holds gold for the full window collects the flow. The investors who sell gold back late, after the bid fades, or who hold it through long flat spells, lose to it. A window also merges spikes less than 15 days apart into one holding, so there are fewer trades.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. Only its citation and summary findings, with the 15-trading-day horizon, were read, as for the first trial. Its sample end was not read, so the spec gives only its publication year. #1079 asks for a full review.
- The 252-day window and the threshold of 1 are kept from the first trial, so the hold is the only change.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), from Yahoo Finance.
- Datasets: `fred` / `VIXCLS`.
- Horizon: `daily`.
- Parameters: `window: 252`, `threshold: 1`, `hold: 15`, `zero: 0`.
- Condition (`when`): `mean(gt(zscore(series(fred.VIXCLS), window), threshold), hold) > zero`. That is, the VIX z-score was above 1 on at least one of the last 15 VIX values.
- Signal (`score`): `price`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds, else bills).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: mean gross exposure near 25% to 35%, fewer and longer spells than the first trial, a net Sharpe ratio above the first trial's +0.20, and a maximum drawdown smaller than `GLD`'s.

Refuted if the net Sharpe ratio is not above `GLD` buy-and-hold's, if the deflated Sharpe ratio, counted over the family's two trials, fails 0.95, or if the mean excess return over `GLD` after costs and tax is at or below zero. A net Sharpe ratio not above the first trial's +0.20 would show that the hold adds nothing.
