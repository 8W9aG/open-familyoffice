# Crypto 60-day smoothed Donchian channel breakout, forecast-sized with buffer

Draw `draw-1221052405`: a revise draw for `crypto-range-breakout` (daily, crypto). This unit is trial 3 in `family: crypto-range-breakout`; `crypto-range-breakout` (trial 1) and `crypto-range-breakout-channel` (trial 2) stay published unchanged and will be rerun with the family so all three records count 3 trials. This thesis was written and committed before any test.

## In brief

- **Claim:** Carver forecast-scaled 25% volatility targeting and a 10% buffer on the 15-day smoothed 60-day Donchian channel cuts drawdown below 50% while beating buy-and-hold.
- **Rule:** Daily, forecast-size BTC-USD and ETH-USD on positive 15-day smoothed 60-day channel position at 25% target volatility, 50% coin cap, and 10% buffer, else bills.
- **Result:** Sharpe +1.31 against buy-and-hold's +1.04 from 2015 to 2026, drawdown 26% against 91%, costs 17% of gross Sharpe; paper trade.

## What failed in `crypto-range-breakout` and `crypto-range-breakout-channel`

The first two trials in `family: crypto-range-breakout` trade `BTC-USD` and `ETH-USD` on Coinbase Exchange daily bars with three-month Treasury bills (`DTB3`) for idle cash:

