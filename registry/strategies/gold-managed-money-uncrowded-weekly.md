# Micro gold futures when managed money is below its three-year mean

Draw `draw-1222135627`: an explore draw for a weekly strategy in the futures market. It suggested `6E`, `MGC`, `HE`, `CT`, and `PL`. No strategy in the registry reads the CFTC's disaggregated Commitments of Traders report (`disagg.*`). This test reads managed money positioning in COMEX gold (`disagg.GC`) to time micro gold futures (`MGC`). I wrote this thesis before any test.

## In brief

- **Claim:** Micro gold futures earn a higher risk-adjusted return when managed money sits below its three-year mean.
- **Rule:** Each week, hold MGC long when managed money's net share of open interest in `disagg.GC` is below its 156-report mean, else bills.
- **Result:** Sharpe +0.05 against MGC's +0.25 from 2012 to 2026, with a drawdown of 38% against 49%; rejected.

## The claim

Each week, read managed money's net long position as a share of open interest in `disagg.GC`. Hold COMEX micro gold futures (`MGC`) when that share is below its trailing 156-report mean. Hold three-month Treasury bills otherwise. Over the full sample and after 1 November 2014, this rule earns a higher net Sharpe ratio than holding `MGC` continuously. It also achieves a smaller drawdown.

## The mechanism

In commodity futures, managed money (hedge funds, commodity trading advisors, and commodity pools) demands immediacy when it builds crowded long positions. Producers and swap dealers take the other side and earn a risk-transfer premium. See de Roon, Nijman, and Veld (2000), Basu and Miffre (2013), and Kang, Rouwenhorst, and Tang (2020). When managed money is heavily net long relative to its recent history, buying pressure is largely spent. Subsequent returns face downside risk from crowded liquidations.

When managed money's net share sits below its three-year mean, speculative crowding is absent. Fresh inflows have room to lift prices, while forced-selling risk stays low. Using the disaggregated report (`disagg.GC`) separates managed money (`mm_net`) from swap dealers and bullion banks. Legacy COT reports lump swap dealers with physical producers. That conflation distorts gold's commercial position, because bullion banks hedge over-the-counter and ETF holdings with structural futures shorts.

The rule gains from avoiding crowded peaks and holding gold during uncrowded recoveries. The traders who lose to it are late momentum buyers who enter crowded rallies and liquidate during drawdowns.

## The sources

- Kang, Rouwenhorst, and Tang (2020), "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets", *Journal of Finance* 75(1), pp. 377–417. As recorded in `commodity-hedgers-weekly-trades.md`, their working paper's sample ends on 2014-11-01, and the journal published the article in 2020. The spec sets `sample_end: 2014-11-01` and `published: 2020` for the `after the source` check. Open literature issue: #1107.
- de Roon, Nijman, and Veld (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3), pp. 1437–1456. Open literature issue: #1630.
- Basu and Miffre (2013), "Capturing the Risk Premium of Commodity Futures: The Role of Hedging Pressure", *Journal of Banking & Finance* 37(7), pp. 2652–2664. Open literature issue: #2193.
- None of these papers tests a single-asset long-only timing rule on `MGC` with a 156-report z-score of `mm_net / open_interest`. That step is this thesis's own.

## What the dependency graph says

No ticker report exists for `MGC` (`docs/tickers/` has no `MGC.md`). The latest dependency graph (`registry/graphs/all.json`) has no usable edge into `yahoo-finance/MGC=F`. The build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) lists two daily negative Granger edges into `yahoo-finance/MGC=F` at lag 3: `fred/DGS5` (`q` 5.0e-04) and `fred/DGS3` (`q` 5.4e-04). `gold-after-five-year-yield-falls` already tested `DGS5` and failed. This thesis uses none of those edges, because it tests weekly speculative positioning from `cftc-cot` rather than daily yield changes.

## The exact rule

