# The dollar carry trade on all seven currencies of its signal

Draw `draw-1211050225`: a revise draw for a quarterly strategy in the fx market. It revises `fx-dollar-carry`, and is trial 2 in the family `fx-dollar-carry`. This thesis was written before any test.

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
