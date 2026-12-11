# Gold when the 10-year real yield falls over 12 months

Draw `draw-1201232356`: a revise draw for `gold-real-yield` (weekly strategy in the commodities market). This revision is a new trial in the same rule family (`DFII10 - lag(DFII10, lookback) < zero`), keeping `gold-real-yield` published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Real yields move in long cycles, so a 12-month fall in the real yield comes before gold gains.
- **Rule:** Each week, hold GLD if the 10-year TIPS yield is below its level 252 days before, else bills.
- **Result:** Sharpe +0.24 against GLD's +0.49 from 2004 to 2026, with a drawdown of 44% against 46%; rejected.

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

## The result

The test: `scripts/backtest.py gold-real-yield-12m`, on Yahoo Finance daily `GLD` bars and real-time ALFRED vintages of FRED `DFII10` from 2004-11-19 to 2026-12-01 (5,542 periods), rebalancing weekly. Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies. This strategy hashes to the exact same `spec.family` (`57711061...`) as `gold-real-yield` (#1065), making it trial 2 in the family (though the isolated local scratch store counts only 1 trial).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.942 against the level 0.95 (even before deflating for 2 family trials). StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` after costs and tax is −0.000279 a period.

| Metric | Strategy, net | Buy and hold (`GLD`) | `gold-real-yield` (20-bar) |
| --- | --- | --- | --- |
| Total | +123.4% | +644.9% | +322.1% |
| A year | +3.7% | +9.5% | +6.8% |
| Volatility | 13.5% | 18.3% | 12.7% |
| Sharpe ratio | +0.34 | +0.59 | +0.58 |
| Max drawdown | −43.9% | −45.6% | −39.2% |

Mean gross exposure was 48.6%, and turnover dropped nearly fourfold from 4.5% to 1.2% a rebalance. Costs summed to 26.1% of capital (down from 102.6%) and took 21% of the gross Sharpe ratio, passing Carver's one-third limit.

**The signal before costs.** Comparing weekly gross `GLD` returns when 12-month `DFII10` was falling versus rising explains why cutting costs did not save the rule:

| Regime | Weeks | Mean gross (bps/wk) | SD (bps/wk) | t-stat | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Full sample: falling 12m real yield | 583 | +13.58 | 262.87 | +1.25 | 54.03% |
| Full sample: rising 12m real yield | 567 | +27.93 | 236.43 | +2.81 | 55.03% |
| 2022–2026: falling 12m real yield | 65 | +5.24 | 371.72 | +0.11 | 52.31% |
| 2022–2026: rising 12m real yield | 191 | +38.74 | 226.33 | +2.37 | 56.54% |

**The thesis did not hold.** Widening `lookback` from 20 to 252 daily bars solved `gold-real-yield`'s cost drag (21% vs 39% of gross Sharpe), but made every return metric worse (+3.7%/yr vs +6.8%/yr; Sharpe +0.34 vs +0.58). Across the full 22-year sample, `GLD` earned more than twice as much per week (+27.93 vs +13.58 bps/wk) with lower volatility when trailing 12-month real yields were *higher* than a year earlier, and that gap widened in 2022–2026 (+38.74 vs +5.24 bps/wk) as gold rallied alongside rising real yields. Barsky et al.'s (2021) contemporaneous inverse relation does not translate into a forward timing edge from lagged real-yield changes.

## What it did without

- **Family-wide DSR in the local run.** `scripts/backtest.py` ran in a fresh scratch store, so its recorded DSR (0.942) counted 1 trial rather than 2 across the `gold-real-yield` family. Deflating across both trials would lower DSR further.
- **Gold spot and survey inflation.** Like `gold-real-yield`, this uses `GLD` (0.40%/yr fee, starting November 2004) and `DFII10` rather than spot gold and survey-based real yields.

## Literature issues opened

- None: Barsky, Epstein, Lafont-Mueller & Yoo (2021) is already covered by open issue #1066.

## Update, 2026-12-02: the family's trials

The backtest now counts the trials of the whole family, `gold-real-yield` and this revision (#1217). The DSR fell from 0.956 over 1 trial to 0.907 over 2, under the level 0.95. **The verdict changed from candidate to rejected.** The returns did not change: the Sharpe ratio is 0.0231 a period, as before. StepM and the excess after costs and tax failed before this change too.
