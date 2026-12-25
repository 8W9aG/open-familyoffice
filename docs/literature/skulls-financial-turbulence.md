# Skulls, Financial Turbulence, and Risk Management

**Citation.** Mark Kritzman and Yuanzhen Li (both at Windham Capital Management, Cambridge, Massachusetts). "Skulls, Financial Turbulence, and Risk Management." *Financial Analysts Journal* 66(5), September/October 2010, pp. 30–41. [doi.org/10.2469/faj.v66.n5.3](https://doi.org/10.2469/faj.v66.n5.3). The copy read is on [top1000funds.com](https://www.top1000funds.com/wp-content/uploads/2010/11/FAJskulls.pdf). The article links no code or data. Its sources include Windham, the authors' employer, for Table 3, and State Street Associates for Figure 5.

**Status.** **Planned.** #3914 would test the paper's rule on this repo's G10 carry book, against random timing and a volatility target. No code uses the paper yet.

**Read.** Read on 2026-12-23 from the text of the published PDF, 12 pages. A model (Claude) read it. I have the body, all six tables, Appendix A and most of the end notes in the source's own words. I did not read the last lines of the notes, which include part of note 7 on the carry strategy, or the reference list. I did not see the figures, only their captions and notes.

## Summary

**Claim.** A single index of how unusual a period's returns are, given their past, coincides with known crises. It can improve stress tests and portfolios, and a carry strategy scaled by it performs "substantially" better.

**Method.**

- **The index.** For the vector of returns $y_t$, with mean $\mu$ and covariance $\Sigma$, turbulence is $d_t = (y_t - \mu)\Sigma^{-1}(y_t - \mu)'$. This is the square of the Mahalanobis distance. It rises with large moves, and also when assets that usually move together move apart.
- **Persistence.** The average index over the 5, 10 and 20 days after a day in the most turbulent 10%, in seven markets.
- **Stress tests.** Value at risk (VaR) from the covariance of the turbulent months, with losses counted within the horizon. The comparison is with full-sample VaR at the horizon's end.
- **Portfolios.** Two optimisers that give turbulent periods more weight. Each of 1,000 trials trains on a random half of the data from 1973 to 2009 and tests on the other half.
- **The carry rule.** Each day, take the 30-day average of the turbulence of the G-10 currencies. Rank it in quintiles of a trailing three-year window. Hold 20%, 40%, 60%, 80% or 100% of the carry strategy, with a one-day lag. The same rule then runs on the VIX, the swap spread, the TED spread and the yield spread.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| US and non-US stocks, both above one standard deviation | correlation | −17% |
| US and non-US stocks, both below one standard deviation | correlation | +76% |
| Global assets, next 5 and 20 days (Table 1) | normalised turbulence | 2.31, 2.13 |
| Currencies, next 5 and 20 days (Table 1) | normalised turbulence | 2.08, 1.80 |
| Moderate portfolio, full-sample VaR, 1%, 5 years (Table 3) | loss | 9.90% |
| Moderate portfolio, turbulent VaR within the horizon (Table 3) | loss | 35.10% |
| Moderate portfolio, January 2007 to September 2009 (Table 3) | maximum drawdown | 35.50% |
| Conditioned mean-variance portfolio, turbulent periods (Table 4) | share of trials won | 85% |
| Conditioned mean-variance portfolio, all periods (Table 4) | share of trials won | 45% |

Table 6 gives the carry strategy under each filter.

| Filter | Return | Standard deviation | Information ratio | Skewness |
| --- | --- | --- | --- | --- |
| None | 2.81% | 5.55% | 0.51 | −0.48 |
| Turbulence index | 3.02% | 3.29% | 0.92 | −0.15 |
| VIX | 1.98% | 3.95% | 0.50 | −0.26 |
| Five-year swap spread | 2.67% | 4.04% | 0.66 | −0.25 |
| TED spread | 2.21% | 3.51% | 0.63 | −0.31 |
| Yield spread, 10-year less 2-year | 2.10% | 3.07% | 0.68 | −0.56 |

## Where the claims go beyond the evidence

**Most of the evidence is in sample.** Figure 4, Figure 5 and Table 1 use the mean and covariance of the full sample. Table 1 also sets its 10% threshold there. Figure 5 compares returns in the same periods that the index calls turbulent, so it is not a forecast.

**The carry rule is only partly shown to be causal.** The quintiles use a trailing window and a one-day lag. The text that I read does not say which sample gives the rule's mean and covariance. If it is the full sample, the index knows the crisis of 2008 in advance.

**The random halves are not a walk-forward test.** Table 4 trains on months that come after some of its test months. The text also says that the conditioned portfolios won "almost as often in all market conditions". They won in 45% and 41% of the trials, so they lost more often than they won.

**No control for luck in the timing.** The paper has no random gate, interval or test. The table gives no dates for the carry result either. Five signals were tried, and the paper's own signal is the best of them.

**The gain is not only from holding less, by its own numbers.** This is my arithmetic, not the paper's. A constant exposure leaves the ratio of return to risk unchanged, at 0.51. If the quintiles were equally full, the mean exposure would be 60%. A constant 60% would earn 1.69% at a risk of 3.33%. The rule earned 3.02% at 3.29%. So the gain is from the timing, but nothing shows that this timing is better than chance.

**One strategy and no costs.** The rule is tested on one naive carry book. The text that I read mentions no spread, commission or cost of changing the exposure. The filter can change its weight on any day, while the carry book rebalances monthly.

**Table 5 does not say which way its quintiles run.** It gives the first quintile 20% and the fifth 100%. The text says that exposure is "in inverse proportion to turbulence". So the first quintile must be the most turbulent. The paper never says this, and a reader who takes the first quintile as the calmest gets the opposite rule.

**The stress test changes two things at once.** Table 3 changes both the covariance and the way that losses are counted, so it does not show which one matters. It is also checked on one crisis.

**A small mismatch.** The body puts the most turbulent quartile in the turbulent subsample. Appendix A puts the threshold at the 70th percentile.

**Credit.** The authors state that turbulence is a relative measure, and that it does not say when an extreme event will come. They lag the carry rule by a day, and compare their index with four other signals.

## Use in this repo

**The paper tested both factors of the repo's regime model.** `open_familyoffice/evaluation/conditions.py` reads the VIX and the 10-year less 2-year yield spread. As filters for carry in Table 6, they give 0.50 and 0.68, against 0.51 unfiltered. So the paper finds nothing in the VIX for carry. It says that the assets' own returns are the better signal.

**The repo's turbulence score ignores correlations.** The first fit in `conditions.py` starts from a sum of squared standardised factors. That is the paper's index with all correlations set to zero. The score only starts the fit, so this is not an error. #2230 asks if such a score should also order the conditions. The paper's form is then a candidate, and it would count as a trial (#7).

**Exposure or timing.** `papers/regime-gates-random/` ran the control that this paper lacks. The regime gate's mean Sharpe ratio was 0.14 below the median of random gates that hold as much, over 49 strategies. That gate reads the market, and this index would read the strategy's own assets, so the result does not settle the question here. It shows why the control is needed.

**The repo's own carry gates.** All are net of costs, and all were rejected. They hold the two highest-carry pairs of seven and short the two lowest.

| Strategy | Held while | Span | Sharpe ratio | Seven pairs held |
| --- | --- | --- | --- | --- |
| `g10-fx-carry` | always, quarterly | 2003–2026 | +0.10 | +0.22 |
| `g10-fx-carry-high-vix` | the VIX is high | 2003–2026 | −0.11 | +0.22 |
| `fx-carry-calm-dollar` | the dollar's volatility is low | 2007–2026 | +0.17 | +0.14 |

The third is the nearest to the paper's rule. On its own span, the ungated book had a Sharpe ratio of +0.07, so the gate helped a little. It lost 4.7% in 2008, against 18.2% for the ungated book, but it missed most of the recovery in 2009. The paper gives no dates for its carry test. It came out in 2010, so it can hold little of what followed the crisis.

**What would change.** #3914 tests the paper's rule with a covariance from past days only. Its controls are random shifts, a volatility target, the VIX and an index without correlations. The seven dollar pairs are registered, so it needs no new data.

**The matrix profile study.** #3782 cites this paper as the closest earlier test of novelty as a gate. Two limits should go with that citation: the paper has no random control, and its 0.92 is one strategy with no stated costs.

**The stress tests.** The idea of a covariance from turbulent periods is close to the repo's stress tests by condition (#328). Those give a strategy's returns in each condition, with labels from past data only. The paper gives no reason to change them.
