# Commodity futures while the labour market is tight

Draw `draw-1224170521`: a revise draw for a quarterly strategy in the commodities market. It revises `commodities-while-unemployment-falls`, as trial 3 of its family. This thesis was committed before any test.

## In brief

- **Claim:** Commodity futures earn more than bills while US unemployment is low against its ten-year mean, not while it is only falling.
- **Rule:** Each quarter, hold eight commodity futures equally while three-month mean unemployment is at or below its ten-year mean, else bills.
- **Result:** Sharpe +0.10 against the eight futures' +0.25 from 2000 to 2026, with a drawdown of 45% against 55%; rejected.

## The claim

Commodity futures earn more than bills while the US labour market is tight, and not while it is only getting better. At the start of each quarter, hold eight commodity futures in equal shares while the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then) is at or below its mean over the last ten years. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than the eight futures held long in equal shares.

## What failed in the parent, and what this changes

The parent held five commodity ETFs while unemployment was at or below its value a year earlier. Its verdict was **rejected**: Sharpe -0.17 against the five funds' +0.12 from 2006 to 2026. Trial 2, `commodities-unless-unemployment-jumps`, was also rejected: Sharpe +0.21 against +0.12, with all of its gain from one exit in 2008. This trial changes two things.

- **The signal is a level, not a change.** The parent bought from late 2010, when unemployment was falling but still very high. It then held bills from October 2023, when unemployment was rising but still low. In both cases the change and the level disagreed, and the change was wrong. A fall from a high level says that idle capacity is being used up. It does not say that capacity is short.
- **The sample is longer.** The DB funds start in 2007, so the first two trials saw two recessions. Yahoo's futures start in 2000. They add the recession of 2001 and the rise in commodity prices from 2002 to 2007. The parent asked for this under `wanted`.

**This revision carries hindsight.** I chose the level after I read the parent's table of spans, so I know that it avoids part of the fall after 2010 and holds the funds from 2023. I also expect it to hold bills for much of 2002 to 2005 and from mid-2020 to 2021, when commodities rose. The years 2000 to 2006 are new to the family. The family's deflated Sharpe ratio counts three trials.

## The mechanism

- The theory of storage says that the premium on a commodity future depends on stocks in a way that is not linear. When stocks are low, a holder of the physical good values it highly, and futures earn more. When stocks are ample, a further change in demand matters little (`docs/literature/commodity-futures-fundamentals.md`).
- A tight labour market comes late in an expansion, after demand has been high for years. Stocks should then be low. Early in an expansion, unemployment falls but stocks and idle capacity are still large.
- Who loses: producers who sell futures to hedge when stocks are low, and so pay for insurance when it is dear.
- The weak points are known. US unemployment is a gauge of US demand only, and it says nothing about supply. Prices also recover before the labour market is tight, so the rule misses the first part of each recovery. In 2014, unemployment was near its ten-year mean, because that mean held the recession. So the rule can hold the futures through the fall in oil that year.

## The sources

- Gorton, G. B., Hayashi, F. and Rouwenhorst, K. G. (2013). *The Fundamentals of Commodity Futures Returns*. Review of Finance 17(1) (`docs/literature/commodity-futures-fundamentals.md`). It was published in **January 2013**. The page gives no sample end, so this thesis gives none. The backtest splits at the publication. The page read the abstract and a summary, not the full paper. The paper links premiums to stocks. The link from unemployment to stocks is this thesis's own.
- `commodities-while-unemployment-falls` and `commodities-unless-unemployment-jumps` are the first two trials of the family.

## What the dependency graph says

`docs/tickers/CL.md` and `docs/tickers/ZC.md` say that the latest build has no usable edge for either. The other six futures have no report. This thesis uses no edge from the graph.

## The exact rule

- Tickers: `CL`, `ZC`, `ZW`, `ZS`, `LE`, `GC`, `SI`, `HG`, from Yahoo Finance. They are the eight futures of `commodity-futures-restrictive-policy`, taken as they are.
- Dataset: `fred` / `UNRATE`, read as known at each bar.
- Horizon: `quarterly`.
- Parameters: `smooth: 3` and `decade: 120` (monthly values), and `zero: 0`. None is tuned.
- Condition: `difference(mean(series(fred.UNRATE), smooth), mean(series(fred.UNRATE), decade)) <= $zero`.
- Sizing: `weights: equal`, `side: long`, an eighth each when the condition holds, else bills.
- Benchmark: the default, the eight futures held long in equal shares.

## The result expected, and what refutes it

Expected: the rule holds the futures for about half to two thirds of the time. Its Sharpe ratio is above the benchmark's, and its maximum drawdown is smaller, because it holds bills from 2008 to about 2013. The deflated Sharpe ratio will probably fail, because there are only about four spells of a tight labour market in the sample.

