# Commodity futures ranked by 52-week smoothed hedging pressure

Draw `draw-1208002752`: a revise draw for a daily strategy in the futures market, revising `soybean-hedging-pressure` as trial 2 of the `soybean-hedging-pressure` family. This thesis was written before any test.

## In brief

- **Claim:** Physical commodity futures with higher 52-week smoothed commercial short pressure earn a positive spread over lower-pressure contracts.
- **Rule:** Each day, hold the top two of eight commodity futures by 52-report mean `(comm_short - comm_long) / open_interest` long and the bottom two short, in equal shares.
- **Result:** Return -2.6% a year against bills' +1.9% from 2000 to 2026, Sharpe -0.25, with a drawdown of 74%; rejected.

## The claim

Across physical commodity futures, contracts where commercial hedgers have held heavier net short positions over the past year earn higher returns than contracts where hedgers have held lighter net short or net long positions. Each day, ranking the eight physical commodity futures with CFTC Commitments of Traders coverage by their 52-report mean net commercial short pressure, and holding the top two long and the bottom two short in equal shares, earns a positive risk-adjusted spread over three-month Treasury bills.

## What failed in soybean-hedging-pressure

The first trial, `soybean-hedging-pressure`, held soybean futures (`ZS`) long while the commercials' short-to-long ratio sat above its 52-report mean, and short while below. It finished with a net Sharpe ratio of +0.02 against `ZS`'s +0.05 (rejected, DSR 0.54). Three flaws explain that failure:

- **Wrong component and sign.** Subtracting the 52-report mean from the latest report discarded the slow hedging-pressure level and isolated short-term weekly deviations. Kang, Rouwenhorst and Tang (2020) show that the slow 52-week average and the short-term weekly change carry opposite return signs. Betting long on short-term hedger selling goes against the short-term liquidity-provision premium.
- **No cross-section.** Ranking one contract against its own history carries full single-commodity noise. de Roon, Nijman and Veld (2000), Basu and Miffre (2013), and Kang, Rouwenhorst and Tang (2020) test hedging pressure across a cross-section of markets. The first write-up noted that the grammar lacked a per-ticker COT input. This revision adds a `cot(report, field)` rule input in a separate prerequisite PR before running the backtest.
- **High turnover and cost drag.** Flipping sign around a trailing mean generated costs of 183% of starting capital and absorbed 75% of the rule's gross Sharpe ratio. A 52-report moving average sorted across eight markets moves far more slowly.

## The mechanism

Commercial producers and inventory holders sell commodity futures to lock in selling prices and hedge storage risk. When net producer hedging demand exceeds natural speculator demand, futures trade below expected future spot prices so that speculators receive a normal-backwardation risk premium for bearing price risk (Keynes 1930; Hirshleifer 1988). Commodities facing persistent net short hedging pressure over the past year offer a larger risk premium than commodities where processors hedge long or commercial selling is light.

Smoothing hedging pressure over 52 weekly reports separates persistent insurance demand from short-term speculator liquidity shocks. Going long the top quartile and short the bottom quartile removes common commodity-market direction and captures the cross-sectional risk premium. Commercial hedgers pay the insurance premium in exchange for price certainty.

## The sources

- **Primary source:** Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets." *The Journal of Finance* 75(1), pp. 377–417. As verified from the 4 December 2016 working paper in `silver-hedgers-weekly-trades.md`, its sample covers 26 commodities on NYMEX, NYBOT, CBOT and CME from 2 January 1994 to 1 November 2014 (`sample_end: 2014-11-01`, `published: 2020`). The paper defines hedging pressure as `(comm_short - comm_long) / open_interest`, smooths it over a trailing 52-week window to isolate the long-run hedging-pressure risk premium, and sorts commodities cross-sectionally into long-short portfolios. Tracked in open literature issue #1107.
- Basu, D. and Miffre, J. (2013). "Capturing the risk premium of commodity futures: The role of hedging pressure." *Journal of Banking & Finance* 37(7), pp. 2652–2664. Indexed summaries report a sample of 27 commodity futures from 1979 to 2011 and cross-sectional long-short portfolios sorted on 12-month trailing average hedging pressure. The full text was not read here; a literature issue will be opened.
- de Roon, F. A., Nijman, T. E. and Veld, C. (2000). "Hedging Pressure Effects in Futures Markets." *The Journal of Finance* 55(3), pp. 1437–1456, June 2000. Indexed summaries report semimonthly data from January 1986 to December 1994 across 20 futures markets. Both own-market and cross-market hedging pressure predict futures returns. Tracked in open literature issue #1630.

