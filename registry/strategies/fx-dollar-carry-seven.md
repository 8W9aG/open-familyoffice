# The dollar carry trade on all seven currencies of its signal

Draw `draw-1211050225`: a revise draw for a quarterly strategy in the fx market. It revises `fx-dollar-carry`, and is trial 2 in the family `fx-dollar-carry`. This thesis was written before any test.

## In brief

- **Claim:** The dollar's premium against the whole basket of the signal's currencies follows the average foreign rate less the US rate.
- **Rule:** Each quarter, hold seven developed currencies all long against the dollar when their average 3-month rate is above the US rate, else all short.
- **Result:** Sharpe +0.12 against the seven pairs' buy and hold's +0.01 from 2002 to 2026, with a drawdown of 24% against 30%; rejected.

## The claim

The dollar as a whole earns a premium that changes with the gap between the average foreign short rate and the US short rate. `fx-dollar-carry` tested this with only four pairs, EURUSD, GBPUSD, AUDUSD and NZDUSD, and was rejected: a net Sharpe ratio of -0.05 against the buy and hold's +0.01. Its write-up gave the first cause: the grammar gives every ticker the same score, so it could not hold the yen, the Canadian dollar and the Swiss franc, which Yahoo quotes as USDJPY, USDCAD and USDCHF. The basket was the four most risk-on currencies, not the paper's whole developed basket. The registry now has `JPYUSD`, `CADUSD` and `CHFUSD`, the price of each of these currencies in dollars (#2608). So this trial holds all seven currencies whose rates make the signal, each against the dollar, with the same sign. When the average foreign 3-month rate of the seven is above the US rate, it holds all seven long against the dollar. Otherwise it holds all seven short. The net Sharpe ratio is above 0 and above that of the seven bought and held.

## The mechanism

Lustig, Roussanov and Verdelhan model the US price of risk as countercyclical. In a US recession, the Federal Reserve cuts rates below the rest of the world's, and the dollar's risk premium is high: a foreign basket bought against the dollar loses in the next US bad times, so its holder is paid. When US rates are above the world's, the premium turns, and the holder of the dollar is paid. The premium is on the dollar against all currencies at once. A basket of only risk-on currencies adds their own crash risk against the yen and the franc, which is the carry factor, not the dollar factor. The yen and the franc are low-rate havens: they rise against the dollar when risk falls. In the full basket, they offset part of the antipodean currencies' risk, so the basket's return is closer to the dollar factor that the paper prices. Those who lose are holders who don't time the dollar against the rate gap: official reserve managers, importers and exporters who hedge at fixed ratios, and investors who hold the dollar as a safe asset whatever its rate.

## The sources

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical Currency Risk Premia", *Journal of Financial Economics* 111(3), 527–553, as `fx-dollar-carry`'s thesis read it from the NBER working paper w16427. Its rule: "Investors go long all foreign currencies when the average foreign interest rate (across all developed countries) is above the U.S. short-term interest rate, and short all foreign currencies otherwise." Its data end in June 2010. **Sample end: 2010-06-30. Published: 2014.** Not read again in this unattended run. Its literature issue is #1506, still open.
- `fx-dollar-carry`: the first trial in this family, and the cause of this revision.
- `fx-g10-momentum-1m-sort` and `fx-g10-value-sort`: units that registered and use the seven currencies as prices in dollars.

## What the dependency graph says

None of the seven tickers has a research report in `docs/tickers/`, and `registry/graphs/all.json` lists the Yahoo pairs and the OECD rates as members but commits no edges. The local store has no build of the graph. The rule rests on the paper, not on a graph edge, so the spec has no `edges`.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD and CHFUSD, each the price of one foreign currency in dollars. A long position in each is long the foreign currency and short the dollar. Each earns or pays its two short rates as carry (#1081), and pays its quoted spread and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Signal: unchanged from `fx-dollar-carry`. It is the sum over the seven currencies of each one's OECD 3-month interbank rate less the US rate (`IR3TIB01USM156N`), each read from FRED as known at the bar. The sum is above 0 exactly when the equal-weighted average of the seven is above the US rate.
- Sizing: `side: sign`, equal weights. All seven get the same score, so all seven are long when the sum is above 0, and all seven short when it is below 0.
- Benchmark: the default, the seven bought and held in equal shares.
- Source split at 2010-06-30.
- The only change from `fx-dollar-carry` is the three added tickers. No parameter was tuned.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above the benchmark's, with less volatility than `fx-dollar-carry`'s 9.1%, since the yen and the franc offset part of the risk-on currencies' moves. From 2009 to 2015 and from 2020 to 2021, most developed rates were near 0, so the gap is small and its sign may change from noise. The signal is strongest from 2017 to 2019 and from 2022 on, when US rates were above most others, and the rule holds the dollar.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, if the deflated Sharpe ratio over the family's trials is below the harness's level, or if the mean excess over the benchmark after 2010-06-30 is not above 0.

## The result

The harness says **rejected**. It ran on 2002-07-02 to 2026-12-10, 6,362 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. It held a position all the time, with a mean gross exposure of 94%.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +47.3% | +47.1% |
| Return a year | +1.6% | +1.6% |
| Volatility | 7.2% | 7.6% |
| Sharpe ratio | +0.01 | +0.01 |
| Max drawdown | -30.1% | -29.7% |

- Deflated Sharpe ratio 0.486 over 2 trials, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Mean excess over the benchmark after costs: -0.000001 a period: failed.
- The look-ahead oracle was caught. The beta to the benchmark is 0.20. The exposure-matched null puts it at the 38th percentile (p = 0.62).

**After the source (split at 2010-06-30, the sample end).** Before the split, 2,079 periods: Sharpe ratio +0.15 against the benchmark's +0.57, mean excess -0.00015 a period. After the split, 4,283 periods: Sharpe ratio +0.32 against the benchmark's +0.04, mean excess +0.000072 a period. So the mean excess over the benchmark was above 0 after the source's date, and below 0 before it, as in `fx-dollar-carry`. After the split, the excess is larger than in the first trial (+0.000042 a period).

**The thesis did not hold.** The full basket did what the mechanism said it would do to risk: the volatility fell from `fx-dollar-carry`'s 9.1% to 7.2%, and the Sharpe ratio rose from -0.04 to +0.01. But over the whole span the net Sharpe ratio only equals the buy and hold's, and the DSR over the family's two trials is far below the level. The span after the source again agrees with the paper's sign, and more strongly than with four pairs. The span before it lost to the benchmark, which earned a Sharpe ratio of +0.57 as the dollar fell from 2002 to 2008. This write-up did not check in which quarters the rule held the dollar then. This is weak support for the paper after its sample, not evidence of an edge.

**The family.** `fx-dollar-carry` was rerun with this trial, so its record counts 2 trials. Its verdict stays rejected, with a Sharpe ratio of -0.04 and a DSR of 0.405 on data to 2026-12-10.

## What it had to do without

- **Seven currencies, not the paper's basket.** The paper uses about twenty developed currencies. This trial has the seven whose rates the registry has. The Scandinavian currencies are not registered as pairs, though their OECD rates are (`wanted` keeps that entry).
- **Monthly OECD interbank rates for the signal.** These are monthly averages, published with a lag. The paper uses the forward discount.
- **No industrial-production gate.** The paper also predicts the dollar with US industrial-production growth. This trial kept to one change, the basket.

## Literature

- Issue #1506 (open): Lustig, Roussanov and Verdelhan (2014). No new source was read in this unattended run, so no new issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.91% | +1.91% |
| Sharpe ratio, net | +0.055 | +0.054 |
| Maximum drawdown | -30.1% | -30.1% |
| Costs, of capital | 2.2% | 2.3% |
| Deflated Sharpe ratio | 0.537 | 0.536 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.91% | +2.39% |
| Sharpe ratio, net | +0.054 | +0.118 |
| Maximum drawdown | −30.1% | −23.7% |
| Deflated Sharpe ratio | 0.536 | 0.649 |

The verdict does not change.