- **`crypto-range-breakout` (trial 1, `candidate`):** holds each coin for up to 10 days after a close above its 50-day high (`hold: 10`, `channel: 60`) in uncapped equal shares. Through `2026-12-15`, it earned a net Sharpe of `+1.00` (annual return `+46.8%`, volatility `49.4%`, max drawdown `−63.5%`) against `1/N` buy-and-hold's `+1.03` (max drawdown `−90.5%`). It failed `excess after costs and tax` (`−0.0050` Sharpe/period vs `1/N`), `maximum drawdown` (`63.5%` over the `50%` `#3118` cap), `trading speed` (costs took `35%` of gross Sharpe, over Carver's one-third limit), and `after the source`.
- **`crypto-range-breakout-channel` (trial 2, `candidate`):** replaced the 10-day timer with Carver's (2023) 15-day smoothed 60-day Donchian channel breakout (`channel: 60`, `smooth: 15`) and capped each coin at `50%` (`cap: 0.5`). Through `2026-12-15`, that lifted net Sharpe to `+1.11` (annual return `+56.4%`, volatility `50.9%`), beat `1/N`'s `+1.03`, passed `excess after costs and tax` (`+0.001032` Sharpe/period), cut costs to `17%` of gross Sharpe (`trading speed` passed), and passed `after the source` (`+0.35` vs `+0.21` over 1,337 days after `2023-04-18`). However, it still failed the gating **`maximum drawdown`** check at **`60.6%`** (over the `50%` `#3118` cap, with vol-targeted scale `1.00×` because its `50.9%` volatility sits below `1/N`'s `75.7%`).

Two structural limits in `crypto-range-breakout-channel` cause that `60.6%` drawdown and residual rebalancing drag:

1. **Binary full-size allocation ignores signal strength and volatility.** The rule computes Carver's continuous smoothed Donchian channel forecast $f_t = \text{mean}(b_t, 15) \in [-1, +1]$ and then discards its magnitude, allocating a flat `50%` coin sleeve whenever $f_t > 0$. During high-volatility crypto reversals (when realised volatility exceeds `80%–100%` or when $f_t$ decays near zero before turning negative), the strategy still carries a full `50%` weight per coin.
2. **No trading buffer.** As `crypto-range-breakout-channel` noted, daily rebalancing of small weight drifts back to `50%` accounted for roughly `30%` of its `2.02%` daily turnover, paying Coinbase Advanced US Intro taker fees (`0.9%`) plus half the daily range-estimated spread on tiny adjustments.

## The claim

Replacing `crypto-range-breakout-channel`'s binary `50%` on/off sleeve with Carver's continuous forecast-scaled volatility targeting (`weights: forecast`, `target_volatility: 0.25`, `forecast_cap: 2.0`, `window: 60`, `cap: 0.5`) and a `10%` trading buffer (`buffer: 0.10`) on the exact same 15-day smoothed 60-day Donchian channel signal cuts realised volatility and brings maximum drawdown below the `50%` `#3118` cap while preserving a net Sharpe ratio above `1/N`'s `+1.03` and keeping trading costs well inside Carver's one-third speed limit.

## The mechanism

In spot crypto markets, volatility is strongly persistent and clusters during regime transitions and crash sell-offs, while expected returns do not scale proportionally with volatility spikes (Moreira and Muir 2017; Carver 2023). Scaling each coin's position by both its continuous breakout strength ($f_t$ divided by its trailing 60-day mean absolute value, capped at `2.0`) and inverse 60-day realised volatility ($\text{target\_vol} / \sigma_{60}$ divided across the 2 coin slots, capped at `0.5` per coin and `1.0` gross on spot Coinbase) produces two risk-control effects:

1. **Gradual de-risking as trends weaken.** When a coin's 15-day smoothed Donchian channel position fades from strong upper-channel momentum toward the midpoint, position size tapers smoothly instead of staying at `50%` until the zero crossing.
2. **Automatic crash-volatility scaling.** When realised 60-day volatility surges during bear-market reversals, the volatility target scales exposure down into three-month Treasury bills (`DTB3`), cutting left-tail drawdowns without requiring any fitted crash filter.
3. **Buffered execution.** Holding an existing position unchanged whenever its target weight stays within `10%` of its drifted weight (`buffer: 0.10`) suppresses small daily volatility- and drift-driven trades that would otherwise pay Coinbase taker fees and range-estimated spreads.

Who loses to it: unscaled buy-and-hold crypto investors who absorb `80%–90%` drawdowns during high-volatility deleveraging regimes, and binary trend followers who hold full size into late-cycle volatility spikes.

Risks that could defeat the thesis:

- **Continuous re-sizing turnover.** Unlike a fixed `50%` sleeve, continuous forecast and volatility changes can generate extra trading whenever target weights move outside the `10%` buffer, raising Coinbase fee drag.
- **Volatility-target under-exposure during low-Sharpe rebounds.** Scaling down after high-volatility drawdowns can leave the book under-invested during sharp V-shaped crypto recoveries, reducing gross Sharpe or causing `excess after costs and tax` to slip below `1/N`.

## The sources

- **Main source:** Robert Carver (2023), *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames*, Harriman House, published `2023-04-18` (reviewed in `docs/literature/advanced-futures-trading-strategies.md`), together with Robert Carver (2015), *Systematic Trading* (reviewed in `docs/literature/systematic-trading-carver.md`). Carver's framework specifies the smoothed Donchian channel breakout (`N / 4` smoothing), forecast scaling to average absolute value `10` capped at `±20` (`forecast_cap: 2.0`), annual volatility targeting (`25%` in Carver 2015), a `10%` trading buffer, and the one-third trading-speed cost ceiling. The review of Carver (2023) does not state an exact dataset end date, so the spec records `published: 2023-04-18` and no `sample_end`. The entire span after `2023-04-18` is out of sample.
- **Parent family source:** William Brock, Josef Lakonishok and Blake LeBaron (1992), *Simple technical trading rules and the stochastic properties of stock returns*, *Journal of Finance* 47(5), 1731–1764 (literature issue #1269), which introduced the trading range breakout rule tested in trial 1.
- **Volatility scaling background:** Alan Moreira and Tyler Muir (2017), *Volatility-managed portfolios*, *Journal of Finance* 72(4), 1611–1644 (reviewed in `docs/literature/volatility-managed-portfolios.md`), and the follow-up critique (`docs/literature/volatility-managed-portfolios-reply.md`).

## What the dependency graph says (#2437)

Neither `BTC-USD` nor `ETH-USD` has a ticker research report in `docs/tickers/` yet, and the 2020-01-01 dependency-graph build (`registry/graphs/suggested-edges.json`) contains zero suggested edges targeting `BTC-USD` or `ETH-USD`. This strategy uses none of the dependency graph's cross-series edges; each coin's signal and volatility scale depend strictly on its own Coinbase Exchange daily closes.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, daily bars from `coinbase-exchange` (regulated spot venue, `coinbase-advanced-us` Intro fees).
- **Horizon:** `daily`, matching the draw and `family: crypto-range-breakout`.
- **Family:** `family: crypto-range-breakout` (trial 3 of 3).
- **Parameters (none tuned):**
  - `channel: 60` (unchanged from `crypto-range-breakout` and `crypto-range-breakout-channel`; also used as the trailing `window` for forecast normalisation and realised volatility)
  - `smooth: 15` (Carver's preset `N / 4 = 60 / 4`, unchanged from `crypto-range-breakout-channel`)
  - `zero: 0` (neutral channel midpoint)
  - `target_vol: 0.25` (Carver 2015's 25% annual volatility target)
  - `forecast_cap: 2.0` (Carver's `±20` cap divided by average absolute forecast `10`)
  - `half: 0.5` (independent half-book cap per coin, unchanged from `crypto-range-breakout-channel`)
  - `buffer: 0.10` (Carver's 10% trading buffer on held weights)
- **Score (`score`):** 15-day mean of each coin's normalized 60-day Donchian channel position:
  ```text
  mean(
    ratio(
      difference(
        difference(price, min(price, channel)),
        difference(max(price, channel), price)
      ),
      difference(max(price, channel), min(price, channel))
    ),
    smooth
  )
  ```
- **Condition (`when`):** the same expression strictly greater than `$zero`.
- **Sizing:** `weights: forecast`, `side: long`, `window: channel`, `target_volatility: target_vol`, `forecast_cap: forecast_cap`, `cap: half`, `buffer: buffer`. Each qualifying coin receives `(clipped_forecast) * (target_vol / vol_60) / 2`, capped at `0.5` per coin and `1.0` gross, held unchanged while its target stays within `10%` of its drifted weight; uninvested cash earns `DTB3`.
- **Benchmark:** default `1/N` buy-and-hold of `BTC-USD` and `ETH-USD` (competitor `BTC-USD`).

## The result expected, and what refutes it

- **Expected:**
  - Maximum drawdown falls below the `50%` `#3118` cap (expected range roughly `−25%` to `−45%`, down from `crypto-range-breakout-channel`'s `−60.6%`), clearing the gating drawdown failure.
  - Net Sharpe ratio exceeds `1/N`'s `+1.03` (passing `excess after costs and tax`) and stays competitive with or above `crypto-range-breakout-channel`'s `+1.11`, while passing `deflated Sharpe ratio` (`>= 0.95` over 3 trials), `StepM`, and `trading speed` (costs at most one-third of gross Sharpe).
  - Daily turnover falls below `crypto-range-breakout-channel`'s `2.02%` a day, and positive excess Sharpe holds after `2023-04-18`.
- **Refuted if:**
  - Maximum drawdown remains above the `50%` `#3118` cap, or
  - Net Sharpe ratio is at or below `1/N`'s `+1.03` (failing `excess after costs and tax`), or
  - Costs exceed one-third of gross Sharpe (`trading speed` fails), or
  - Deflated Sharpe ratio over the 3-trial family falls below `0.95`.

## The test

`uv run python scripts/backtest.py crypto-range-breakout-channel-sized --family`, on regulated Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD` (from each coin's listing), from `2015-10-03` to `2026-12-20` (4,097 daily periods). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`). Fills pay Coinbase Advanced US Intro fees (`0.9%` taker) plus half the daily range-estimated spread (#1175), and UK tax applies. The benchmark is buy-and-hold of the two coins (`1/N` on each coin's listing), and `BTC-USD` held alone is the competitor. All three family members were rerun together so every record counts 3 trials.

## The result

**Paper trade**, and the thesis held on every pre-test criterion. The record is `backtests/crypto-range-breakout-channel-sized.json`.

| Metric | `crypto-range-breakout-channel-sized` (net) | `crypto-range-breakout-channel` (net, rerun) | `crypto-range-breakout` (net, rerun) | Buy and hold |
| --- | --- | --- | --- | --- |
| Return a year | +31.5% | +56.4% | +46.7% | +61.3% |
| Total return | +2,064% | +14,942% | +7,378% | +21,270% |
| Volatility | 21.2% | 50.9% | 49.4% | 75.7% |
| Sharpe ratio | +1.31 | +1.11 | +1.00 | +1.04 |
| Sortino ratio | +2.10 | +1.67 | +1.58 | +1.53 |
| Max drawdown | −25.9% | −60.6% | −63.5% | −90.5% |
| Turnover a day | 1.11% | 2.01% | 4.84% | — |
| Costs' share of gross Sharpe | 17% (pass) | 17% (pass) | 35% (fail) | — |
| Mean gross exposure | 22.9% | 51.7% | 38.0% | 100% |
| Time in market | 62.8% | 62.8% | 38.2% | 100% |
| DSR (3 trials) | 1.000 | 0.999 | 0.998 | — |

The buy-and-hold column is over this unit's span (`2015-10-03` to `2026-12-20`, 4,097 days). All three strategy columns come from the `--family` rerun on the same Coinbase Exchange data through `2026-12-20`.

- **Gating checks:** Every gating check passed — `look-ahead oracle`, `deflated Sharpe ratio` (`1.000` vs `0.95` over 3 trials), `StepM` (rejects zero alpha at 10% FWER), `excess after costs and tax` (Sharpe over bills beats buy-and-hold by `+0.002744` a period, vs `+0.001032` for `crypto-range-breakout-channel`), **`maximum drawdown`** (`25.9%`, cleanly under the `50%` `#3118` cap), and `position` (`22.91%` mean gross exposure).
- **Non-gating checks and factors:** `trading speed` passed (`17%` of gross Sharpe, inside Carver's one-third limit), as did `risk-free rate`, `tax`, `survivorship`, `regulated venues`, `crisis windows`, and `benchmark`. FF5 + momentum annualised alpha is `+26.9% ± 6.9%` (`R² = 0.018`), and exposure-matched excess over buy-and-hold is `+0.000321` a period. `pool candidate` missed the 0.05 null threshold slightly (`p = 0.060`, 2,573 in-market periods, in-market PSR `1.000`), and `tail exponent` warned (`1.96 ± 0.14`).
- **Did the thesis hold? Yes.** Every pre-test prediction was met:
  - Maximum drawdown dropped from `−60.6%` to `−25.9%` (at the low end of the pre-test `−25%` to `−45%` range), clearing the `#3118` drawdown gate that held `crypto-range-breakout-channel` at `candidate`.
  - Net Sharpe rose `+0.20` over `crypto-range-breakout-channel` (`+1.31` vs `+1.11`) and `+0.27` over buy-and-hold (`+1.04`), while realised volatility landed at `21.2%` against the `25%` target.
  - Daily turnover fell 45% from `2.01%` to `1.11%`, keeping cost drag at `17%` of gross Sharpe even with continuous forecast and volatility re-sizing.
- **After the source (Carver 2023, `2023-04-18`):** **Pass.** Across the 1,342 days after `2023-04-18`, net Sharpe was `+0.85` against buy-and-hold's `+0.25` (mean excess `+0.007%` a period), compared with `+1.65` against `+1.36` before `2023-04-18` (2,755 days). By contrast, `crypto-range-breakout-channel` earned `+0.35` with `−0.004%` mean excess over the same post-publication window, showing that volatility targeting and continuous forecast scaling drove the post-2023 out-of-sample improvement as well as the full-sample drawdown reduction.

## Its family's trials (2026-12-21, #1256)

This revision makes `family: crypto-range-breakout` three trials. Rerunning the family via `--family` updated both earlier records to 3 trials through `2026-12-20`: `crypto-range-breakout` (`candidate`, DSR `0.998`, Sharpe `+1.00`) and `crypto-range-breakout-channel` (`candidate`, DSR `0.999`, Sharpe `+1.11`). Neither earlier member's verdict changed, so their write-ups stay unchanged.

## What it had to do without

- **Quoted Coinbase bid-ask spreads (#1175).** Spreads remain estimated from daily high-low ranges rather than quoted order-book spreads (`wanted: crypto-quoted-spreads`).
- **A broader survivorship-free coin universe (#663).** The strategy trades only `BTC-USD` and `ETH-USD`, the two largest coins on Coinbase Exchange (`#3684`).
- **Blended EWMA and long-run volatility.** Carver (2023) blends a 32-day EWMA (0.7) with a long-run volatility average (0.3); the grammar's `target_volatility` uses a single trailing `60`-day simple standard deviation window (`channel: 60`).

## Literature

- Already covered: Carver (2023) in `docs/literature/advanced-futures-trading-strategies.md`; Carver (2015) in `docs/literature/systematic-trading-carver.md`; Moreira and Muir (2017) in `docs/literature/volatility-managed-portfolios.md` and `docs/literature/volatility-managed-portfolios-reply.md`; Brock, Lakonishok and LeBaron (1992) in #1269. No new literature issues were needed.
