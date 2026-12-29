# REITs out only during a real-yield shock while jobless claims rise

Draw `draw-1229071313`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield-unpaid-rise`, and it is trial 4 in the `vnq-real-yield` family. This thesis was written before any test.

## What failed in `vnq-real-yield-unpaid-rise`

Three trials in the `vnq-real-yield` family have been rejected:

- **Trial 1 (`vnq-real-yield`):** left `VNQ` on any 20-day rise in the 10-year TIPS yield (`DFII10`). It held `VNQ` on half of the days, lost 125% of its pre-cost Sharpe ratio to switching costs, and earned less than buy-and-hold.
- **Trial 2 (`vnq-real-yield-shock-band`):** held `VNQ` by default and moved to bills only after a 126-bar rise of more than 0.5 percentage points in `DFII10`, returning when the 126-bar change fell back to zero or below (or after 126 bars past the shock). That fixed the trading costs (3% of pre-cost Sharpe), raised the net Sharpe ratio to +0.58 against +0.37 for `VNQ`, and cut max drawdown from 73.5% to 42.5%. Yet it was rejected: `VNQ` still beat bills in 8 of its 14 spells in bills, its monthly Sharpe excess had p = 0.21, and its deflated Sharpe ratio was 0.877 over 3 trials.
- **Trial 3 (`vnq-real-yield-unpaid-rise`):** dropped the 0.5-point shock band and required a 6-month rise in smoothed `DFII10` together with a price downtrend in `VNQ` (21-day mean below 200-day mean). It failed worse than Trial 2 (net Sharpe +0.28 against +0.33, `VNQ` beat bills in 17 of 20 spells). Reading `VNQ`'s own moving average did not separate growth-driven rate rises from stagflationary ones; it only confirmed that `VNQ` had already fallen, exiting late and missing rebounds.

Trial 3's write-up noted that a next trial in this family should drop the price trend and instead test a measure of economic growth that does not read the price of `VNQ`.

## The claim

A large real-yield shock hurts equity REITs when the real economy is weakening, because falling tenant demand prevents rents from rising to offset higher financing costs. Initial claims for unemployment insurance (`ICSA`) measure labor-market weakening directly each week without reading `VNQ`'s price.

Hold `VNQ` by default. Move to three-month Treasury bills only while both of these hold:

1. A real-yield shock is active under Trial 2's hysteresis band: `DFII10` rose by more than 0.5 percentage points over 126 daily bars, and has not yet fallen back to or below its level 126 bars earlier (with a 126-bar memory cap).
2. The 4-week average of US initial jobless claims (`ICSA`, point-in-time ALFRED vintages) is above its 26-week average.

This rule keeps Trial 2's low turnover and shock filter while avoiding false exits during healthy expansions when real yields rise alongside a strong labor market. It earns a higher Sharpe ratio after costs and tax than buy-and-hold `VNQ`, with a smaller maximum drawdown, and `VNQ` loses to bills in more than half of the rule's spells in bills.

## The mechanism

A REIT's value is its net operating income divided by a capitalisation rate, levered through property debt. A rapid rise of more than 0.5 percentage points in the 10-year real yield raises both the discount rate and refinancing costs faster than multi-year leases can reset.

Whether that shock destroys equity value depends on the macro backdrop. When the labor market is strong and initial jobless claims are falling or below their six-month average, occupancy and rent growth stay firm, so rising cash flows offset part of the higher real rate. When initial jobless claims are rising above their six-month average, layoffs are picking up and demand for commercial and residential space is softening; landlords cannot pass higher real rates through to tenants, and credit lenders tighten terms at the same time.

Because commercial leases, property appraisals, and REIT debt maturities reprice over quarters rather than days, the squeeze can persist for months once both a real-yield shock and labor-market softening are underway. The investors who lose to this rule are buy-and-hold REIT holders who stay fully invested for dividend income through simultaneous real-rate shocks and labor-market deterioration.

The main risk to the thesis is timing lag: weekly jobless claims report layoffs after financial markets have already repriced growth expectations, or a pure valuation shock (like an inflation-driven tightening cycle with a tight labor market) can hit REITs before claims rise above their 26-week mean.

## The sources

- **Main source:** Reid, B. (2018-04-25). *For Real Estate, All Rate Rises Are Not Created Equal.* MSCI. <https://www.msci.com/research-and-insights/blog-post/for-real-estate-all-rate-rises-are-not-created-equal> (literature issue #4747). It argues that the macroeconomic fundamentals driving interest rates determine whether listed REITs rise or fall during rate hikes: rate rises with strong growth support REITs, whereas rate rises with weak growth hurt them. The post presents model scenarios with no sample end date, so the spec sets `published: 2018-04-25` and the harness splits the backtest there. The post proposes no trading rule; pairing the real-yield shock band with initial jobless claims is this thesis's own.
- **Pierzak (2025),** Nareit ([review](../../docs/literature/reits-rising-falling-rates.md), sample end `2024-12-31`, published `2025-02-21`): equity REITs posted positive four-quarter returns in 78.0% of rising-yield periods and 78.1% of falling-yield periods from 1992 to 2024, with severe losses concentrated in weak-growth regimes rather than rising-rate expansions.
- **Banati, van Hofwegen, Wander, and Tremblay (2015)** ([review](../../docs/literature/reit-interest-rate-risk.md), sample end `2014-12-31`): documents the equity-factor dominance and positive contemporaneous bond beta of equity REITs.
- **Internal prior units:** the `126`-bar, `0.5`-point real-yield shock band comes unchanged from `vnq-real-yield-shock-band` (which took `126` and `0.5` from `docs/tickers/DFII10.md`, `data_through: 2026-12-22`). The `4`-week versus `26`-week `ICSA` rule comes unchanged from `ief-jobless-claims-trend` and `ief-jobless-claims-easing`.

**What was known before the test.** The author read the full spell tables of `vnq-real-yield-shock-band` and `vnq-real-yield-unpaid-rise`, knew that `VNQ` fell sharply in 2008 and 2022 while `DFII10` spiked, and knew that `vnq-real-yield-shock-band` had a Sharpe ratio of +0.58 with 8 of 14 spells losing to `VNQ`. This carries hindsight beyond the four trials counted by the deflated Sharpe ratio.

## What the dependency graph says

The ticker report on `VNQ` (`docs/tickers/VNQ.md`, `data_through: 2026-12-24`) and the report on `DFII10` (`docs/tickers/DFII10.md`, `data_through: 2026-12-22`) both state that the latest dependency graph records no usable edge for either series. `registry/graphs/all.json` holds zero edges targeting `VNQ`. This thesis uses no graph edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10` (10-year TIPS yield, daily) and `ICSA` (initial claims for unemployment insurance, weekly), both read point-in-time from ALFRED vintages.
- **Horizon:** daily, from the draw.
- **Real-yield shock band:** let `shock_active` be `band(DFII10 - lag(DFII10, lookback), open=shock, close=passed, window=memory) > zero`, with `lookback: 126`, `shock: 0.5`, `passed: 0`, `memory: 126`, `zero: 0`.
- **Labor-market weakening:** let `claims_rising` be `mean(ICSA, claims_short) > mean(ICSA, claims_long)`, with `claims_short: 4` and `claims_long: 26`.
- **Out:** hold three-month Treasury bills while both `shock_active` and `claims_rising` are true.
- **In:** hold `VNQ` with the whole book on every other day (`not (shock_active and claims_rising)`).
- **Benchmark:** `VNQ` bought and held.
- **Family:** `vnq-real-yield`.

No parameter was tuned for this trial. Every window and threshold comes directly from `vnq-real-yield-shock-band` and `ief-jobless-claims-trend`.

## The result expected, and what refutes it

Expected: `VNQ` is held on 80% to 95% of days, with fewer than 15 spells in bills and costs taking less than 10% of pre-cost Sharpe. Requiring rising jobless claims filters out most of Trial 2's false exits during expansions, so `VNQ` earns less than bills in more than half of the spells in bills, net Sharpe after costs and tax exceeds buy-and-hold `VNQ`, and max drawdown stays below 50%.

Refuted if any of these holds:

- Net Sharpe ratio after costs and tax is at or below buy-and-hold `VNQ`.
- `VNQ` beats bills in half or more of the spells in bills.
- The rule stays in `VNQ` through major real-yield shocks (such as 2022) because claims lag, leaving drawdown or post-2018 performance no better than buy-and-hold `VNQ`.
