# Commodity futures while the real bill yield falls

Draw `draw-1224220640`: an explore draw for a quarterly strategy in the commodities market. This thesis was committed before any test.

## In brief

- **Claim:** Commodity futures earn more than bills while the US real short rate falls.
- **Rule:** Each quarter, hold eight CME commodity futures in equal shares while the three-month bill yield less CPI inflation is below its value a year earlier, else bills.
- **Result:** Sharpe +0.12 against the eight futures' +0.25 from 2000 to 2026, with a drawdown of 54% against 55%; rejected.

## The claim

Commodity futures earn more than bills while the US real short rate falls, and little or nothing more while it rises. At the start of each quarter, hold eight CME Group commodity futures (`CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`) in equal shares while the real three-month bill yield is below its value a year earlier. The real yield is the bill yield less the last twelve months' CPI inflation. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than the eight futures held all the time.

## The mechanism

- The real short rate is a cost of holding a physical commodity. When it falls, it costs less to keep oil in a tank, grain in a silo or metal in a warehouse, and less to leave oil in the ground. So holders keep more off the market, and the spot price rises.
- A low real rate also makes bills a worse place to keep money. Some investors then buy real assets.
- The real rate falls in two ways: the Fed cuts, or inflation rises faster than the bill yield. The second is a time when the Fed is behind inflation. Units that read only the nominal rate, such as `commodity-futures-restrictive-policy`, can't tell it from a tightening.
- Who loses: producers who sell futures to hedge while the Fed is behind inflation, and investors who hold bills at a real yield that falls.
- Why a trader can still earn it after the fact: rate cycles and inflation both move slowly, so a one-year fall in the real rate often continues for some quarters. This is the weak link. If the price jumps at once when the rate falls, nothing is left. Frankel's overshooting model even says that a price above its long-run level should then fall slowly.
- A second weak point: in a recession, the Fed cuts and the real rate falls while demand for raw materials falls too. The rule can then hold the futures through a crash.

## The sources

- Frankel, J. A. (2006). *The Effect of Monetary Policy on Real Commodity Prices*. NBER Working Paper 12713, December 2006. Issue #3824 asks for its review and gives these details. This run read no outside source, so the paper's text and numbers were not checked, and its sample end is not given. The backtest splits at the publication year, **2006**.
- Gorton and Rouwenhorst (2006), [Facts and Fantasies about Commodity Futures](../../docs/literature/commodity-futures-facts.md): the premium of an equal-weighted index of commodity futures, and its positive correlation with inflation at long horizons.
- Related units here, all with a different signal:
  - `commodity-futures-restrictive-policy` and its family hold the same eight futures while the nominal rate rises. This thesis often takes the other side.
  - `commodities-in-inflation` and its revisions read inflation without the interest rate.
  - `gold-real-yield` and its family read the ten-year real yield, and hold only gold.

I had seen the results of these units before I wrote this rule. I also know the broad history of commodity prices, such as the rise of 2021 to 2022. So the period before today is not fully out of sample for the idea, although the parameters were set with no test.

## What the dependency graph says

The reports on `CL` and `CPIAUCSL` (`docs/tickers/`, section 4) say that the latest build has no usable edge for them. The file `registry/graphs/suggested-edges.json` is empty. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, Yahoo Finance's front months, back-adjusted at each roll by the harness.
- Datasets: `fred` / `DTB3` (daily) and `fred` / `CPIAUCSL` (monthly), each read as known at the time.
- Horizon: `quarterly`.
- Parameters: `days: 252` (daily bill yields, about a year), `year: 12` (monthly CPI values), `percent: 0.01` (turns a CPI growth rate into percentage points).
- Condition: the change of `DTB3` over `days` is below the change over `year` months of twelve-month CPI inflation. That is the same as a real yield below its value a year earlier. There is no threshold.
- Sizing: `weights: equal`, `side: long`. One eighth in each future when the condition holds, else bills.
- Benchmark: the default, the eight futures held long in equal shares.

This is one trial, with the parameters set before any test.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than the benchmark's, and a smaller maximum drawdown. The rule should hold the futures in 2007 to early 2008, 2010 to 2011 and 2021 to early 2022, and hold bills in much of 2005 to 2006, 2013, 2015, 2018 and 2022 to 2023. Yahoo's futures start in about 2000, so there are about 105 quarters and only a few cycles. The deflated Sharpe ratio may fail only because of that.

Refuted if either of these is true:

- The net Sharpe ratio is not above the benchmark's.
- The basket's mean quarterly return in the quarters that the rule holds is not above its mean in the other quarters.

## The result

The harness ran the spec from October 2000 to December 2026 (`backtests/commodity-futures-real-bill-falling.json`), with costs taken off, before UK tax. The benchmark is the eight futures in equal shares, reset each quarter. The verdict is **rejected**.

| | The rule | The eight futures, reset quarterly |
| --- | --- | --- |
| Return a year, net | +2.7% | +4.7% |
| Volatility | 12.1% | 15.7% |
| Sharpe ratio | +0.12 | +0.25 |
| Maximum drawdown | -54.1% | -55.2% |

