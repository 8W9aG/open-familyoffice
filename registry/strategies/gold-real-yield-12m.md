# Gold when the 10-year real yield falls over 12 months

Draw `draw-1201232356`: a revise draw for `gold-real-yield` (weekly strategy in the commodities market). This revision is a new trial in the same rule family (`DFII10 - lag(DFII10, lookback) < zero`), keeping `gold-real-yield` published unchanged. This thesis is committed before any test.

## What failed in `gold-real-yield`

`gold-real-yield` (#1065) held `GLD` weekly when the 10-year TIPS yield (`DFII10`) was lower than 20 daily bars (four weeks) earlier, and bills otherwise. It reached verdict `candidate` (DSR 0.997) with a smaller drawdown than `GLD` (−39.2% vs −45.6%), but failed its thesis on two counts:

1. **Excessive turnover and cost drag.** Trading on a 20-day real-yield difference caused 4.5% turnover per rebalance and 102.6% cumulative costs, consuming 39% of its gross Sharpe ratio (above Carver's one-third limit).
2. **Horizon mismatch.** The mechanism rested on multi-quarter Federal Reserve rate cycles, but a 20-day change mostly captures single monthly CPI and payroll prints rather than policy cycles. Net Sharpe was +0.58 against +0.59 for `GLD`, with negative mean excess return (−0.000268 a period).

## The claim

At the start of each week, hold `GLD` if the 10-year TIPS yield (`fred` `DFII10`) is lower than 252 daily bars (about 12 months) earlier. Hold three-month Treasury bills otherwise. Widening `lookback` from 20 to 252 bars matches the signal to genuine Federal Reserve rate cycles, slashes whipsaw turnover and trading costs below Carver's one-third limit, and lifts the net Sharpe ratio above `GLD` buy-and-hold with a smaller drawdown.

## The mechanism

Gold pays no coupon, so the 10-year real interest rate (`DFII10`) measures the real opportunity cost of holding gold (Barsky, Epstein, Lafont-Mueller & Yoo 2021). Federal Reserve tightening and easing cycles typically persist for one to three years. Comparing today's real yield to its level one year ago filters out month-to-month macro noise and stays out of gold during sustained real-rate uptrends (such as 2013 and 2022–2023) while staying invested through sustained easing and disinflation cycles.

Those who lose to the rule are gold holders who ride out multi-quarter real-rate hikes and short-horizon traders whipsawed by monthly rate noise.

## The sources

- Barsky, R., Epstein, C., Lafont-Mueller, A. and Yoo, Y. (2021). What drives gold prices? *Chicago Fed Letter* No. 464. <https://doi.org/10.21033/cfl-2021-464>. Already covered by open literature issue #1066.
- `registry/strategies/gold-real-yield.md` (#1065), whose 20-bar trial failed on 39% cost drag and noisy short-term flips.
- The 252-bar (12-month) lookback is a standard one-year macro window chosen before testing to match Federal Reserve rate cycles and keep the exact same rule tree (`spec.family`) as `gold-real-yield`.

## The exact rule

- Ticker: `GLD`, from Yahoo Finance.
- Series: `fred` / `DFII10` (10-year TIPS yield, real-time ALFRED vintages).
- Horizon: `weekly`. The rule acts once each week.
- Parameters: `lookback: 252`, `zero: 0` (same parameter names and rule tree as `gold-real-yield`, so it hashes to the same `spec.family`).
- Signal (`score`): `price`.
- Condition (`when`): `DFII10 - lag(DFII10, lookback) < zero`.
- Sizing: `weights: equal`, `side: long` (100% `GLD` when the condition holds, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `GLD` bought and held.

## The result expected, and what refutes it

Expected: much lower turnover and trading costs than `gold-real-yield` (costs well below Carver's one-third limit of gross Sharpe), a net Sharpe ratio above `GLD` buy-and-hold (+0.59), a smaller maximum drawdown than `GLD` (−45.6%), and mean gross exposure near 50% to 60%.

Refuted if the strategy's mean excess return over `GLD` after costs and tax is at or below zero, if its net Sharpe ratio fails to beat `GLD` buy-and-hold, if its deflated Sharpe ratio fails the harness's 0.95 level, or if a 12-month real-yield change lags gold's turning points (for example, staying out of gold during 2023–2024 when gold rallied despite higher real yields).
