# Daily 160-day smoothed Donchian channel breakout across fifteen commodity futures

Draw `draw-1207175219`: an explore draw for a daily strategy in the futures market. The draw suggested `MGC`, `NG`, `KC`, `CT`, and `HO` on `yahoo-finance`. Only three daily futures strategies exist in the registry (`es-vol-target`, `soybean-hedging-pressure`, and long-only `futures-dual-ma-trend` on five contracts), and none tests a daily long/short breakout rule across a broad multi-sector commodity futures cross-section covering energy and softs. This thesis was written and committed before any test.

## In brief

- **Claim:** A daily 160-day smoothed Donchian breakout across fifteen commodity futures captures multi-month physical trends on both sides and beats Treasury bills.
- **Rule:** Each day, hold fifteen commodity futures long or short in equal shares by the sign of their 40-day smoothed 160-day channel position.
- **Result:** Return −10.2% a year against bills' +2.1% from 1998 to 2026 (Sharpe −0.67, drawdown 97%); rejected.

## The claim

Across fifteen regulated physical commodity futures spanning all five commodity sectors — energy (`NG`, `HO`), metals (`GC`, `SI`, `HG`, `PL`), grains (`ZC`, `ZW`, `ZS`), livestock (`LE`, `HE`), and softs (`KC`, `SB`, `CT`, `CC`) — Robert Carver's (2023) daily 160-day smoothed Donchian channel breakout (`N = 160`, smoothing window `N / 4 = 40`), held long when the smoothed channel position is positive and short when it is negative in equal notional shares, captures persistent multi-month physical supply-and-demand trends on both sides of the market and earns a positive net excess return after costs over three-month US Treasury bills (`benchmark: cash`), while keeping trading costs inside Carver's one-third trading-speed limit.

## The mechanism

Physical commodity prices adjust slowly to supply-and-demand shocks because production, storage, and consumption are physically constrained (Szakmary, Shen & Sharma 2010; Hurst, Ooi & Pedersen 2017; Carver 2023):

- **Slow physical supply responses and multi-month regimes.** Droughts, frosts, planting decisions (`ZC`, `ZW`, `ZS`, `KC`, `SB`, `CT`, `CC`), livestock herd-rebuilding cycles (`LE`, `HE`), industrial metal capex cycles (`HG`, `PL`), and heating/cooling inventory imbalances (`NG`, `HO`) unfold over quarters rather than days. Commercial producers and consumers hedge incrementally along those cycles, creating medium-term serial correlation in both rising and falling markets.
- **Why both long and short (`side: sign`).** Unlike equities, physical commodities have no structural earnings-growth drift and frequently enter protracted bear markets after supply spikes or bumper harvests. The registry's earlier daily trend test (`futures-dual-ma-trend`) held long only across five contracts and sat idle during bear trends; a symmetric long/short breakout rule can profit from multi-month supply gluts as well as shortages.
- **Why a 160-day smoothed Donchian channel with equal weights (`weights: equal`).** Carver's (2023) breakout rule scores each contract by its normalized position relative to the midpoint of its trailing $N$-day high–low channel, smoothed over $N / 4$ days. Using the medium-slow `N = 160`, `smooth = 40` speed (rather than fast 10–40 day channels) filters short-horizon weather and inventory noise so signals flip only a few times per contract per year. Equal notional weights ($\pm 1/15 \approx 6.67\%$ per contract) eliminate the daily `inverse_volatility` weight-drift rebalancing churn that drove 1.3%/day turnover and 146% cost-to-gross-Sharpe drag in `futures-dual-ma-trend`.

Those who lose to the rule are commercial hedgers paying an insurance premium to lock in prices during supply-demand imbalances, and mean-reversion traders who fade breakouts before physical inventories rebalance.

There are four clear reasons why this test could fail:

