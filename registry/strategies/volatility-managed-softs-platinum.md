# A volatility-managed basket of softs and platinum futures

Draw `draw-1211005553`: the second trial in the family of [`volatility-managed-softs-metals`](volatility-managed-softs-metals.md). It repeats that rule without MGC, because of an error in MGC's data.

## In brief

- **Claim:** A long basket of softs and platinum futures, scaled by the inverse of its past month's variance, beats the same basket held at a fixed weight.
- **Rule:** Each month hold CT, KC, CC, SB and PL equally, scaled to 15% volatility over the past 21 days, at a gross of at most 2.
- **Result:** Sharpe +0.09 against buy and hold's +0.17 from 1998 to 2026, with a drawdown of 78% against 70%; rejected.

## Thesis

**Why a second trial.** The first trial held CT, KC, CC, SB, PL and MGC. Yahoo's `MGC=F` series is quoted at a tenth of its scale from its first bar, 2010-10-04, to 2012-04-25: about 164 where gold traded near 1,640. On 2012-04-27 it jumps to 1,664.80. So the series shows a gain of 914% on that day, which no one could trade. The first trial's record has a return of +185% on that day, and the benchmark's has +217%. That one day gives most of each one's measured volatility, so its Sharpe ratios do not measure the rule. The grammar cannot remove one bad bar, and a data fix on the Volume is not part of this run. So this trial drops MGC. This choice was made from the data error, before this trial ran. The first trial's result stays published, and the family counts both.

**The claim, the mechanism and the sources** are the same as in the first trial: Moreira and Muir (2017), with its sample end in 2015 and the working paper in 2016. A long basket of softs and platinum futures, scaled each month by the inverse of its variance over the past month, earns a higher Sharpe ratio than the same basket held at a fixed weight.

**What the dependency graph says.** `docs/tickers/` has no report on CT, KC, CC, SB or PL. So the rule rests on no edge.

**The exact rule.** At the start of each month, hold CT, KC, CC, SB and PL long in equal weights. Scale the whole basket by `c` over its annualised variance of its last 21 daily returns, with a gross of at most 2. The rest earns the bill rate. The parameters are the first trial's: `window: 21`, `target: 0.0225` (15% a year, squared) and `leverage: 2`. The five markets have low correlations, so 15% still gives a gross near 1 in an average month. No other value is tried.

**The benchmark.** Buy and hold of the same five tickers in equal shares.

**The result expected.** A Sharpe ratio above the benchmark's, with a smaller largest drawdown.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean excess over the benchmark at or below 0 after costs. Also a mean excess at or below 0 after the end of 2015.

## Result

**The test.** `scripts/backtest.py volatility-managed-softs-platinum --family`, the second trial in the family of `volatility-managed-softs-metals`, on Yahoo's continuous front months of CT, KC, CC, SB and PL, from 1998-01-05 to 2026-12-10 (7,267 daily periods, rebalanced monthly). PL starts in 1998, and the softs start in 2000. The benchmark is buy and hold of the same five. The verdict read the benchmark reset each month.

**The verdict: rejected.** The thesis did not hold.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +5.4% | +7.0% | +6.1% |
| Volatility | 17.0% | 18.1% | |
| Sharpe ratio | +0.26 | +0.34 | +0.30 |
| Max drawdown | −68.2% | −59.9% | −63.8% |

- The scaling hit its volatility target: 17.0% a year against the target of 15%, at a mean gross of 0.95. But it lowered the volatility only from 18.1% to 17.0%, and it lowered the return more.
- The mean excess over the benchmark after costs and tax is −0.000260 a period. The DSR is 0.908 against the level 0.95, over 2 trials. StepM does not reject a zero alpha. The place in the null of random exposure is the 46th percentile (p = 0.54).
- **Note (2026-12-25, #4251):** The rule is idle in 20 periods only, so that null had too few placements. Circular shifts of the exposure put the rule at the 22nd percentile (p = 0.78). The verdict stays `rejected`.
- Costs take 37% of the Sharpe ratio before costs, over Carver's limit of a third. The monthly rescaling of five futures trades more than a fixed basket.

**Where it helped and where it lost.** The rule did what the paper says in a crash. From January 2008 to June 2009 it gained 29%, against 1% for the benchmark, because it cut exposure when the variance rose in late 2008. It lost in the long fall of these markets after 2011. Its largest drawdown, −68%, ran from 2011-03-07 to 2019-08-19. In that span it lost 68% and the benchmark lost 59%. The fall was slow and calm: the basket moved 15.1% a year, so the rule held a gross above 1 while prices fell, and its own volatility was 18.7% a year. That is the risk of the "lever up in calm months" half of the rule: a calm market is not always a market with a high premium. In 2023 and 2024, when cocoa and coffee rose fast, it gained 84% against 63%.

**After the source.** The split is at the paper's sample end, 2015-12-31. Before it, the Sharpe ratio was +0.38 against the benchmark's +0.45, with a mean excess of −0.000072 a period. After it, the Sharpe ratio was +0.41 against the benchmark's +0.49, with a mean excess of −0.000065 a period, over 2,753 periods. The rule did not beat the basket on either side of the split.

**Against the first trial.** The first trial with MGC is labelled `candidate`. That label comes from a data error in MGC on 2012-04-27 (see its write-up). This trial is the clean test, and it rejects the thesis.

**What it had to do without.**

- Back-adjusted series with a stated roll. All five are Yahoo's front months with unadjusted rolls (#464). A roll jump adds to the variance that the rule divides by, so the rule may cut exposure after a roll and not after a real shock.
- PL has half its daily bars missing from 2006 to 2009 (#2219).
- Gold. Without MGC, the basket has no gold, which was the market with the lowest volatility of the six.

**Datasets that would help.** See `wanted` in the spec.

**Literature issues.** None opened. The sources have pages in `docs/literature/`, and Liu, Tang and Zhou (2019) is #1439.
