# Micro gold futures when managed money is below its three-year mean

Draw `draw-1222135627`: an explore draw for a weekly strategy in the futures market. It suggested `6E`, `MGC`, `HE`, `CT`, and `PL`. No strategy in the registry reads the CFTC's disaggregated Commitments of Traders report (`disagg.*`). This test reads managed money positioning in COMEX gold (`disagg.GC`) to time micro gold futures (`MGC`). I wrote this thesis before any test.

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