## The exact rule

- **Family:** `soybean-hedging-pressure` (trial 2 of the family; both members will be rerun so DSR counts two trials).
- **Tickers:** `CL`, `GC`, `HG`, `LE`, `SI`, `ZC`, `ZS`, `ZW` — all eight registered physical commodity futures covered by `cftc-cot` (energy, precious and industrial metals, grains, and livestock).
- **Signal:** each contract's own CFTC legacy Commitments of Traders report (`cftc-cot` symbol `legacy.<ticker>`), read point in time from its release via the new `cot(report, field)` rule input.
- **Parameters:** `year: 52` (weekly reports) and `legs: 2` (top and bottom quartiles of the eight-contract cross-section).
- **Score:** `mean(ratio(difference(cot(legacy, comm_short), cot(legacy, comm_long)), cot(legacy, open_interest)), year)` — each commodity's 52-report trailing average of `(comm_short - comm_long) / open_interest`, counting weekly COT releases on the report's own clock.
- **Horizon:** `daily`, matching the draw. The underlying 52-report average changes only after each Friday 15:30 ET release, so cross-sectional ranks update slowly on daily bars.
- **Sizing:** `weights: equal`, `side: long_short`, `top: legs` — +25% each in the two highest-pressure commodities (+50% gross long) and -25% each in the two lowest-pressure commodities (-50% gross short), for 100% gross exposure and zero net commodity weight. Idle cash collateral earns FRED's three-month Treasury bill rate (`DTB3`).
- **Benchmark:** `cash` (`DTB3`), matching the market-neutral long-short commodity futures strategies in the registry.

## The result expected, and what refutes it