- It held a position 54% of the time. Costs took 42% of its Sharpe ratio before costs.
- Its deflated Sharpe ratio is 0.73 over one trial, against the level of 0.95. StepM does not reject a zero alpha.
- After costs and tax, its monthly Sharpe ratio over bills is 0.03 below the benchmark's.
- Its drawdown is over the harness's cap of 50%.

| Span | State | The rule | The eight futures |
| --- | --- | --- | --- |
| Oct 2000 to Jan 2001 | bills | +1.6% | -0.3% |
| Jan 2001 to Jul 2002 | held | +0.0% | +1.1% |
| Jul 2002 to Jan 2003 | bills, and live cattle | +1.1% | +4.7% |
| Jan 2003 to Jan 2004 | held | +24.1% | +24.6% |
| Jan 2004 to Jul 2004 | bills, and live cattle | +2.9% | +7.0% |
| Jul 2004 to Oct 2004 | held | -1.0% | -0.7% |
| Oct 2004 to Jan 2005 | bills | +0.3% | -2.5% |
| Jan 2005 to Apr 2005 | held | +7.2% | +7.5% |
| Apr 2005 to Jan 2008 | bills | +12.2% | +73.2% |
| Jan 2008 to Jan 2009 | held | -28.9% | -28.8% |
| Jan 2009 to Jan 2010 | bills | -0.4% | +19.6% |
| Jan 2010 to Jan 2011 | held | +27.9% | +28.2% |
| Jan 2011 to Apr 2011 | bills | -0.2% | +5.9% |
| Apr 2011 to Jul 2012 | held | -9.6% | -9.3% |
| Jul 2012 to Jul 2014 | bills | -0.3% | -7.7% |
| Jul 2014 to Apr 2015 | held | -14.3% | -14.2% |
| Apr 2015 to Apr 2016 | bills | -0.2% | -17.8% |
| Apr 2016 to Jan 2018 | held | +3.3% | +3.6% |
| Jan 2018 to Jan 2020 | bills | +4.0% | +3.3% |
| Jan 2020 to Apr 2021 | held | +19.8% | +20.1% |
| Apr 2021 to Jul 2021 | bills | -0.4% | +10.0% |
| Jul 2021 to Oct 2022 | held | +4.4% | +4.7% |
| Oct 2022 to Jan 2025 | bills | +11.4% | +4.7% |
| Jan 2025 to Dec 2026 | held | +22.9% | +23.2% |

**The thesis is refuted, on both of its tests.**

1. The net Sharpe ratio is below that of the eight futures (+0.12 against +0.25).
2. The eight futures' mean quarterly return was +1.2% in the 53 quarters that the rule held, and +1.7% in the 52 other quarters. The difference has the wrong sign. It is also small against its noise (t of about -0.3), so it does not show that a falling real rate is bad for commodities.

- **One miss cost the most.** The rule held bills from April 2005 to January 2008, and the futures rose 73.2%. The bill yield rose faster than inflation for most of that time. The prices of raw materials rose with it.
- **The recession trap was real.** The thesis named it as a weak point. The rule bought the futures in January 2008, after the first cuts, and held them through the crash. So the drawdown is almost the same as the benchmark's.
- **It was right in some spans.** It held bills from July 2012 to July 2014 and from April 2015 to April 2016, while the futures fell. These gains are smaller than the two losses above.
- **The timing that the thesis expected was partly wrong.** I expected it to hold the futures in 2007, and it held bills. It held them in 2010, in most of 2011 and from July 2021, as expected.

A falling real rate mixes two states with opposite effects: a Fed behind inflation, and a Fed that cuts in a recession. A rule that separates them would be a new trial in this family. It would be a split found after the test, so it would need to say so.

**After the source.** After the publication in 2006, the rule's Sharpe ratio is +0.17 against the benchmark's +0.25, on the harness's basis for the split, and its mean excess is negative. Before it, the figures are +0.87 against +0.89, and the mean excess is negative there too. So there was no edge on either side of the date.

## What it had to do without

- **A sale of live cattle in 2002 and 2004.** Yahoo's bars for `LE` show a volume of zero from July 2002 to July 2004. The harness fills no order in such a bar. So the rule's targets were all bills, but one eighth of the book stayed in live cattle in two half-years. The table marks them.
- **Expected inflation.** The mechanism is about the real rate that holders expect. The rule uses the last twelve months' inflation, which is late at each turn.
- **A long history.** The futures start in 2000, so the sample has only a few rate cycles. It has none of the 1970s or 1980s, when real rates moved most.
- **A stated roll.** Yahoo does not state the roll day of its front-month series. The harness back-adjusts them on an assumed day (#464, #2836).
- **The source's text.** This run was unattended and read no outside source. The rule follows the idea of Frankel (2006) as #3824 states it, and is not a replication.

## Datasets that would help

Recorded under `wanted` in the YAML: back-adjusted continuous futures with a stated roll and history from before 2000.

## Literature

Issue #3824 already asks for the review of Frankel (2006, 2008). `docs/literature/commodity-futures-facts.md` covers Gorton and Rouwenhorst (2006). No new literature issue.