- **Unadjusted Yahoo Finance continuous front-month rolls (#464).** Yahoo's `=F` series splice successive front-month contracts without back-adjustment on an unstated day. Contango and backwardation roll gaps — especially large in `NG`, `HO`, `HE`, and softs — inject artificial price jumps directly into both the 160-day high–low channel and the realised daily returns.
- **Range-estimated spreads on volatile daily commodities (#1175).** None of the fifteen contracts has a quoted spread in the registry, so the harness estimates spreads from daily high–low ranges. On volatile contracts such as `NG`, `KC`, `CC`, and `HE`, range-estimated spreads overstate true CME/ICE execution costs and may erode or wipe out a modest trend edge even at slow 160-day turnover.
- **Equal notional weights without volatility scaling.** Unlike Carver's (2023) volatility-targeted sizing, equal notional shares allocate equal dollars to volatile `NG` and calmer `GC`, allowing high-volatility energy and softs contracts to dominate portfolio variance and drawdowns.
- **Marshall, Cahan & Cahan (2008) null hypothesis and post-publication crowding.** Marshall et al. (2008) found that daily technical rules across fifteen commodity futures failed data-snooping tests once tested rigorously, and institutional CTA trend-following capacity has grown dramatically since 2010.

## The sources

- **Main source:** Robert Carver (2023), *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames*, Harriman House, published **2023-04-18** (reviewed in `docs/literature/advanced-futures-trading-strategies.md`). Defines the stateless smoothed Donchian channel breakout rule ($\text{raw}_N = (P - \text{mid}_N) / (\max_N - \min_N)$, smoothed over $N / 4$ days, with `N = 160`, `smooth = 40` as a canonical slow speed) and the one-third cost-to-gross-Sharpe trading-speed limit. The book does not state a single exact sample end date across its 102 instruments, so the spec records `published: 2023-04-18` (as in `crypto-range-breakout-channel`) and leaves `sample_end` unset.
- **Commodity channel-breakout literature:** Andrew C. Szakmary, Qian Shen, and Subhash C. Sharma (2010), "Trend-following trading strategies in commodity futures: A re-examination", *Journal of Banking & Finance* 34(2), 409–426 (open literature issue #1268; daily dual moving-average and channel breakout rules across 28 commodity futures, 1959–2007); and Ben R. Marshall, Rochester H. Cahan, and Jared M. Cahan (2008), "Can commodity futures be profitably traded with quantitative market timing strategies?", *Journal of Banking & Finance* 32(9), 1810–1819 (open literature issue #1295; daily technical rules across 15 commodity futures).
- **Long-horizon trend context:** Brian Hurst, Yao Hua Ooi, and Lasse Heje Pedersen (2017), "A century of evidence on trend-following investing", *Journal of Portfolio Management* 44(1), 15–29 (reviewed in `docs/literature/century-of-trend-following.md`).

## The exact rule

- **Tickers (15 regulated physical commodity futures):** `NG`, `HO` (energy); `GC`, `SI`, `HG`, `PL` (metals); `ZC`, `ZW`, `ZS` (grains); `LE`, `HE` (livestock); `KC`, `SB`, `CT`, `CC` (softs), on Yahoo Finance daily continuous front-month bars. Four of the draw's five suggested tickers (`NG`, `HO`, `KC`, `CT`) are included directly. `MGC` (micro gold) is omitted to avoid duplicating `GC` on the same COMEX gold underlying while keeping a 26-year daily history back to 2000 (Yahoo's `MGC=F` history begins only in 2024). `CL` (WTI crude oil) is omitted because Yahoo's `CL=F` series carries a negative close (`-37.63`) on 2020-04-20 (#1069), which distorts percentage returns and rolling price channels.
- **Horizon:** `daily` (checked once each trading day, filling at the close of day $d$ from bars closed through day $d - 1$).
- **Parameters (zero tuned parameters; fixed directly from Carver 2023 `breakout160`):**
  - `channel: 160` (trailing 160-day Donchian high–low channel)
  - `smooth: 40` ($N / 4 = 40$-day simple moving average smoothing of the channel position)
  - `zero: 0` (used to express rolling maximum as $-\min(-P, 160)$ in the grammar)
- **Score (`score`):** The 40-day simple moving average of the normalized 160-day Donchian channel midpoint position:
  $$\text{score}_t = \text{mean}\!\left(\frac{(P - \min_{160}(P)) - (\max_{160}(P) - P)}{\max_{160}(P) - \min_{160}(P)},\; 40\right)$$
  where $\max_{160}(P) = -\min_{160}(-P)$. The expression lies in $[-1, +1]$ (twice Carver's $[-0.5, +0.5]$ scaling, which has identical sign at every bar).
- **Sizing:** `weights: equal`, `side: sign` (no `when` filter; gross exposure 1.0, allocating $+1/15$ to every contract with $\text{score}_t > 0$ and $-1/15$ to every contract with $\text{score}_t < 0$).
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the strategy's symmetric long/short exposure with variable net commodity direction.

## The result expected, and what refutes it

- **Expected:**
  - Low turnover (under ~1.5% per day, far below frequent daily rules) and trading costs within Carver's one-third trading-speed limit.
  - Positive gross and net excess return over `cash` (`DTB3`) across the ~25-year sample (2001–2026), with a net Sharpe ratio around `+0.3` to `+0.6`, annualised volatility near 10%–14% from cross-sector diversification, and positive mean excess return both before and after Carver's `2023-04-18` publication date.
  - In a per-contract gross decomposition, days with $\text{score} > 0$ earn higher mean daily returns than days with $\text{score} < 0$ across a majority of the fifteen contracts and across multiple commodity sectors (not driven by a single metal or soft).
- **Refuted if:**
  - Mean excess return over `cash` (`DTB3`) after costs is at or below zero over the full sample, or DSR falls below `0.95` (over 1 trial), or
  - Trading costs exceed Carver's one-third trading-speed limit and consume the gross trend edge, or
  - Even before costs, the 160-day smoothed channel breakout fails to beat `cash` (`DTB3`) or shows negative directional spread (`long - short`) across most sectors, or turns negative out of sample after `2023-04-18`.

## The test

Before running the backtest, `max(of, window)` was added to the rule grammar in its own PR (#2167) so `max(price, channel)` slices directly in C alongside `min(price, channel)` rather than evaluating `-min(-price, channel)` recursively at every smoothing offset. That leaves the mathematical rule identical to the pre-test thesis without needing a `zero` parameter.

`uv run python scripts/backtest.py commodity-futures-breakout-160`, one trial, on Yahoo Finance daily continuous front-month bars for `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT`, and `CC` from 1998-08-18 to 2026-12-07 (7,131 trading days, 28.3 years), rebalancing daily. Platinum (`PL`) begins on 1997-10-29 and is the first contract ready after its 199-bar warm-up on 1998-08-18; the remaining fourteen contracts enter between late 2000 and late 2001 as their Yahoo series start in 2000–2001. Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR commissions, default `0.20%/yr` short borrow fees (#554), and half the daily range-estimated spread (#1175). Because the rule holds short positions, the harness reports returns before tax. Cross-hardware parity was verified on Modal with `scripts/verify_backtests.py commodity-futures-breakout-160`.

## The result

**Rejected.** The thesis is refuted both before and after transaction costs. The record is `backtests/commodity-futures-breakout-160.json`.

| Metric | Strategy, net (before tax) | Cash benchmark (`DTB3`) |
| --- | --- | --- |
| Total return | −95.3% | +81.9% |
| Return a year | −10.2% | +2.1% |
| Volatility | 16.9% | 0.2% |
| Sharpe ratio | −0.67 | — |
| Sortino ratio | −0.91 | — |
| Max drawdown | −96.7% | −0.0% |
| Turnover a day | 3.04% | — |
| Mean gross exposure | 99.96% | — |
| Time in market | 100.0% | — |
| DSR (1 trial) | 0.000 | — |

- **Checks:** Look-ahead oracle, position (`99.96%` mean gross exposure), risk-free rate (`DTB3`), survivorship (not applicable for fixed tickers), regulated venues, and crisis windows (LTCM/Russia, GFC, Covid) passed. Every performance gating check failed: **DSR `0.000`** (against `0.95` over 1 trial), **StepM** failed to reject zero alpha at 10% FWER, and **excess after costs** was `−0.000452` a day against `DTB3` (and `−0.000705` a day against exposure-matched buy-and-hold). **Trading speed** failed decisively: cumulative costs (`106.5%` of starting capital) consumed **`664%`** of gross Sharpe, far past Carver's one-third limit. The run also flagged unadjusted futures rolls (#464), default short borrow fees (#554), heavy left tails (Hill lower tail exponent `2.77 ± 0.15`, #455), missing-day/data-quality warnings on all 15 contracts, and 525 >4σ daily moves across the 15 series. FF5 + momentum annualised alpha was `−11.7% ± 2.5%` (`R² = 0.013`, with a modest positive `Mom` loading of `+0.103 ± 0.020`).
- **After the source (Carver 2023, `published: 2023-04-18`):** The strategy failed on both sides of the publication cutoff. Before `2023-04-18` (6,215 days), net Sharpe was `−0.52` against bills' `+11.42` (mean excess `−0.043%/day`); after `2023-04-18` (916 days), net Sharpe deteriorated to `−0.97` against bills' `+25.45` (mean excess `−0.061%/day`).

**Gross per-contract and per-sector decomposition (before costs).** Separating each contract's daily close-to-close gross returns into long (`score > 0`) versus short (`score < 0`) regimes shows that the rule failed **before** transaction costs:

| Contract | Sector | Start | Flips/yr | `score > 0` mean (ann.) | `score < 0` underlying mean (ann.) | Spread `L − S` (bps/d) | Welch `t` | Gross SR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `NG` | Energy | 2000-08-30 | 1.77 | +10.15% | +23.31% | −5.22 | −0.53 | −0.16 |
| `HO` | Energy | 2000-09-01 | 1.69 | +21.94% | +1.77% | +8.00 | +1.33 | +0.31 |
| `GC` | Metals | 2000-08-30 | 1.62 | +13.66% | +8.58% | +2.02 | +0.65 | +0.36 |
| `SI` | Metals | 2000-08-30 | 2.36 | +15.18% | +14.60% | +0.23 | +0.04 | +0.04 |
| `HG` | Metals | 2000-08-30 | 1.85 | +12.70% | +10.59% | +0.84 | +0.19 | +0.12 |
| `PL` | Metals | 1997-10-29 | 1.96 | +6.81% | +13.61% | −2.70 | −0.56 | −0.10 |
| `ZC` | Grains | 2000-07-17 | 1.97 | +1.48% | +12.04% | −4.19 | −0.92 | −0.22 |
| `ZW` | Grains | 2000-07-17 | 1.61 | +7.29% | +9.23% | −0.77 | −0.15 | −0.06 |
| `ZS` | Grains | 2000-09-15 | 1.69 | +8.31% | +5.54% | +1.10 | +0.28 | +0.05 |
| `LE` | Livestock | 2001-03-01 | 1.93 | +0.74% | +17.11% | −6.50 | −2.09 | −0.31 |
| `HE` | Livestock | 2000-12-15 | 2.19 | −10.12% | +23.09% | −13.18 | −2.23 | −0.45 |
| `KC` | Softs | 2000-01-03 | 1.85 | +9.80% | +10.19% | −0.16 | −0.03 | −0.04 |
| `SB` | Softs | 2000-03-01 | 1.55 | +10.07% | +5.50% | +1.81 | +0.36 | +0.05 |
| `CT` | Softs | 2000-01-03 | 1.42 | +9.71% | +1.65% | +3.20 | +0.69 | +0.14 |
| `CC` | Softs | 2000-01-03 | 2.42 | +9.75% | +17.40% | −3.04 | −0.56 | −0.11 |

By sector before costs: **Energy** (`L − S = +1.13` bps/d, `t = +0.20`, strategy `+0.99%/yr`), **Metals** (`+0.02` bps/d, `t = +0.01`, `+1.95%/yr`), **Softs** (`+0.44` bps/d, `t = +0.17`, `+0.17%/yr`), **Grains** (`−1.29` bps/d, `t = −0.49`, `−2.31%/yr`), and **Livestock** (`−9.76` bps/d, `t = −2.87`, `−11.33%/yr`). Across the full equal-weight book before costs, the strategy lost **`−1.90%/yr`** (`−42.0%` total, vol `16.9%`, Sharpe `−0.02`, max DD `−69.1%`; `−1.89%/yr`, vol `11.1%`, Sharpe `−0.12` after July 2001 when all 15 contracts are active).

**Sub-period breakdown (gross vs. net vs. bills):**

| Span | Days | Avg. active contracts | Gross return/yr (excess SR) | Net return/yr (excess SR) | Bills/yr |
| --- | --- | --- | --- | --- | --- |
| 1998-08 to 2001-06 (`PL` ramp) | 721 | 2.0 | −2.02% (+0.06) | −2.49% (+0.05) | +5.17% |
| 2001-07 to 2007-12 (Szakmary era) | 1,646 | 14.4 | −0.92% (−0.32) | −7.84% (−1.11) | +2.76% |
| 2008-01 to 2015-12 (GFC & post-GFC) | 2,015 | 14.9 | +0.04% (+0.05) | −9.91% (−0.76) | +0.25% |
| 2016-01 to 2023-04-18 (pre-Carver) | 1,833 | 15.0 | −5.76% (−0.65) | −15.22% (−1.66) | +1.26% |
| 2023-04-19 to 2026-12 (post-Carver) | 916 | 15.0 | +0.08% (−0.35) | −10.79% (−1.37) | +4.64% |

Three distinct mechanisms explain the failure:

1. **Every single commodity had a positive underlying return during `score < 0` (short) regimes.** Post-2001-07, the long sleeve (`51.4%` of active contract-days) contributed **`+4.79%/yr`** gross arithmetic return, while the short sleeve (`48.6%` of active contract-days) lost **`−6.08%/yr`**, yielding `−1.29%/yr` combined before costs. On Yahoo Finance's unadjusted front-month `=F` series (#464), bear markets (`score < 0`) coincide with supply gluts and **steep contango** ($F_2 > F_1$). When the front contract expires, the unadjusted splice jumps up from $F_1$ to $F_2$, injecting repeated artificial positive return spikes right when the strategy is short — reversing the true positive contango roll yield a real short futures holder earns into a systematic phantom loss (most extreme in `NG` at `+23.31%/yr` underlying during short signals, `HE` at `+23.09%/yr`, `LE` at `+17.11%/yr`, and `CC` at `+17.40%/yr`).
2. **Livestock and grains anti-trended at the slow 160-day horizon.** Echoing `futures-dual-ma-trend`, slow breakout signals on `HE` (`t = −2.23`), `LE` (`t = −2.09`), and `ZC` (`t = −0.92`) entered short near cyclical supply troughs and got caught in sharp mean-reverting rebounds.
3. **Daily rebalancing costs compounded the gross loss by ~8.3%/yr.** Although individual signals flipped only `1.42`–`2.42` times per year (`1.84`/yr mean), each sign reversal from `+1/15` to `−1/15` trades `13.3%` of the book (and `200%` during `PL`'s 1998–2000 single-contract ramp), which combined with daily equal-weight drift rebalancing produced `3.04%/day` turnover. Under Yahoo range-estimated spreads (#1175) and default `0.20%/yr` short borrow fees (#554), friction erased `106.5%` of starting capital (`664%` of gross Sharpe).

**The thesis did not hold.** Every pre-test refutation condition triggered: net mean excess return over bills was deeply negative (`−0.000452`/day), DSR was `0.000`, costs (`664%` of gross Sharpe) blew past Carver's one-third limit, gross returns trailed bills in every sub-period, and post-publication returns after `2023-04-18` were negative (`−10.79%/yr` net, Sharpe `−0.97`).

## What it had to do without

- **Back-adjusted continuous futures with stated rolls (#464).** Yahoo's unadjusted front-month splices corrupt both the 160-day channel and realised short returns whenever a market is in contango. A clean test of Carver's or Szakmary et al.'s long/short breakout rule cannot be run on unadjusted front-month series.
- **Quoted CME/ICE bid-ask spreads (#1175).** Daily high–low range estimates inflate transaction costs on volatile commodities (`NG`, `HE`, `KC`, `CC`).
- **Futures-specific short carry and tax treatment.** The harness applies equity-style `0.20%/yr` borrow fees (#554) and leaves short strategies before tax, whereas real futures short positions post margin rather than borrowing shares.
- **Aligned cross-section start and volatility-targeted sizing.** Starting when `PL` alone was ready left a 1–2 contract portfolio during 1998–2000 (inflating full-sample volatility from `11.1%` post-2001 to `16.9%`), and equal notional weights omitted Carver's volatility scaling (and `CL` was omitted due to its negative 2020-04-20 close, #1069).

## Datasets that would make it better

Recorded under `wanted` in `registry/strategies/commodity-futures-breakout-160.yaml`:

- **`norgate-futures`** (Norgate Data, paid, about USD 270/yr, high impact): back-adjusted continuous commodity futures with stated roll schedules and expired contracts across all five sectors (including `CL`), removing the artificial contango roll jumps that broke the short sleeve here.
- **`databento-cme`** (Databento, paid, about USD 199/mo, high impact): historical top-of-book quoted bid-ask spreads and individual contract bars for CME, CBOT, NYMEX, and COMEX futures to replace range-estimated spreads.

## Literature issues

All cited sources are already covered in the repository: Carver (2023) in `docs/literature/advanced-futures-trading-strategies.md`, Hurst, Ooi & Pedersen (2017) in `docs/literature/century-of-trend-following.md`, Szakmary, Shen & Sharma (2010) in open issue #1268, and Marshall, Cahan & Cahan (2008) in open issue #1295. No new literature issues were opened.