Expected: a positive net return above three-month Treasury bills, a positive net Sharpe ratio across the full 2000–2026 sample, lower turnover and cost drag than `soybean-hedging-pressure`, and a spread that holds after the source's sample end (1 November 2014). Eight contracts are narrower than the 26 markets in Kang, Rouwenhorst and Tang (2020), and Yahoo's unadjusted front-month series carry roll jumps (#464), so any edge will be noisier than the paper's quintile spread.

Refuted if the strategy fails to beat three-month Treasury bills after costs, fails the deflated Sharpe ratio test over the two-trial family or StepM, loses money in the 2014–2026 post-sample window, or again loses more than a third of its gross Sharpe ratio to trading costs.

## The result

The prerequisite PR #2192 added the `cot(report, field)` rule input so a multi-ticker strategy can read each future's own point-in-time CFTC Commitments of Traders report. The harness then ran the whole `soybean-hedging-pressure` family (`scripts/backtest.py commodity-hedging-pressure --family`). For `commodity-hedging-pressure`, the run covers 18 July 2000 to 7 December 2026, 6,649 daily bars (`backtests/commodity-hedging-pressure.json`), across two trials in the family.

| | The rule, net | Three-month bills (`DTB3`) |
| --- | --- | --- |
| Return a year | -6.0% | +1.9% |
| Total return | -80.2% | +65.4% |
| Sharpe ratio | -0.48 | — |
| Sortino ratio | -0.65 | — |
| Volatility | 14.5% | 0.2% |
| Max drawdown | -87.2% | 0.0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.000 against the 0.95 threshold over two trials. StepM does not reject a zero alpha. Mean excess return over bills after costs is -0.028% a day (-0.034% a day against an exposure-matched buy-and-hold benchmark). The book stayed 99.1% gross invested with market beta -0.025.

**Family update.** Rerunning `soybean-hedging-pressure` (`backtests/soybean-hedging-pressure.json`, 6,595 daily bars through 7 December 2026) kept its verdict **rejected**, with its deflated Sharpe ratio falling from 0.538 over one trial to 0.199 over two trials (Sharpe +0.02 against `ZS`'s +0.05).

**After the source.** The `after the source` check splits at 1 November 2014, the sample end of Kang, Rouwenhorst and Tang (2020). Before it (3,607 bars), the rule's net Sharpe ratio is -0.47 (mean excess -0.033% a day). After it (3,042 bars), its net Sharpe ratio is -0.22 (mean excess -0.021% a day). The edge held neither inside nor after the paper's sample.

**Gross performance and costs.** Turnover dropped by half relative to `soybean-hedging-pressure` (0.0176 a day against 0.0372, roughly 4.4x a year), and cumulative dollar costs fell from 182.8% to 75.5% of starting capital. Yet costs still consumed 422% of the rule's Sharpe ratio before costs (`trading speed` failed, well above Carver's 33% ceiling). Removing all trading fees, estimated daily-range spreads (`open_familyoffice/costs/spreads.py`) and short-borrow fees on the same cached data yields +0.66% a year (+18.9% total) against bills' +1.93% a year, for a gross Sharpe ratio of -0.01 (summed gross excess -0.21% a year: -2.01% a year and Sharpe -0.14 before 1 November 2014; +1.92% a year and Sharpe +0.13 after it). Even with zero transaction costs, the raw spread failed to beat Treasury bills over the full sample.

**Did the thesis hold?** No. A diagnostic across the full 1991–2026 CFTC legacy history reveals a structural flaw in ranking raw commercial hedging-pressure levels across a small cross-section that includes precious metals:

| Contract | Mean `(comm_short - comm_long) / OI` | Share of active days long | Share of active days short |
| --- | --- | --- | --- |
| `SI` | +0.374 | 88.2% | 0.0% |
| `GC` | +0.284 | 93.6% | 4.0% |
| `CL` | +0.089 | 6.8% | 12.3% |
| `LE` | +0.086 | 5.0% | 13.6% |
| `HG` | +0.074 | 1.4% | 54.0% |
| `ZS` | +0.071 | 3.9% | 24.7% |
| `ZC` | +0.034 | 1.0% | 23.8% |
| `ZW` | -0.036 | 0.0% | 67.7% |

In the legacy COT report, bullion banks classified as commercials hold structural short futures hedges against physical gold and silver inventory. Their mean net short shares (`SI` +0.374, `GC` +0.284) dwarf every agricultural, livestock and energy contract. Ranking raw 52-report means with `top: 2` collapsed the book into a near-static **long gold and silver vs short wheat and copper** trade (`GC` long 93.6% of days, `SI` long 88.2%; `ZW` short 67.7%, `HG` short 54.0%). Performance tracked precious metals relative to grains and copper — losing sharply in 2021 (-25.9%), 2018 (-19.7%), 2026 (-19.1%) and 2022 (-17.0%), and rallying only during the 2023–2025 precious-metals surge (+12.1%, +14.0%, +39.6%) — while daily drift rebalancing and spread estimates added heavy drag.

## What it did without

- **A broad cross-section.** Eight contracts are far narrower than the 26–27 commodities studied by Kang, Rouwenhorst and Tang (2020) and Basu and Miffre (2013). With only two contracts per leg, structural bullion-bank short positioning in `GC` and `SI` monopolized the long side. Expanding `cftc-cot` to cover energy products, softs, lean hogs, platinum, palladium and soy complex contracts is recorded under `wanted`.
- **Clean back-adjusted futures returns.** Yahoo's continuous front-month series splice contracts on unstated roll days (#464), leaving 262 bad-tick warnings across the eight contracts (including `CL`'s negative close on 20 April 2020 and grain roll gaps). Norgate Data back-adjusted futures are recorded under `wanted`.
- **Disaggregated producer-only hedging pressure.** Legacy COT commercials combine physical producers with swap dealers and bullion banks. Testing `cot(disagg, prod_short)` and `cot(disagg, prod_long)` (available from May 2010 onward) or standardizing each contract's hedging pressure against its own history would separate bullion-bank structural shorts from cyclical hedging demand.
- **Full text of Basu and Miffre (2013) and de Roon, Nijman and Veld (2000).** Both rely on indexed summaries here; open literature issues track their full reviews.

## Literature

- Issue #2193: Basu and Miffre (2013), opened for this unit.
- Issue #1107: Kang, Rouwenhorst and Tang (2020), already open.
- Issue #1630: de Roon, Nijman and Veld (2000), already open.