Refuted if either of these is true:

1. The net Sharpe ratio is not above that of the eight futures.
2. The eight futures' mean quarterly return is not higher in the quarters held than in the other quarters.

## The result

The harness ran the spec from October 2000 to December 2026 (`backtests/commodity-futures-tight-labour.json`), with costs taken off, before UK tax. The benchmark is the eight futures in equal shares, reset each quarter. The verdict is **rejected**.

| | The rule | The eight futures, reset quarterly |
| --- | --- | --- |
| Return a year, net | +2.4% | +4.7% |
| Volatility | 11.1% | 15.7% |
| Sharpe ratio | +0.10 | +0.25 |
| Maximum drawdown | -45.0% | -55.2% |

- It held the futures 63% of the time. Costs took 45% of its Sharpe ratio before costs.
- Its deflated Sharpe ratio is 0.37 over the family's three trials, against the level of 0.95. StepM does not reject a zero alpha.
- After costs and tax, its monthly Sharpe ratio is 0.04 below the benchmark's.

| Span | State | The rule | The eight futures |
| --- | --- | --- | --- |
| Oct 2000 to Mar 2003 | held | -4.7% | +2.7% |
| Mar 2003 to Oct 2005 | bills | +4.5% | +47.7% |
| Oct 2005 to Jan 2006 | held | +6.4% | +6.7% |
| Jan 2006 to Apr 2006 | bills | +0.9% | +4.5% |
| Apr 2006 to Jul 2008 | held | +80.3% | +80.7% |
| Jul 2008 to Apr 2014 | bills | +0.6% | -18.2% |
| Apr 2014 to Jul 2020 | held | -32.4% | -32.2% |
| Jul 2020 to Oct 2021 | bills | -0.2% | +36.9% |
| Oct 2021 to Dec 2026 | held | +42.4% | +42.9% |

**The thesis is refuted, on both of its tests.**

1. The net Sharpe ratio is below that of the eight futures (+0.10 against +0.25).
2. The eight futures' mean quarterly return was +1.2% in the 66 quarters held, and +1.9% in the 39 other quarters. The difference has the wrong sign. It is also small against its noise (t of -0.4), so it does not show that a tight labour market is bad for commodities.

The drawdown is ten points smaller, as expected, but the rule was in bills for more than a third of the time.

- **The level fixed what it was chosen to fix, and no more.** It left in July 2008 and stayed out until April 2014, while the futures lost 18%. It held them from October 2021, through the years that the parent missed.
- **It missed two recoveries.** The futures rose 47.7% from March 2003 to October 2005 and 36.9% from July 2020 to October 2021, while unemployment was above its ten-year mean. The thesis named this weak point before the test. It cost more than the exit of 2008 saved.
- **It held through 2014 to 2020.** The ten-year mean held the recession, so an ordinary labour market looked tight. The futures lost a third of their value.
- **The new years did not help.** Three of the four spans in bills cost money, and one of the two large misses is in the years that the family had not seen.

Three trials have now read US unemployment as a change, a jump and a level. None passes. Only the jump rule beat its benchmark's Sharpe ratio, and one exit made that gain. The labour market does not seem to be a useful gauge for a long commodity book, so I would not revise this family again on `UNRATE` alone.

**After the source.** After the publication in 2013, the rule's Sharpe ratio is +0.04 against the benchmark's +0.26, and its mean excess is negative. Before it, the figures are +0.65 against +0.47 on the same basis, but the mean excess is negative there too.

**The family's other records.** The deflated Sharpe ratio of each earlier trial now counts three trials: 0.06 for `commodities-while-unemployment-falls` and 0.57 for `commodities-unless-unemployment-jumps`. Both verdicts stay rejected.

## What it had to do without

- **A direct measure of stocks.** The mechanism is about stocks of physical goods. Unemployment stands in for them, and it can be a poor stand-in.
- **A US measure for a world market,** as in the first two trials.
- **A long history.** The futures start in 2000, so the sample has only about four spells of a tight labour market.
- **A stated roll.** Yahoo does not state the roll day of its front-month series. The harness back-adjusts them on an assumed day (#464, #2836).
- **A like-for-like comparison.** This trial changed the signal and the tickers together. So its figures cannot be set directly against those of the first two trials, which hold five ETFs from 2006.

## Datasets that would help

Recorded under `wanted` in the YAML: back-adjusted continuous futures with a stated roll and history from about 1980.

## Literature

The thesis cites Gorton, Hayashi and Rouwenhorst (2013), which `docs/literature/commodity-futures-fundamentals.md` covers. No new literature issue.
