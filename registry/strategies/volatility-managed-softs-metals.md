# A volatility-managed basket of softs and metals futures

Draw `draw-1211005553`: an explore draw in futures at the monthly horizon. It is a new unit with no family.

## In brief

- **Claim:** A long basket of softs and metals futures, scaled by the inverse of its past month's variance, beats the same basket held at a fixed weight.
- **Rule:** Each month hold CT, KC, CC, SB, PL and MGC equally, scaled to 15% volatility over the past 21 days, at a gross of at most 2.
- **Result:** Sharpe +0.30 against buy and hold's +0.37 from 1998 to 2026, with a drawdown of 67% against 58%, after MGC's bad bars left the read; rejected.

## Thesis

**The claim.** Each month, scale a long basket of six commodity futures by the inverse of its variance over the past month. Here the six are cotton, coffee, cocoa, sugar, platinum and micro gold. Scaled this way, the basket earns a higher Sharpe ratio than the same basket held at a fixed weight. The basket's variance persists from one month to the next, but its return in the next month does not rise with it. So less exposure in volatile months and more in calm months improves the ratio of return to risk.

**The mechanism.** Moreira and Muir (2017) find this for equity factors and for currency carry. A high-variance month predicts a high variance next month, but not a higher return. So the price of risk is low after a shock. In softs and metals, a shock comes from weather, crop reports, a strike at a mine or a change in a country's export rules. Such a shock raises the volatility for weeks, and the front-month price jumps both up and down. The investor who loses to the rule holds a fixed exposure through the shock: an index fund or a producer's hedge. The rule takes less of the risk in these months, and it adds risk when the market is calm, when the premium for each unit of risk is higher.

**The sources.**

- Moreira and Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4) ([review](../../docs/literature/volatility-managed-portfolios.md)). Its sample ends in 2015, and the working paper came out in 2016 (NBER w22208), as the review states. The spec gives `sample_end: 2015` and `published: 2016`, so the harness splits the run at the end of 2015. The paper tests equity factors and FX carry, not commodities. So this unit tests whether the result carries over to a market that the paper did not test.
- Cederburg, O'Doherty, Wang and Yan (2020) are the critique. The review says that they find that a constant chosen on the whole sample drives much of the paper's alpha. This rule fixes its constant here, before the test, and it does not pick it on the sample.
- Gorton and Rouwenhorst's facts on commodity futures ([review](../../docs/literature/commodity-futures-facts.md)) give the basket's own premium. It is small after 2004, so a long basket may earn little before scaling.

**What the dependency graph says.** `docs/tickers/` has no report on CT, KC, CC, SB, PL or MGC. So this run reads no edges into them, and the rule rests on no edge.

**The exact rule.** At the start of each month:

1. Hold CT, KC, CC, SB, PL and MGC long in equal weights, with each ticker that has a price. MGC lists later than the others, and the basket takes it in when it lists.
2. Compute the basket's annualised variance over its last 21 daily returns.
3. Scale the whole basket by `c` over that variance, with a gross of at most 2. The rest earns the bill rate.

The parameters:

- `window: 21`, about one month of trading days, as in the paper.
- `target: 0.0225`, which is a volatility of 15% a year, squared. The six markets each move about 25% to 35% a year, and their correlations are low, so an equal basket moves about 13% to 18% a year. So 15% gives a gross near 1 in an average month. It is set here, before the test, and not fitted to the sample.
- `leverage: 2`, the largest gross. The paper levers up in calm months with no cap. Futures need little cash, so a gross of 2 is possible, and it keeps a very calm month from making a very large position.

These three values are set before the test, and no other value is tried in this trial.

**The benchmark.** The default: buy and hold of the same six tickers in equal shares, with MGC added when it lists. That is the unmanaged basket, which the paper compares its rule with.

**The result expected.** A Sharpe ratio above the benchmark's, with a smaller largest drawdown. In the paper the gain in the Sharpe ratio is about a third or more for the market. Here it may be smaller, because a commodity's volatility shocks are often up moves in price, such as cocoa in 2023 and 2024. The rule cuts exposure in those months too.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean excess over the benchmark at or below 0 after costs. Also a mean excess at or below 0 after the end of 2015, the paper's sample end.

