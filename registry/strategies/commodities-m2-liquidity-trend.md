# Commodity ETFs while US M2 money growth runs above its five-year trend

## In brief

- **Claim:** Broad commodity ETFs earn a higher net Sharpe ratio and smaller drawdown when held only while US M2 growth exceeds its five-year mean.
- **Rule:** Hold `DBA`, `DBB`, `DBE`, `USO`, and `SLV` equally each quarter when 12-month `M2SL` growth beats its 60-month mean, else bills.
- **Result:** Sharpe +0.02 against the quarterly-reset benchmark's +0.12 from 2006 to 2026, with a drawdown of 71.7% against 73.7%; rejected.

## Thesis

### Claim

Broad commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, and `SLV`) earn a higher net Sharpe ratio and smaller drawdown when gated by US M2 money growth.
The strategy holds the five ETFs only in quarters where trailing 12-month M2 growth sits above its five-year average.
Otherwise it holds three-month Treasury bills.

### Mechanism

Belke, Bordon, and Hendricks (2014) model how broad monetary liquidity transmits into global commodity prices.
In their framework, manufactured goods prices adjust slowly while storable commodity prices adjust quickly.
When broad money expands faster than its recent trend, excess liquidity lowers the real cost of carrying physical inventories.
It also raises nominal demand.
Because goods prices are sticky in the short run, the monetary shock overshoots into flexible commodity prices first, as Frankel (2006, 2008) describes.
When broad money growth slows below its five-year trend, real financing costs tighten and nominal demand cools.
Holding Treasury bills during below-trend money growth avoids prolonged commodity drawdowns without shorting commodities against inflation spikes.

Buy-and-hold commodity investors and passive index funds stay fully invested through monetary contractions and bear the drawdowns.
Producers who hedge future output in futures markets continue to sell forward during tightening cycles, which presses down commodity returns while liquidity slows.

### Sources

- **Belke, Bordon, and Hendricks (2014),** "Monetary policy, global liquidity and commodity price dynamics", *The North American Journal of Economics and Finance*, Vol. 28, pp. 1–16 (DOI: `10.1016/j.najef.2013.12.003`).
  The paper uses quarterly OECD data from `1970 Q1` to `2008 Q2` (`sample_end: 2008-06-30`, `published: 2014`).
  It finds that global liquidity expansions predict sustained rises in aggregate commodity prices over subsequent quarters.
- **Frankel (2006, 2008),** "The Effect of Monetary Policy on Real Commodity Prices".
  This work appeared as NBER Working Paper 12713 (December 2006) and in *Asset Prices and Monetary Policy* (University of Chicago Press, 2008, pp. 291–333).
  This work supplies the sticky-goods overshooting mechanism linking loose monetary conditions to real commodity prices.
- **Gargano and Timmermann (2014),** "Forecasting commodity price indexes using macroeconomic and financial predictors", *International Journal of Forecasting*, Vol. 30, Issue 3, pp. 825–843 (literature issue `#3802`).
  Their sample runs from `1947` to `2010` and includes money supply growth among quarterly commodity predictors.

Using US `M2SL` as a proxy for global liquidity is this test's choice, not the papers'.
The 60-month baseline mean, the quarterly ETF rebalance, and the five-ETF basket are also this test's choices.

### Dependency graph

None of the five tickers (`DBA`, `DBB`, `DBE`, `USO`, `SLV`) have a ticker research report in `docs/tickers/` yet.
In `registry/graphs/suggested-edges.json` (`all-2020-01-01` build), `DBA` has no suggested edges.
`DBE` and `USO` each have one monthly negative Granger edge from euro-area HICP (`fred/CP0000EZ19M086NEST`, lag 5).
`DBB` has a monthly negative Granger edge from Denmark's three-month interbank rate (`fred/IR3TIB01DKM156N`, lag 3) and a daily positive Granger edge from South African equities (`yahoo-finance/EZA`, lag 1).
`SLV` has three daily positive Granger edges from `NQ=F`, `EEM`, and `QQQ` (all lag 1).
None of these edges involve `fred/M2SL`, and this thesis uses none of them.

### Exact rule and parameters

- **Universe:** Five registered commodity ETFs (`DBA`, `DBB`, `DBE`, `USO`, `SLV`), all from `yahoo-finance`.
- **Signal series:** US M2 money stock (`fred.M2SL`, monthly, seasonally adjusted), read strictly from point-in-time ALFRED vintages as known on each rebalance date.
- **Parameters:** `year = 12` (12 monthly observations for trailing one-year M2 growth), `history = 60` (60 monthly observations for the trailing five-year mean of one-year M2 growth), and `zero = 0`.
- **Rebalance:** Start of each calendar quarter (`horizon: quarterly`).
- **Position rule:** Compute trailing 12-month `M2SL` percentage growth and subtract its trailing 60-month mean.
  If the difference is strictly above `0`, hold `DBA`, `DBB`, `DBE`, `USO`, and `SLV` in equal shares (20% each) for the quarter.
  Otherwise hold three-month US Treasury bills (`DTB3`) for the quarter.
