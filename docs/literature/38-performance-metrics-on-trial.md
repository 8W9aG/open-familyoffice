# Putting 38 Classic Quantitative Performance Metrics on Trial

**Citation.** Szu-Han Huang (Meridian Quantitative Research, [alphaprime.trading](https://alphaprime.trading)). "Putting 38 Classic Quantitative Performance Metrics on Trial: A Multi-Million Strategy Empirical Audit Across 55–112 Global Futures Markets (2008–2026)." Working paper, December 2026, [SSRN 7808961](https://ssrn.com/abstract=7808961). Preprint, no venue given. The paper links no code or data, and it has no funding or conflict statement. Crossref names the author as Soren Huang, and the PDF as Szu-Han Huang. On 2026-12-26, Crossref listed no retraction or update.

**Status.** **Used.** [Which Backtest Metrics Outlive the Source's Date?](../../papers/metrics-after-publication/README.md) asks the same question of this repo's own records (#4412). `scripts/metric_trial_ranks.py` takes the paper's screen and the favourable side of each metric from here. No rule of the verdict depends on the paper.

**Read.** Read on 2026-12-26 from the PDF that the maintainer attached to the issue, 7 pages, created on 10 December 2026. I extracted the text with `pdftotext -layout` and read all of it: the abstract, sections 1 to 4, Table 1 and the references. I also looked at Figures 1 to 4 as images. Values marked "about" are my readings of a chart. The text cites a Table 2, and the PDF has none. I couldn't recompute any result.

## Summary

**Claim.** After a basic screen, most in-sample metrics say nothing about a futures strategy's later Sharpe ratio. A low drawdown and a high profit factor predict a worse one. Time in market, a long holding period, low costs and the annual return predict a better one.

**Method.**

- **The strategies.** 2,222,434 rules on 55 futures in 7 asset classes, on bars of 1 hour, 30 minutes and 5 minutes, long or short, 2008–2026. Within each partition of market, timeframe, window and direction, pairs have an in-sample correlation under 0.50.
- **The second sweep.** 33,353,053 rules on 112 futures, from two batches. Each batch is deduplicated within itself, but not against the other.
- **The split.** 14 to 30 days separate each in-sample window from its out-of-sample window. 38 markets (2008–2024) are exploratory. The other 17 are the confirmation set, from April 2024 to December 2026.
- **The screen.** The "viable pool" keeps an in-sample Sharpe ratio of at least 0.50 and a profit factor of at least 1.20. That leaves 72,148 rules in 673 exploratory and 63 confirmation partitions.
- **The outcome.** For each metric, take the top decile of a partition. Its "lift" is its mean out-of-sample Sharpe ratio less the partition's mean. The horizons are 3 months, 6 months, 1 year and 2.5 years.
- **The test.** Romano and Wolf's step-down control across the 38 metrics, with 1,000 bootstraps that resample clusters of market and window. One more run doubles the transaction costs.

**Findings, as the source reports them.** The lifts are for the viable pool, at the full horizon of 2.5 years. "Confirmation" is the lift on the 17 unseen markets.

| Metric | Exploratory lift (95% interval) | Adjusted p | Confirmation | Costs doubled |
| --- | --- | ---: | ---: | ---: |
| Time in market | +0.0668 [+0.047, +0.088] | 0.0010 | +0.0274 | +0.0185 |
| Longer holding period | +0.0564 [+0.034, +0.079] | 0.0010 | −0.0270 | +0.1148 |
| Low cost drag | +0.0540 [+0.030, +0.077] | 0.0020 | +0.0380 | +0.1224 |
| Annual return | +0.0533 [+0.032, +0.074] | 0.0010 | +0.0182 | +0.0133 |
| Profit factor | −0.0627 [−0.087, −0.037] | 0.0010 | +0.0389 | −0.0039 |
| Tail ratio | −0.0682 [−0.091, −0.045] | 0.0010 | −0.0699 | −0.0741 |
| Lower turnover (fewer trades) | −0.0714 [−0.095, −0.046] | 0.0010 | −0.0222 | −0.0028 |
| Payoff ratio | −0.0730 [−0.094, −0.051] | 0.0010 | −0.0449 | −0.0749 |
| Small worst loss | −0.0800 [−0.107, −0.055] | 0.0010 | −0.0668 | −0.0952 |
| Low maximum drawdown | −0.0824 [−0.107, −0.058] | 0.0010 | +0.0190 | −0.0538 |
| Low Ulcer index | −0.0829 [−0.108, −0.056] | 0.0010 | −0.0114 | −0.0589 |

| Setting | Number | Value |
| --- | --- | --- |
| Viable pool, exploratory | metrics that pass the control | 4 positive, 7 negative, 27 neither |
| Viable pool, confirmation | metrics that pass at 5% | 0 of 38 |
| The same pool, 3 months ahead | lift of win rate, expectancy, profit factor, low drawdown | +0.140, +0.132, +0.108, +0.098 |
| The same, 2.5 years ahead | lift of the same four | +0.004, +0.015, −0.063, −0.082 |
| 112 markets, in-sample Sharpe ratio of at least 0.50 | lift of low drawdown, profit factor, expectancy, win rate | −0.327, −0.315, −0.313, −0.281 |
| The same | lift of the t-statistic (SQN), trade count, low top-5% concentration | +0.199, +0.182, +0.124 |
| The same, on the 17 unseen markets | lift of low drawdown, profit factor, t-statistic | −0.158, −0.167, +0.059 |

## Where the claims go beyond the evidence

**"Survival" is never defined.** The abstract asks what predicts survival, but every number is a difference in mean Sharpe ratio. The paper counts no strategy that failed or lived. The lifts are not correlations or slopes, and they describe the top decile only. The paper doesn't say if the Sharpe ratios are annualised.

**The screen can make the inversion by itself.** The screen selects on the Sharpe ratio and the profit factor, and then the paper ranks the survivors by related metrics. Among rules that all pass, a very low drawdown often means few trades or little time in market. Such a rule's Sharpe ratio is noisier, so more of its pass is luck. The author says much the same: these metrics "primarily select under-sampled lucky paths". That is a fact about the screen, not about drawdown. The paper has no control for trade count or time in market, so it can't say how much of the effect is selection.

**Without the screen, low drawdown predicts a better Sharpe ratio.** Figure 3 plots the lift over all the strategies. It is about +0.10 for low drawdown, +0.17 for the profit factor and +0.19 for the Sharpe ratio. The text never gives these numbers.

**Only four of the seven "invert".** In Figure 3, the payoff ratio, the tail ratio and a small worst loss are already negative before the screen, at about −0.05 to −0.07. The strongest positive metric inverts too: time in market goes from about −0.21 to +0.07. The paper doesn't mention it.

**The confirmation set doesn't support the drawdown result.** In Table 1, low drawdown and the profit factor are both positive on the 17 unseen markets (+0.0190 and +0.0389). Section 4 says that the inversion "persists on all 17 sealed unseen markets". That comes from the other sweep, with another screen.

**The four positive metrics fail there too.** None of the 38 passes on the unseen markets, and the longer holding period changes sign (−0.0270). The verdict "POSITIVE" in Table 1 rests on the exploratory markets only.

**The confirmation set is too small to refute much.** It has 63 partitions against 673. If the error scales with the square root of that count, its intervals are about 3.3 times as wide, or about ±0.07. That is my estimate. A lift of 0.05 would not show. So "0 of 38" is weak evidence in both directions.

**The two sweeps disagree.** Section 4 says that "the exact same inversion repeats". But expectancy goes from +0.015 to −0.313, and the win rate from +0.004 to −0.281. The t-statistic is among the 27 null metrics in the first sweep, and it leads the second at +0.199. The second screen names only the Sharpe ratio, not the profit factor. The paper gives no intervals for this sweep, and doesn't explain the gap.

**The takeaways overstate the tables.** The author says that sample size survives "across regimes". The trade count is null in the main pool (Figure 1). Fewer trades predict badly there, and a longer holding period predicts well, although the two usually go together. The paper doesn't discuss this.

**The effects are small, and they vary.** The largest lift in Table 1 is 0.083 of a Sharpe ratio. In Figure 4, low drawdown is positive for crypto (+0.053) and near zero for metals (+0.010).

**The strategies are a black box.** The paper doesn't say how the rules were generated, what costs they paid, or how long the in-sample windows are. It doesn't define most of the 38 metrics. The author's firm has a trading website, and nothing here can be checked from outside.

**Credit.** The author holds out markets and years, controls the family-wise error, removes drift by partition, and reports that nothing passes on the held-out set.

## Use in this repo

**The drawdown cap stands.** `MAX_DRAWDOWN` in `open_familyoffice/evaluation/verdict.py` is a limit of 50% on risk (#3118). It isn't a forecast, and it doesn't rank units by how low their drawdown is. The paper compares the lowest decile with the average. It says nothing about units with very large drawdowns, which are the only ones that the cap stops.

**M5's note doesn't conflict with this paper.** `docs/soundness.md` says that drawdown persists, with an R² of 0.34 from [All That Glitters](all-that-glitters.md). There, the in-sample drawdown predicts the later drawdown. Here, it is asked to predict the later Sharpe ratio. Both can hold. M5 now says so, and warns against a low drawdown as a sign of edge.

**Sortino as a target and Sortino as a filter are different things.** The project climbs a Sortino ratio measured out of sample (M3). The paper finds that the in-sample Sortino ratio adds nothing once a rule has passed a Sharpe screen. That agrees with All That Glitters, which gives an R² of 0.02 for it. It supports no change to the target. It supports what the verdict does now: it doesn't rank units by their backtest's Sortino ratio.

**The deflated Sharpe ratio isn't tested here.** The paper cites it, but it isn't among the metrics in Figure 1. The nearest ones are the t-statistic and the Sharpe ratio per degree of freedom, and both are null after the screen. The DSR corrects for the number of trials and the length of the record. That is the fault the author blames: lucky paths with few samples.

**Our costs are already in the return.** Low cost drag has the largest lift of the four positive metrics on the unseen markets (+0.0380) and under doubled costs (+0.1224). The harness judges every unit after costs and tax, so a unit with a high drag already pays for it. A separate gate would count it twice.

**On our own records, the drawdown result stays open.** #4412 tested seven metrics on 738 strategies, split at each source's date ([paper](../../papers/metrics-after-publication/README.md)). Inside the screen, a shallow drawdown had a rank correlation of +0.06 with the later Sharpe ratio. The 95% interval is −0.25 to +0.31. A screen on the raw Sharpe ratio gave −0.20 (−0.40 to +0.05). So our records neither show nor exclude an inversion. The two studies agree on the signs of time in market, the holding period and low cost drag. None of ours passes StepM inside the screen.
