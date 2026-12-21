# Crypto 60-day smoothed Donchian channel breakout, forecast-sized with buffer

Draw `draw-1221052405`: a revise draw for `crypto-range-breakout` (daily, crypto). This unit is trial 3 in `family: crypto-range-breakout`; `crypto-range-breakout` (trial 1) and `crypto-range-breakout-channel` (trial 2) stay published unchanged and will be rerun with the family so all three records count 3 trials. This thesis was written and committed before any test.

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