- **Benchmark:** Equal-weighted (`1/N`) buy-and-hold of the five commodity ETFs.

### Expected result and refutation

- **Expected:** Net Sharpe ratio above the `1/N` five-ETF benchmark over the full sample and after `2014`.
  It should also show a smaller maximum drawdown and a positive monthly Sharpe gap against the benchmark.
- **Refuted:** The strategy fails to beat the `1/N` benchmark's net Sharpe ratio over the full sample or after `2014`.
  It is also refuted if its Deflated Sharpe Ratio and StepM test fail to separate its alpha from zero after costs.

## Result

The harness tested `commodities-m2-liquidity-trend` from `2006-07-05` to `2026-12-21` (`5,149` trading days, `2,262` in-market days, `7` trades, mean gross exposure `43.92%`).
The verdict is **rejected**.
The thesis did not hold.

| Metric | Strategy (net) | Benchmark (reset quarterly) |
| --- | ---: | ---: |
| Annualised return | +0.8% | +2.2% |
| Total return | +18.1% | +55.8% |
| Volatility | 15.1% | 20.3% |
| Sharpe ratio | +0.02 | +0.12 |
| Sortino ratio | +0.02 | +0.17 |
| Maximum drawdown | -71.6% | -73.7% |

Key harness checks failed across return, statistical significance, and risk:

- **Deflated Sharpe ratio:** `0.532` against the `0.95` threshold over `1` trial (failed).
- **StepM:** Does not reject zero alpha at a `10%` family-wise error rate (failed).
- **Excess after costs and tax:** Monthly Sharpe gap over bills against the benchmark is `-0.0363` (`p = 0.7830` one-sided over `246` months), with mean daily excess `-0.000105` (failed).
- **Maximum drawdown:** `71.6%`, above the `50%` cap (failed).
  Vol-targeted to the benchmark's volatility (`1.00x`), the drawdown remains `71.6%`.
- **After the source (`2008-06-30`):** Over `4,648` post-sample trading days, net Sharpe is `-0.05` against the benchmark's `+0.11`, with mean daily excess `-0.012%`.
  Before `2008-06-30` (`501` trading days), net Sharpe was `+1.77` against `+1.07`.
  The edge did not hold after the source's sample end.
- **Pool candidate:** Does not qualify (`null p = 0.649` against `0.05`, in-market return `+0.002%`, in-market PSR `0.541` against `0.95`).
- **Costs and warnings:** Trading costs took `10%` of gross Sharpe (passed).
  The lower tail exponent is `1.98 ± 0.12` (warning), and mean daily excess over `GLD` is `-0.000358` (warning).
  FF5 plus momentum alpha is `-1.67%` a year (SE `3.20%`).

Post-2008 US M2 surges occurred during emergency easing in late `2008` and `2020`, when commodity prices fell sharply.
Later, the `2022` commodity rally arrived as 12-month M2 growth slowed below its five-year trend.
As a result, the gate kept the book exposed to major commodity drawdowns and missed part of the post-pandemic inflation rally.

## Limitations

- **US M2 proxy:** The rule uses US `M2SL` rather than the OECD-wide global liquidity aggregate studied by Belke, Bordon, and Hendricks (2014).
- **ETF sample and listing dates:** `USO` and `SLV` start in `2006`, while `DBA`, `DBB`, and `DBE` list in `2007`.
  The sample misses the `1970` to `2006` monetary cycles that the source covers.
- **Roll drag in ETFs:** Commodity ETFs hold front-month or near-dated futures and absorb roll costs and management fees.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/commodities-m2-liquidity-trend.yaml`:

- **`norgate-futures` (Norgate Data, paid, medium impact):** Back-adjusted continuous commodity futures from the `1980s` to test earlier monetary cycles and Belke, Bordon, and Hendricks's sample period.
- **`oecd-broad-money` (OECD / BIS, free, medium impact):** Monthly OECD broad money aggregates with release vintages to match the source's global liquidity measure.

## Literature issues

- `#3823`: Review Belke, Bordon and Hendricks (2014): Monetary policy, global liquidity and commodity price dynamics.
- `#3824`: Review Frankel (2006, 2008): The Effect of Monetary Policy on Real Commodity Prices.
- `#3802`: Review Gargano and Timmermann (2014): forecasting commodity price indexes using macroeconomic and financial predictors (already open).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-22, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.80% | +0.82% |
| Sharpe ratio, net | +0.016 | +0.018 |
| Maximum drawdown | -71.7% | -71.7% |
| Costs, of capital | 5.1% | 4.5% |
| Deflated Sharpe ratio | 0.529 | 0.532 |

The verdict does not change.
