# Micro gold futures after the five-year yield falls

Draw `draw-1212005628`: an explore draw for a daily strategy in the futures market. This thesis was written before any test.

## The claim

Each day, hold COMEX micro gold futures (MGC) when the five-year Treasury yield (FRED `DGS5`) is below its level three daily bars before, and hold bills when it is not. Over the whole sample this beats holding MGC on the Sharpe ratio, and its mean excess over holding MGC stays above zero after 2020-01-01.

## The mechanism

Gold pays no coupon, so the yield on a Treasury note is the income that a holder of gold gives up. When nominal yields rise, mostly because the market expects tighter policy, holding gold costs more, and the dollar tends to rise against other currencies, which lowers gold's dollar price. Gold reprices to the news of the bond market at once in most cases. The edge says that part of the repricing comes over the next few days: holders who rebalance slowly, such as funds that rebalance on a schedule and holders of physical gold who act on weekly reports, move after the Treasury market has. The rule loses to those who hold through a rise in yields and gains from the holders who sell gold late.

## The sources

- The dependency graph's build as of 2020-01-01 (`all-2020-01-01`) found the edge `fred/DGS5 -> yahoo-finance/MGC=F`: lag 3, sign −1, Granger, daily, q 5.0e-04. A rise of the five-year yield predicts a lower micro gold price over the next three days. The draw suggested this edge. The same build gives `fred/DGS3 -> yahoo-finance/MGC=F` with the same lag and sign, so the edge is about the short and middle part of the curve, not one maturity. This build saw only the data up to 2020-01-01, so the span from 2020 is out of sample for the edge. The spec gives `source` with `published: 2020-01-01`, as `choose-next-experiment` says.
- No paper is cited: this run is unattended and uses no web sources. The family `gold-real-yield` tests a related idea on GLD and the ten-year TIPS yield each week. Its three trials found that leaving gold when the real yield rose gave up much of gold's premium. This unit is a different trial: a nominal yield, a daily horizon, the futures contract, and a lag that the graph gives. It is not a revision of that family. The step from the edge to a rule is this thesis's own.

## What the dependency graph says

No ticker report covers MGC (`docs/tickers/` has no `MGC.md`). The thesis rests on one edge, from the build of 2020-01-01, and agrees with its sign: a fall of the yield over the last three bars puts the rule in gold. The lag of three bars is the edge's lag, read as the change over three bars, because a Granger edge at lag 3 uses all of the last three days' moves. The rule uses no other edge.

## The exact rule

- Ticker: MGC (Yahoo's continuous front month, with the roll that Yahoo does not state). Benchmark: MGC bought and held, the default.
- Rebalance: daily, at the close.
- Signal: `DGS5` today less `DGS5` three daily bars before.
- Hold MGC with the whole book when the signal is below zero. Else hold bills.
- Parameter: `lookback: 3`, the edge's lag. Nothing was tuned.

## The result expected, and what refutes it

Expected: the rule is out of gold about half the time, so its return is lower than holding MGC, but its volatility is also lower. A Sharpe ratio a little above MGC's over the whole sample, and a smaller drawdown. After 2020 the edge may shrink, as most graph edges do (`papers/graph-edges-out-of-time/`).

Refuted if the net Sharpe ratio is not above that of holding MGC, or if the mean excess over holding MGC after 2020-01-01 is not above zero.
