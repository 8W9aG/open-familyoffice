# Daily 160-day smoothed Donchian channel breakout across fifteen commodity futures

Draw `draw-1207175219`: an explore draw for a daily strategy in the futures market. The draw suggested `MGC`, `NG`, `KC`, `CT`, and `HO` on `yahoo-finance`. Only three daily futures strategies exist in the registry (`es-vol-target`, `soybean-hedging-pressure`, and long-only `futures-dual-ma-trend` on five contracts), and none tests a daily long/short breakout rule across a broad multi-sector commodity futures cross-section covering energy and softs. This thesis was written and committed before any test.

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