- **Ticker:** `MGC` (COMEX micro gold futures, Yahoo Finance continuous front month `MGC=F`). The harness back-adjusts it by ratio on the first bar after each contract's roll day.
- **Benchmark:** `MGC` bought and held.
- **Rebalance:** weekly.
- **Signal:** `zscore(ratio(series(cftc-cot.disagg.GC, mm_net), series(cftc-cot.disagg.GC, open_interest)), history)`, read point-in-time from each report's release.
- **Gate:** hold `MGC` long with the whole book when the z-score is below `$zero`. Hold three-month Treasury bills otherwise.
- **Parameters:** `history: 156` (three years of weekly reports, matching the repo's other COT z-score rules) and `zero: 0`. I tuned neither parameter.

## The result expected, and what refutes it

Expected: the rule stays in `MGC` about half the weeks and in bills the rest of the time. Its annual return may sit below `MGC` bought and held if gold trends strongly during crowded bull runs. However, its volatility and maximum drawdown should be lower. That should lift its net Sharpe ratio above `MGC`'s over the full sample and after 2014-11-01.

Refuted if the net Sharpe ratio is at or below that of `MGC` bought and held. Also refuted if the deflated Sharpe ratio falls below 0.95. Finally, refuted if the `after the source` check after 2014-11-01 shows no net Sharpe edge over `MGC` bought and held.

## The test

`uv run python scripts/backtest.py gold-managed-money-uncrowded-weekly`, run on 2026-12-22 as trial 1 of its family. The harness ran on 3,681 daily bars from 2012-05-01 to 2026-12-18, rebalancing weekly. Idle cash earned FRED's three-month bill rate (`DTB3`), and the harness applied UK tax rules.

## The result

| Metric | The rule, net | `MGC` buy and hold |
| --- | ---: | ---: |
| Total return | +36.2% | +99.5% |
| Return a year | +2.1% | +4.8% |
| Volatility | 11.9% | 17.1% |
| Sharpe ratio | +0.10 | +0.27 |
| Sortino ratio | +0.13 | +0.37 |
| Max drawdown | −37.1% | −47.9% |

The verdict is **rejected** (`backtests/gold-managed-money-uncrowded-weekly.json`). The deflated Sharpe ratio is 0.643 against the 0.95 threshold over one trial. StepM does not reject zero alpha at the 10% level. Over 176 months, the monthly Sharpe ratio over bills trails `MGC` by −0.0553 (one-sided `p` 0.8303).

The rule held `MGC` for 1,960 of 3,681 periods (53.2% of the sample, mean gross exposure 51.4%) across 31 trades. Daily turnover averaged 0.0168, and cumulative costs reached 18.1%, taking 33% of gross Sharpe. Even against an exposure-matched benchmark, timing added no edge: excess return was −0.0049% a period, with an exposure-null `p`-value of 0.776.

**After the source.** Splitting at the sample end of Kang, Rouwenhorst, and Tang (2020), 2014-11-01:

- Before 2014-11-01 (630 periods): net Sharpe −0.71 against `MGC`'s −0.96, mean excess +0.0184% a period. Sitting in bills avoided part of gold's 2013–2014 bear market.
- After 2014-11-01 (3,051 periods): net Sharpe +0.61 against `MGC`'s +0.66, mean excess −0.0200% a period. The `after the source` check failed.

**Did the thesis hold?** No. The gate reduced volatility and maximum drawdown as expected, but it gave up more than half of `MGC`'s annual return. Managed money often stays net long above its three-year mean during gold's strongest uptrends. Stepping into bills during those crowded rallies cost more return than avoiding drawdowns saved.

## What it did without

- **Pre-2012 micro gold history.** The disaggregated `disagg.GC` record starts in May 2010, but Yahoo's `MGC=F` series starts on 2012-05-01. That leaves only 630 periods before the 2014-11-01 split and skips the 2008 financial crisis.
- **Single-contract roll data and pre-2024 quotes.** `norgate-futures` would provide single COMEX contracts with a stated roll back to the 1980s. `databento-cme` would replace the daily-range spread estimate before 2024 with quoted bid-ask spreads. Both appear under `wanted` in the spec.

## Literature issues

Open literature issues already cover all three cited papers: #1107 (Kang, Rouwenhorst, and Tang 2020) and #1630 (de Roon, Nijman, and Veld 2000). Issue #2193 covers Basu and Miffre (2013). I opened no new issue.