## Result

**Note, 2026-12-12: the verdict is now `rejected`.** #2625 removed MGC's daily bars before 2012-04-27 from each read of the store, because Yahoo quotes them at a tenth of their scale. The rerun on 2026-12-12 has a Sharpe ratio of +0.30 against buy and hold's +0.37, a volatility of 17.6% a year against 17.4%, and a drawdown of 66.7% against 58.1%. The DSR is 0.940 over the family's 2 trials, below the level of 0.95. The mean excess over the benchmark is −0.000306 a period, and the place in the null of random exposure is the 32nd percentile. After the paper's sample end, the Sharpe ratio is +0.49 against the benchmark's +0.60. So the thesis did not hold, as the second trial found. The text below is the first run's, with the bad bar.

**The test.** `scripts/backtest.py volatility-managed-softs-metals`, the first trial in its family, on Yahoo's continuous front months of CT, KC, CC, SB, PL and MGC, from 1998-01-05 to 2026-12-10 (7,267 daily periods, rebalanced monthly). The benchmark is buy and hold of the same six.

**The verdict: candidate, from bad data.** The label does not show that the thesis held. Most of the result comes from one bar with a data error.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +10.4% | +12.9% | +10.2% |
| Volatility | 38.7% | 55.3% | |
| Sharpe ratio | +0.31 | +0.38 | +0.34 |
| Max drawdown | −53.5% | −78.9% | −42.9% |

**The error in MGC.** Yahoo's `MGC=F` series is quoted at a tenth of its scale from its first bar, 2010-10-04, to 2012-04-25. The close is near 164 where gold traded near 1,640. On 2012-04-27 the close jumps from 164.10 to 1,664.80, a gain of 914% that no one could trade. The data-quality check flags it ("3 suspect moves, first 2012-04-27"), but it does not change the verdict. In the record, the strategy gains +185% on that day and the benchmark gains +217%.

- That one day gives most of the measured volatility. Without it, the strategy's volatility is 17.6% a year, near its target of 15%, and the benchmark's is 37.8%.
- It also skews the returns. That is why the DSR is 0.999 over the family's 2 trials, and it is the only reason that the unit is a candidate.
- The thesis's tests fail even with that day included. The Sharpe ratio, +0.31, is below buy and hold's +0.38. The mean excess over the benchmark after costs and tax is −0.000431 a period. StepM does not reject a zero alpha. The place in the null of random exposure is the 21st percentile (p = 0.79).

**After the source.** The split is at the paper's sample end, 2015-12-31. Before it, the Sharpe ratio was +0.37 against the benchmark's +0.36, with a mean excess of −0.00018 a period. After it, the Sharpe ratio was +0.49 against the benchmark's +0.56, with a mean excess of −0.00063 a period, over 2,753 periods. So the rule did not beat the basket after the paper's sample.

**The second trial.** The same rule without MGC is [`volatility-managed-softs-platinum`](volatility-managed-softs-platinum.md). It is rejected, with a Sharpe ratio of +0.26 against buy and hold's +0.34. That is the clean test of the thesis, and the thesis did not hold.

**What it had to do without.**

- Correct MGC bars before 2012-04-27. Issue #2625.
- Back-adjusted series with a stated roll. All six are Yahoo's front months with unadjusted rolls (#464), so each roll is a jump in the returns. A jump also adds to the variance that the rule divides by.
- PL has half its daily bars missing from 2006 to 2009 (#2219).

**Datasets that would help.** Back-adjusted futures for the six markets, such as Norgate Futures, would remove the roll jumps and the MGC error. They would most likely not change the result of the second trial.

**Literature issues.** None opened. Moreira and Muir (2017) and the reply of Cederburg et al. (2020) have pages, [`volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md) and [`volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). Liu, Tang and Zhou (2019) is #1439.
