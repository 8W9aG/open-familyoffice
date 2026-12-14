# Crypto 60-day smoothed Donchian channel breakout, half the book a coin

Draw `draw-1207075009`: a revise draw for `crypto-range-breakout` (daily, crypto). This unit is trial 2 in `family: crypto-range-breakout`; `crypto-range-breakout` stays published unchanged and will be rerun with the family so both records count 2 trials. This thesis was written and committed before any test.

## In brief

- **Claim:** Replacing `crypto-range-breakout`'s 10-day timer with Carver's 15-day smoothed 60-day Donchian channel and 50% coin caps cuts turnover and lifts net Sharpe above `1/N`.
- **Rule:** Daily, hold BTC-USD and ETH-USD at 50% each while the 15-day mean of each coin's normalized 60-day channel position exceeds zero, else bills.
- **Result:** Sharpe +1.09 against 1/N's +1.00 from 2015 to 2026, with a drawdown of 61% against 89% and costs at 17% of gross Sharpe; paper trade.

## What failed in `crypto-range-breakout`

`crypto-range-breakout` implements Brock, Lakonishok and LeBaron's (1992) fixed-hold trading range breakout on Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD`, holding a coin for up to 10 days after a close above its 50-day high (`hold: 10`, `channel: 60`) in uncapped equal shares (`weights: equal`, `side: long`), and three-month Treasury bills (`DTB3`) otherwise. On Coinbase Exchange (2015-09-19 to 2026-12-02, 4,093 days), it earned a `candidate` verdict (`DSR 1.000`, `StepM` passed on alpha) and cut max drawdown from `−88.7%` (`1/N`) to `−63.5%`, yet it failed its own thesis and two harness checks:

