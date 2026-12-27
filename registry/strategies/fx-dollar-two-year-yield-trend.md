# The dollar with the one-year trend in the two-year Treasury yield

Draw `draw-1227060141`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test.

## The claim

The US dollar keeps rising after a year in which the two-year Treasury yield rose, and keeps falling after a year in which it fell. Each week, hold seven major currencies short against the dollar in the first state and long in the second. The book then earns more than three-month bills, after costs and carry.

## The mechanism

The two-year yield holds the market's view of the Federal Reserve's policy rate over the next two years. A rise over a year says that US policy got tighter than people had expected. Brooks (2017) calls the slow reaction to such trends macro momentum: prices take in a persistent change in policy too slowly, so they keep moving the way it points. A higher US yield draws money into dollars, but managers of reserves, pension funds and companies change their currency weights and hedges over months. The ones who lose are the investors who keep their old currency weights through a tightening or an easing, and who trade after the move.

The case against it is strong:

- The exchange rate can jump on the day that the yield moves. Then nothing is left for a weekly rule.
- The rule reads the US yield alone. When all central banks tighten together, as in 2022, the gap between the countries' yields moves less than the US yield does.
- The dollar also rises in a panic, when the two-year yield falls. The rule is on the wrong side then, as it can be in late 2008.
- Earlier rules that time the dollar on US data were rejected: `fx-dollar-carry`, `fx-dollar-yield-slope`, `fx-dollar-money-growth` and `fx-dollar-industrial-production`.

## The sources

- Brooks, J. (2017). *A Half Century of Macro Momentum*. AQR Capital Management white paper. Its monetary policy theme is the one-year change in the two-year yield. The write-up of `ief-macro-momentum` gives its sample end, **31 December 2016**, and its day of publication, **10 August 2017**. This run did not read the paper again, because unattended runs read no web pages. That write-up records the paper's signs for government bonds only. So the sign for currencies here comes from the mechanism above, not from a checked table. Issue #1541 asks for a review of the paper.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012) for the one-year window, which is also Brooks's.

Three units are near this one. `jpy-us-ten-year-fall` trades the yen on the ten-year yield's change over a quarter. `cad-rate-gap-change` trades the Canadian dollar on a quarter's change in the three-month rate gap. `fx-carry-change` ranks pairs on that change. No unit trades the dollar on the two-year yield. This is the first trial of its family.

## What the dependency graph says

The draw suggested no edge. The reports on `AUDUSD` and `CADUSD` say that the latest build has no usable edge into either pair. This rule uses no edge, and the graph neither supports nor opposes it.

## The exact rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD, daily bars from Yahoo Finance. Each is a currency priced in US dollars, so one sign serves all seven. Each earns or pays its short-rate gap as carry (#1081).
- **Horizon:** weekly.
- **Data:** FRED's `DGS2`, in percent, as known at the bar.
- **Signal:** the trend is the yield 252 daily values ago less the yield now, so it is above 0 when the yield fell. The book goes long all seven when the trend is above `open: 0.25`, and closes when it is at or below `close: 0`. It goes short when the trend is below −0.25, and closes at or above 0. A side also closes when the last value past 0.25 is 252 values old.
- **Why a band:** 0.25 of a point is one standard step of the Federal Reserve. While its rate was near zero, the yield moved by less than that for long spells, and the sign of so small a change says little about policy.
- **Sizing:** equal weights, the whole book long or short. With no side held, the book is in bills. `buffer: 0.10` leaves a weight alone while it is within 10% of its target, to avoid small trades that each pay a minimum commission.
- **Benchmark:** bills (`cash`), because the rule can be long or short the dollar.
- **Source split:** 31 December 2016.

No value was searched. I know the broad history of the dollar and of US rates, such as the strong dollar of 2014, 2015 and 2022, so the thesis is not free of hindsight.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about 0.2, with gains in 2014, 2015 and 2022 and losses near turning points.

Refuted if the Sharpe ratio over bills, net of costs, is at or below 0, or if the timing does no better than random exposure of the same size. A mean excess at or below 0 after 2016 also counts against it.
