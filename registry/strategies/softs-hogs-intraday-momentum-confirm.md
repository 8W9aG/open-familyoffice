# Confirmed large-gap intraday momentum in cocoa and lean hog futures

Draw `draw-1215053746`: a revise draw for `softs-hogs-intraday-momentum` (`strategies`, `futures`, `hourly`). It adds trial 2 to `family: softs-hogs-intraday-momentum`. `softs-hogs-intraday-momentum` stays published unchanged. This thesis was written before any test.

## What failed in `softs-hogs-intraday-momentum`

Trial 1 (`softs-hogs-intraday-momentum`) traded ICE cotton (CT), ICE cocoa (CC) and CME lean hog (HE) futures in the 13:00 New York bar every day, long or short by the sign of each future's `gap(hours: 5, hold: 24)`. It was rejected with a deflated Sharpe ratio of 0.000, a negative mean return before costs, and trading costs of 83.6% of capital on the latest back-adjusted run (70% in its original write-up). Three problems stood out in its result:

- **Trading every small gap paid spreads on noise.** Even on clean non-roll days, trial 1's pooled mean signed return in the 13:00 bar was +3.50 bp (t = 1.76), below a 3 to 6 bp round trip at one tick a side, and fewer than half of the days (47.8%) finished in the gap's direction. The positive clean-day mean came from a minority of large days rather than every calm session.
- **Cotton's overnight session broke the gap detector.** CT trades from 21:00 to 14:20 New York time (a 6.7-hour break) and Yahoo omits many thin overnight bars on `CT=F`, so `gap(hours: 5, hold: 24)` fired on missing night bars rather than the daily close. CT had only 318 valid days against about 600 for CC and HE, and averaged −2.69 bp (t = −0.78).
- **The benchmark was 100% long commodities.** Trial 1 held a long/short position in fewer than 13% of hours and sat in bills otherwise, yet used buy-and-hold 1/N futures as its benchmark rather than `cash`.

## The claim

When ICE cocoa (CC) or CME lean hog (HE) futures open with an overnight gap larger than one trailing hourly standard deviation, and the last hourly bar closed before the 12:00 New York decision confirms that direction, holding the future in that direction for the 13:00 New York bar earns more than Treasury bills after costs.

## The mechanism

Gao, Han, Li and Zhou (2018) find two patterns in market intraday momentum that trial 1 left unused:

1. **The effect concentrates on large-move, high-volatility days** and is weak on calm days (Table 2: $R^2$ is 4.1% in high-volatility stress against 0.8% outside it). Commercial hedgers in cocoa (merchants, grinders) and lean hogs (packers, producers) face margin calls and inventory-rebalancing needs that scale with the size of the overnight shock from crop, weather or USDA news. A small overnight move generates little urgent settlement flow, so trading every day pays the spread for noise.
2. **Late-day confirmation strengthens the signal.** In Gao et al., a second predictor $r_{12}$ (the bar just before the final period) raises $R^2$ from 1.6% to 2.6%, and trading only when $r_1$ and $r_{12}$ have the same sign filters out days where the morning shock has already reversed. When midday flow (11:00 to 12:00 New York time) is still pushing in the direction of a large overnight gap, late-informed traders and settlement hedgers are aligned going into CC's closing half-hour (13:00 to 13:30) and HE's final full hour (13:00 to 14:00, five minutes before its 14:05 settlement).

The losers are commercial hedgers who must trade near the settlement regardless of price, and liquidity takers trading into that late flow.

Dropping CT focuses the book on the two daytime-only futures whose overnight closures are genuinely long (about 15 hours for CC and 19 hours for HE). Raising the gap threshold from 5 to 10 hours ensures only the true overnight break triggers the signal. Switching the benchmark to `cash` compares a long/short rule that sits in bills over 95% of the time against bills.

## The sources

- **Main source:** Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Sample end `2013-12-31`, published `2018` (`docs/literature/market-intraday-momentum.md`). It tests SPY and ten ETFs, not commodity futures, so this family carries its rule to a market it did not test. Because Yahoo's hourly bars start in 2024, the whole test is after both dates.
- **Secondary source:** Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. Published 2021; queued for review in #1070, so its sample end is not stated here.
- **Hindsight from trial 1:** Dropping CT and tightening to large moves also reflect trial 1's per-ticker breakdown on 2024 to 2026 (`softs-hogs-intraday-momentum.md`). That carries hindsight on this same 2024 to 2026 hourly sample, so this unit is trial 2 of `family: softs-hogs-intraday-momentum` and the DSR counts both trials.

## What the dependency graph says

CC and HE are not members of the dependency graph (`registry/graphs/all.json`, built 2026-12-08, 282 members), and neither ticker has a research report in `docs/tickers/`. So the graph gives no edge into them, and this rule uses no graph edge.

## The exact rule

- **Tickers:** `CC`, `HE` (Yahoo continuous front-month futures, hourly bars, ratio back-adjusted at each contract's `last_trading_day` per #2836).
- **Horizon:** `hourly`.
- **Family:** `softs-hogs-intraday-momentum`.
- **Benchmark:** `cash` (three-month Treasury bills, DTB3).
- **Decision window:** `clock(America/New_York) >= 11.75` and `< 12.75`. On Yahoo's hourly grid (bars starting on the hour), the rule acts at 12:00 New York time, reads bars closed through 12:00, fills at the 13:00 close of the 12:00 bar, and holds the 13:00 bar (13:00–13:30 for CC, 13:00–14:00 for HE), returning to bills afterward.
- **Signal (`score`):** `gap(hours: break_hours, hold: hold)` with `break_hours: 10` and `hold: 12` (longer than CC's ~9-bar and HE's ~5-bar sessions, shorter than two sessions).
- **Filter (`when`):** Inside the decision window, hold a future only when its overnight gap exceeds one trailing hourly volatility and the 11:00–12:00 bar (`return(price, 1)`) confirms the sign:
  - Long when `gap(10, 12) > volatility(price, 100)` and `return(price, 1) > 0`.
  - Short when `gap(10, 12) < -volatility(price, 100)` and `return(price, 1) < 0`.
- **Sizing:** `weights: equal`, `side: sign` (equal share across whichever of CC and HE pass the filter, long or short by the sign of `gap`, and bills when neither passes).
- **Parameters:** `break_hours: 10`, `hold: 12`, `one: 1`, `vol_window: 100` (roughly 11 trading days of CC and 18–20 trading days of HE, matching the ~20-day scale of `spy-intraday-momentum-large-move`), `entry_start: 11.75`, `entry_end: 12.75`, `zero: 0`. Chosen from session hours and Gao et al.'s structure before any test; no grid search is run.
- **Source metadata:** `cite: Gao, Han, Li and Zhou (2018)`, `sample_end: 2013-12-31`, `published: 2018`.

## The result expected, and what refutes it

Expected: compared with `softs-hogs-intraday-momentum`, cutting out calm days, unconfirmed reversals and CT sharply reduces turnover and costs (from 83.6% of capital), raises the mean gross return per held hour, and produces a positive net excess return over Treasury bills.

Refuted if the net mean excess return over bills is at or below zero, if the deflated Sharpe ratio over the 2-trial family is below the harness's 0.95 level, or if the rule trades too rarely to pass the 1% mean gross exposure check. As in trial 1, Yahoo's hourly `CC=F` and `HE=F` series still suffer from unquoted range-estimated spreads (#1175) and multi-bar roll bounces around expiry that single-bar ratio adjustment (#2836) cannot remove, and the ~730-day sample has low power (#1360). If costs or roll jumps dominate, the write-up will report the gross and clean-day behavior alongside the harness verdict.
