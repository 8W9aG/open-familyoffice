# A volatility-managed basket of softs and platinum futures

Draw `draw-1211005553`: the second trial in the family of [`volatility-managed-softs-metals`](volatility-managed-softs-metals.md). It repeats that rule without MGC, because of an error in MGC's data.

## Thesis

**Why a second trial.** The first trial held CT, KC, CC, SB, PL and MGC. Yahoo's `MGC=F` series is quoted at a tenth of its scale from its first bar, 2010-10-04, to 2012-04-25: about 164 where gold traded near 1,640. On 2012-04-27 it jumps to 1,664.80. So the series shows a gain of 914% on that day, which no one could trade. The first trial's record has a return of +185% on that day, and the benchmark's has +217%. That one day gives most of each one's measured volatility, so its Sharpe ratios do not measure the rule. The grammar cannot remove one bad bar, and a data fix on the Volume is not part of this run. So this trial drops MGC. This choice was made from the data error, before this trial ran. The first trial's result stays published, and the family counts both.

**The claim, the mechanism and the sources** are the same as in the first trial: Moreira and Muir (2017), with its sample end in 2015 and the working paper in 2016. A long basket of softs and platinum futures, scaled each month by the inverse of its variance over the past month, earns a higher Sharpe ratio than the same basket held at a fixed weight.

**What the dependency graph says.** `docs/tickers/` has no report on CT, KC, CC, SB or PL. So the rule rests on no edge.

**The exact rule.** At the start of each month, hold CT, KC, CC, SB and PL long in equal weights. Scale the whole basket by `c` over its annualised variance of its last 21 daily returns, with a gross of at most 2. The rest earns the bill rate. The parameters are the first trial's: `window: 21`, `target: 0.0225` (15% a year, squared) and `leverage: 2`. The five markets have low correlations, so 15% still gives a gross near 1 in an average month. No other value is tried.

**The benchmark.** Buy and hold of the same five tickers in equal shares.

**The result expected.** A Sharpe ratio above the benchmark's, with a smaller largest drawdown.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean excess over the benchmark at or below 0 after costs. Also a mean excess at or below 0 after the end of 2015.
