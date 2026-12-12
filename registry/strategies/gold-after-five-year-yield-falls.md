# Micro gold futures after the five-year yield falls

Draw `draw-1212005628`: an explore draw for a daily strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** A fall in the five-year Treasury yield over three days comes before gains in gold futures.
- **Rule:** Each day, hold MGC if the five-year yield is below its level three bars before, else bills.
- **Result:** Sharpe −0.25 against MGC's +0.33 from 2012 to 2026, with a drawdown of 62% against 45%; rejected.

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

## The test

`uv run python scripts/backtest.py gold-after-five-year-yield-falls`, on 2026-12-12, as the first trial of its family. It ran on daily bars from 2012-05-01 to 2026-12-11 (3,677 bars).

The first run started on 2010-10-06 and was labelled `candidate`, from bad data. Yahoo quotes `MGC=F` at a tenth of its scale up to 2012-04-25, so its bar of 2012-04-27 showed a gain of about 900% (#2625). The rule was out of gold on that day, but the bar still decided the verdict. It made the benchmark's return a year +23% and its volatility 228%, and it pushed the DSR to 0.963. That run is not a result. #2777 now leaves out MGC=F's daily bars before 2012-04-27 from each read of the store. The run above is on the bars that remain, so the sample starts after the error.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.170 over 1 trial, below the level of 0.95. StepM does not reject a zero alpha, and the mean excess over holding MGC after costs and tax is −0.000346 a period.

| | The rule, net | MGC held |
| --- | --- | --- |
| Return a year | −2.0% | +6.1% |
| Volatility | 12.2% | 17.1% |
| Sharpe ratio | −0.25 | +0.33 |
| Max drawdown | −62.5% | −45.4% |

The rule held MGC on 59% of days, with a mean gross exposure of 48%. Its place in the null of random exposure of the same size is the 0th percentile: every random choice of days with the same exposure did better. The check of trading speed says that its costs take 121% of its Sharpe ratio before costs, over Carver's limit of a third. So the rule trades too often for the little that its signal gives. Its alpha on the Fama-French five factors and momentum is −2.6% a year with a standard error of 3.1%.

**The thesis did not hold, before or after the source.** The harness splits the sample at the graph build's date, 2020-01-01:

| | Periods | Sharpe ratio | MGC's Sharpe ratio | Mean excess a period |
| --- | --- | --- | --- | --- |
| Before 2020-01-01 | 1,927 | −0.72 | −0.07 | −0.027% |
| After 2020-01-01 | 1,750 | +0.44 | +0.87 | −0.043% |

Both of the thesis's tests refute it: the net Sharpe ratio is below that of holding MGC, and the mean excess after 2020-01-01 is below zero. The rule also lost before 2020, on the span that the graph build saw. So the edge does not give a rule that pays, even in its own sample. A Granger edge says that past changes in the yield add to a forecast of gold's return. It does not say that the forecast is large enough to pay for daily trades, or that the sign of a three-day change is the right way to read it. A second cause is timing. The store dates each DGS5 value as known on the day after its date, when FRED posts it. So the rule acts on a change in the yield one day after it happens, and gold may have priced the move by then. In 2020, the rule lost 15.6% while MGC gained 22.3%.

## What the unit had to do without

- Correct MGC bars before 2012-04-27. The fix of #2625 starts the sample there, so the test has 14.6 years and not 16. GC=F would give a longer series, but the edge names MGC=F.
- Back-adjusted futures with a stated roll. Yahoo's MGC=F joins one contract to the next, unadjusted, so each roll is a jump in the returns (#464). The rule is out of gold on about 41% of days, so it misses or takes a roll jump by chance.
- The yield at the time of gold's settle. DGS5 is a close of the day, which FRED posts on the next day, so the rule acts on it one day late.

## Datasets that would help

Recorded under `wanted`: back-adjusted COMEX gold futures with a stated roll, and an intraday Treasury yield that the rule can read before gold's settle on the same day.

## Literature issues

None opened. The thesis cites no paper: this run was unattended and read no web source.
