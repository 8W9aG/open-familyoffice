# The dollar with the one-year trend in the two-year Treasury yield

Draw `draw-1227060141`: an explore draw for a weekly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The dollar keeps moving the way that the two-year Treasury yield moved over the last year.
- **Rule:** Each week, hold seven currencies short against the dollar after the yield rose by over 0.25 points in a year, long after it fell by as much, else bills.
- **Result:** +3.6% a year against bills' +2.3% from 1996 to 2026, with a Sharpe ratio of +0.19 and a drawdown of 22%; rejected.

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

## The result

The test: `scripts/backtest.py fx-dollar-two-year-yield-trend`, on daily prices from 1996-11-01 to 2026-12-25 (7,840 periods). The rule and the parameters are those of the thesis, with no change. The first run paid no spread on fills from September 2010 to December 2023, because of the fault that #1358 fixed on the same day. The figures here are from a second run on the same data, with that spread. The fix lowered the Sharpe ratio by less than 0.001, and the verdict did not change. Idle cash earns the three-month bill rate. The figures are net of costs and carry, and before UK tax. The harness has no tax rule for short positions, so the verdict's excess is before tax too.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.858 against the level 0.95, over 1 trial. StepM does not reject zero alpha at a family-wise error of 10%.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| A year | +3.6% | +2.3% |
| Volatility | 8.1% | 0.2% |
| Sharpe ratio, over bills | +0.19 | |
| Max drawdown | −21.6% | 0.0% |
| Time in market | 83% | |

- **Costs:** 6% of the Sharpe ratio before costs. The rule changes side seldom.
- **Market:** its beta to the US stock market is 0.04. The alpha after the Fama–French five factors and momentum is +0.9% a year, with a standard error of 1.5%.
- **Drawdown:** the largest ran from April 1997 to June 1998, when the book held the yen alone.

**Did the thesis hold? In part, and too weakly to accept.** The Sharpe ratio is above 0, close to the 0.2 that the thesis expected. The rule gained in the years that the thesis named: +7.1% in 2014, +6.9% in 2015 and +9.3% in 2022. The mean excess after the source is above 0. But the timing beats only 90% of random exposures of the same size (p = 0.099). So chance is still a fair explanation, and the thesis is neither refuted nor shown.

**After the source.** In the 2,602 periods after 31 December 2016, the mean excess over bills is +0.010% a period, against +0.004% before. So the effect did not fade after the paper's sample.

I computed the two splits below from the recorded daily returns, after the result was known. They explain the result, and they are not a new test.

| Split | Excess over bills a year | Sharpe ratio, over bills |
| --- | --- | --- |
| To August 2003, the yen alone | −1.9% | −0.17 |
| From September 2003, more currencies as each one's prices start | +2.6% | +0.38 |

- **The first seven years are a different book.** Yahoo's prices for the other six pairs start between 2003 and 2006. Until then the whole book was one bet on the yen, with swings of +22.0% in 1998 and −15.6% in 1999. To drop those years now would be a choice made after the test, so the verdict keeps them.
- **Both sides earned from September 2003 on.** Being long the currencies after the yield fell made about +4.2% a year over bills while held. Being short them after it rose made about +2.2%. These two figures use the side that I worked out again from `DGS2`, so they are approximate.
- **The rule was late at turns, as expected.** It was short from April 2004 to February 2007 and lost about 6% against bills in total. It was long in the second half of 2024 and lost about 5% against bills, because the dollar rose while the yield was still below its level of a year before.
- **In 2008 it lost 6.3%.** The yield fell while the dollar rose in the panic, which the thesis gave as a risk.

## What it had to do without

- **The other countries' two-year yields.** The rule reads the US yield alone. The gap between the two countries' yields is the better measure of the mechanism, and it can differ between pairs. It is in `wanted`.
- **Prices before 2003 for six of the seven pairs.** FRED has daily rates for them from the 1970s, but no unit may trade a FRED series.
- **Carry for the yen in the early years.** In 1,328 of the yen's 6,503 held periods a short rate was not known yet, so the harness paid no carry.
- **Clean quotes.** Yahoo's yen series has large moves that reverse the next day in 2008, such as −15.0% on 8 December and +18.4% on 9 December. The harness flags them as bad ticks.

## Literature issues

No new issue. #1541 already asks for a review of Brooks (2017). That review should check the paper's signs for currencies, which this run could not.