- **Costs and trading speed.** Daily turnover was `4.86%` (~17.7x a year), and the `trading speed` check warned that costs took `97%` of its Sharpe ratio before costs (far above Carver's ceiling of one-third).
- **Net Sharpe and excess return.** Net Sharpe was `+0.98` against `1/N`'s `+1.02` and `BTC-USD`'s `+1.04`, with `excess after costs and tax` failing at `−0.000688` a day.

Two structural defects in `crypto-range-breakout`'s rule drive that churn and low market exposure (`38.3%` of days):

1. **A fixed 10-day post-high timer forces exits inside sustained bull trends.** Whenever a coin pauses for 11 days without printing a new 60-day high, the rule sells the full position into bills (paying Coinbase Advanced US Intro's `0.9%` taker fee plus half the daily range-estimated spread) and then pays again to re-enter on the next breakout.
2. **Uncapped equal weights force cross-coin rebalancing.** Without `cap: 0.5`, holding only one coin puts 100% into it; as soon as the second coin enters or exits, the rule trades 50% of the *unchanged* coin just to rebalance between 100% and 50%, paying two-way Coinbase fees and spread even when that coin's own signal did not change.

## The claim

Replacing Brock, Lakonishok and LeBaron's 10-day post-high timer with Carver's (2023) smoothed Donchian channel breakout over the same 60-day window (`channel: 60`, smoothed over `N / 4 = 15` days) and capping each coin at an independent half-book sleeve (`cap: 0.5`) keeps each coin invested through normal bull-market consolidations while still exiting into bills during sustained downtrends, eliminates cross-coin entry/exit rebalancing, cuts turnover sharply, and raises net Sharpe above both `crypto-range-breakout` (`+0.98`) and the `1/N` benchmark (`+1.02`).

## The mechanism

In an asset class without cash-flow anchors, price breakouts into the upper half of a multi-month range reflect sustained capital inflows, retail attention, and institutional trend following, whereas declines into the lower half of the range mark regime shifts into deleveraging bear markets (Hong and Stein 1999; Liu and Tsyvinski 2021). Measuring a coin's normalized position inside its 60-day Donchian channel,

$$b_t = \frac{(P_t - L_{60,t}) - (H_{60,t} - P_t)}{H_{60,t} - L_{60,t}} = 2 \cdot \frac{P_t - (H_{60,t} + L_{60,t})/2}{H_{60,t} - L_{60,t}} \in [-1, +1],$$

captures whether price remains in the upper half of its 60-day range ($b_t > 0$) without requiring a new 60-day high every 10 days. Smoothing $b_t$ over Carver's preset $N / 4 = 15$ daily bars filters single-day boundary whipsaws around the channel midpoint without introducing a tuned parameter. Capping each coin at 50% (`cap: 0.5`) isolates BTC and ETH into independent sleeves so one coin's entry or exit never forces trades in the other.

Who loses to it: buy-and-hold crypto investors who endure 80%+ bear-market drawdowns, and counter-trend sellers who fade new-range strength too early.

There are two clear risks that could defeat the thesis:

- **Smoothing lag in choppy post-2022 markets.** As seen in `crypto-momentum-90d-smoothed`, a 15-day mean delays exits after sudden crypto crashes and delays re-entries after V-shaped rebounds, which can surrender gross return faster than it saves costs.
- **Daily drift rebalancing and Coinbase fee drag.** Even with `cap: 0.5`, rebalancing daily when both coins are held still trims daily relative drift between BTC and ETH at Coinbase Advanced US Intro's `0.9%` taker fee plus range-estimated spread, and the grammar has no stateful no-trade band (#1429, #1640).

## The sources

- **Main source:** Robert Carver (2023), *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames*, Harriman House, published `2023-04-18` (reviewed in `docs/literature/advanced-futures-trading-strategies.md`), together with Carver's open-source breakout methodology (*Systematic Trading*, 2015, `docs/literature/systematic-trading-carver.md`, and his blog post *"A simple breakout trading rule (pysystemtrade)"*), which defines the midpoint-centered Donchian channel breakout forecast, the preset `N / 4` smoothing horizon, and the one-third trading-speed cost ceiling. The book's exact dataset end date is not stated in the review, so the spec records `published: 2023-04-18` and no `sample_end`. The entire period after `2023-04-18` is out of sample.
- **Parent family source:** William Brock, Josef Lakonishok and Blake LeBaron (1992), *Simple technical trading rules and the stochastic properties of stock returns*, *Journal of Finance* 47(5), 1731–1764 (literature issue #1269), from which `crypto-range-breakout` took the trading range breakout family and the 60-day lookback channel.
- **Related crypto breakout study:** Carlo Zarattini, Alberto Pagani and Andrea Barbon (2025), *Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins* (SSRN, April 2025; sample to mid-March 2025), which examines Donchian channel trend-following across Bitcoin and altcoins. Only its title, authors, and dates were verified via search; its text was not read, so no parameters are taken from it and a literature issue will be opened.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, daily bars from `coinbase-exchange` (regulated spot venue, `coinbase-advanced-us` Intro fees).
- **Horizon:** `daily`, matching the draw and `crypto-range-breakout`.
- **Family:** `family: crypto-range-breakout` (trial 2 of 2).
- **Parameters (none tuned):**
  - `channel: 60` (unchanged from `crypto-range-breakout`)
  - `smooth: 15` (Carver's preset $N / 4 = 60 / 4$)
  - `zero: 0` (neutral channel midpoint)
  - `half: 0.5` (independent half-book cap per coin)
- **High and low over `channel` bars:** Because the grammar has `min` and `difference` but no `max`, $L_{60} = \min(\text{price}, \text{channel})$ and $H_{60} = \text{difference}(\$zero, \min(\text{difference}(\$zero, \text{price}), \text{channel}))$.
- **Condition (`when`):** Hold each coin long when the 15-day mean of its normalized 60-day Donchian channel position is strictly positive:
  ```text
  mean(
    ratio(
      difference(
        difference(price, min(price, channel)),
        difference(difference($zero, min(difference($zero, price), channel)), price)
      ),
      difference(
        difference($zero, min(difference($zero, price), channel)),
        min(price, channel)
      )
    ),
    smooth
  ) > $zero
  ```
- **Score:** `price` (unused under `weights: equal`, matching `crypto-range-breakout`).
- **Sizing:** `weights: equal`, `side: long`, `cap: half`. Both coins qualifying -> 50% BTC, 50% ETH; one coin qualifying -> 50% in that coin, 50% in `DTB3` bills; neither qualifying -> 100% `DTB3` bills.
- **Benchmark:** Default `1/N` of `BTC-USD` and `ETH-USD` held long (competitor `BTC-USD`).

## The result expected, and what refutes it

- **Expected:**
  - Daily turnover falls sharply below `crypto-range-breakout`'s `4.86%` a day (target below `1.5%` a day), substantially reducing transaction-cost drag toward or below Carver's one-third trading-speed limit.
  - Time in market rises from `38.3%` into roughly `50%–65%`, recovering trend capture during multi-week bull consolidations.
  - Net Sharpe ratio exceeds both `crypto-range-breakout` (`+0.98`) and the `1/N` benchmark (`+1.02`), with max drawdown remaining materially better than `1/N`'s `−88.7%`, and positive risk-adjusted performance holding after `2023-04-18`.
- **Refuted if:**
  - Net Sharpe ratio is at or below `crypto-range-breakout`'s `+0.98` or fails to exceed `1/N`'s `+1.02`, or
  - Daily turnover fails to fall below `crypto-range-breakout`'s `4.86%`, or
  - Deflated Sharpe ratio over the 2-trial family falls below `0.95`.

## The test

`uv run python scripts/backtest.py crypto-range-breakout-channel --family`, on regulated Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD` (from each coin's listing), from 2015-10-03 to 2026-12-06 (4,083 daily periods; 14 days later than `crypto-range-breakout` because the 15-day mean needs 74 daily closes). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`). Fills pay Coinbase Advanced US Intro fees (`0.9%` taker) plus half the daily range-estimated spread (#1175), and UK tax applies. The benchmark is `1/N` of the two coins held long, and `BTC-USD` buy-and-hold is the competitor. Both family members were rerun and verified on other hardware with `scripts/verify_backtests.py`.

## The result

**Candidate**, and the core thesis held on the full sample (with an important caveat after Carver's 2023 publication). The record is `backtests/crypto-range-breakout-channel.json`.

| Metric | `crypto-range-breakout-channel` (net) | `crypto-range-breakout` (net, rerun) | `1/N` held | `BTC-USD` held |
| --- | --- | --- | --- | --- |
| Return a year | +56.6% | +46.9% | +58.1% | +60.1% |
| Total return | +14,917% | +7,366% | — | +19,141% |
| Volatility | 50.9% | 49.5% | — | 66.9% |
| Sharpe ratio | +1.09 | +0.98 | +1.00 | +1.01 |
| Sortino ratio | +1.64 | +1.54 | — | +1.49 |
| Max drawdown | −60.6% | −63.5% | −88.7% | −83.8% |
| Turnover a day | 2.02% | 4.86% | — | — |
| Costs' share of gross Sharpe | 17% (pass) | 35% (fail) | — | — |
| Mean gross exposure | 51.9% | 38.1% | 100% | 100% |
| Time in market | 63.0% | 38.3% | 100% | 100% |
| DSR (2 trials) | 1.000 | 0.999 | — | — |

The `1/N` and `BTC-USD` columns are over this unit's span (`2015-10-03` to `2026-12-06`). Both `crypto-range-breakout-channel` and `crypto-range-breakout` figures come from the `--family` rerun on the same Coinbase Exchange data through `2026-12-06` under the updated `#1873` trading-speed calculation.

- **Checks:** Look-ahead oracle, DSR (`1.000` vs `0.95` over 2 trials), StepM (rejects zero alpha at 10% FWER), position (`51.92%` mean gross exposure), risk-free rate, tax, survivorship, regulated venues, crisis windows, and **trading speed (`17%` of gross Sharpe, within Carver's one-third limit)** all passed. `excess after costs and tax` failed (`−0.000439` a period against unscaled buy-and-hold, where the strategy carries `51.9%` exposure vs `100%`), while `excess over exposure-matched buy and hold` was strongly positive (`+0.000612` a day). FF5 + momentum annualised alpha is `+52.4% ± 16.5%` (`R² = 0.034`).
- **Did the thesis hold? Mostly yes, with a post-2023 caveat.** Every full-sample prediction held:
  - Daily turnover dropped 58% from `4.86%` to `2.02%` (slightly above the pre-test `1.5%` target because of daily 50/50 drift rebalancing), cutting cumulative costs from `203.0` to `98.9` and bringing trading speed cleanly inside Carver's limit (`17%` vs `crypto-range-breakout`'s `35%` on the `#1873` rerun).
  - Time in market rose from `38.3%` to `63.0%` (inside the pre-test `50%–65%` range).
  - Net Sharpe rose `+0.11` over `crypto-range-breakout` (`+1.09` vs `+0.98`) and beat both `1/N` (`+1.00`) and `BTC-USD` (`+1.01`), adding `+9.7` percentage points a year of net compound return (`+56.6%` vs `+46.9%`) while further trimming max drawdown (`−60.6%` vs `−63.5%`, and 28 points shallower than `1/N`'s `−88.7%`).
- **After the source (Carver 2023, `2023-04-18`):** The `after the source` check warned. Across the 1,328 days after `2023-04-18`, net Sharpe was `+0.34` against the `BTC-USD` buy-and-hold benchmark's `+0.48` (mean excess `−0.030%` a day), compared with `+1.40` against `+1.24` before `2023-04-18` (2,755 days).

### Pre-cost signal and turnover decomposition

Evaluating each coin's signal directly on the cached Coinbase Exchange daily closes (using day $d-1$'s close to hold day $d \to d+1$, matching the harness) explains both why the revision beat its parent net of costs and why post-2023 net Sharpe lagged `BTC-USD`:

| Coin & span | Channel ON mean (`t`, cond. SR) | Channel OFF mean (`t`, cond. SR) | Channel flips (vs parent) | Channel gross sleeve SR | Parent gross sleeve SR | Coin buy-and-hold SR |
| --- | --- | --- | --- | --- | --- | --- |
| `BTC-USD`, full | `+28.3 bps/d` (`+3.88`, `+1.54`) | `+7.1 bps/d` (`+0.85`, `+0.39`) | 66 (vs 110) | `+1.16` | `+1.20` | `+1.04` |
| `ETH-USD`, full | `+45.6 bps/d` (`+3.91`, `+1.70`) | `+1.4 bps/d` (`+0.14`, `+0.06`) | 50 (vs 104) | `+1.21` | `+1.35` | `+0.96` |
| `BTC-USD`, pre-2023-04-18 | `+37.2 bps/d` (`+3.74`, `+1.81`) | `+9.7 bps/d` (`+0.86`, `+0.48`) | 43 (vs 75) | `+1.36` | `+1.39` | `+1.24` |
| `ETH-USD`, pre-2023-04-18 | `+64.2 bps/d` (`+3.86`, `+2.08`) | `+5.3 bps/d` (`+0.38`, `+0.21`) | 31 (vs 63) | `+1.48` | `+1.67` | `+1.26` |
| `BTC-USD`, post-2023-04-18 | `+9.7 bps/d` (`+1.12`, `+0.78`) | `+1.8 bps/d` (`+0.16`, `+0.13`) | 23 (vs 35) | `+0.59` | `+0.65` | `+0.48` |
| `ETH-USD`, post-2023-04-18 | `+10.6 bps/d` (`+0.88`, `+0.65`) | `−5.5 bps/d` (`−0.40`, `−0.29`) | 19 (vs 41) | `+0.46` | `+0.44` | `+0.15` |

Two findings stand out:

1. **Cost efficiency drove the net win over `crypto-range-breakout`.** Before costs, the parent's sharper 10-day post-high rule had slightly higher gross sleeve Sharpe (`+1.20` BTC / `+1.35` ETH vs `+1.16` / `+1.21`), because fresh 60-day highs capture strong short-term bursts. Yet the parent flipped nearly twice as often (`214` vs `116` total sleeve flips) and had no `cap: 0.5`, causing `4.86%` daily turnover. Cutting turnover by 58% preserved 83% of gross Sharpe after Coinbase fees and range-estimated spreads, turning a slightly lower gross signal into a clearly superior net strategy.
2. **Post-2023 gross separation still held on both coins, but fees and `ETH-USD` drag lowered net Sharpe.** After `2023-04-18`, the smoothed channel beat buy-and-hold gross on both `BTC-USD` (`+0.59` vs `+0.48`) and `ETH-USD` (`+0.46` vs `+0.15`, avoiding `−5.5 bps/d` during ETH downtrends). Net of Coinbase Advanced US Intro fees, daily drift rebalancing, and range-estimated spreads, the combined 50/50 book earned `+0.34` net against `BTC-USD`'s `+0.48`. Moreover, the `116` signal flips across 4,083 days at 50% sleeve weight account for only `1.42%` daily turnover; the remaining `0.60%` a day (~30% of all turnover) is daily drift rebalancing back to 50% whenever both coins are held.

## Its family's trials (2026-12-07, #1256)

This revision makes `family: crypto-range-breakout` two trials. Rerunning `crypto-range-breakout` via `--family` updated its record to 2 trials (`DSR 0.999`, Sharpe `+0.98`, trading speed `35%` under `#1873`). Its verdict stays `candidate`, so its write-up stays unchanged.

## What it had to do without

- **A no-trade band for daily weight drift (#1640, #1429).** About 30% of remaining turnover (`0.60%`/day out of `2.02%`/day) comes from rebalancing small daily weight drifts back to 50% when both coins are held, each paying Coinbase Intro taker fees plus half the daily range-estimated spread. A drift tolerance band or weekly rebalancing would remove most of that drag.
- **Quoted Coinbase bid-ask spreads (#1175).** Spreads remain estimated from daily high-low ranges rather than quoted order-book spreads (`wanted: crypto-quoted-spreads`).
- **A broader survivorship-free coin universe (#663).** Both `BTC-USD` and `ETH-USD` are long-term survivors on Coinbase Exchange.

## Literature

- Opened #2135: Zarattini, Pagani and Barbon (2025), *Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins* (SSRN, April 2025).
- Already covered: Carver (2023) in `docs/literature/advanced-futures-trading-strategies.md`; Carver (2015) in `docs/literature/systematic-trading-carver.md`; Brock, Lakonishok and LeBaron (1992) in #1269.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0006 a period, and its mean excess is -0.000624 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
