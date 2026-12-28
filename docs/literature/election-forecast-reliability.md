# Assessing the Reliability of Probabilistic US Presidential Election Forecasts May Take Decades

**Citation.** Justin Grimmer (Stanford University), Dean Knox (University of Pennsylvania) and Sean J. Westwood (Dartmouth College). "Assessing the Reliability of Probabilistic US Presidential Election Forecasts May Take Decades." OSF Preprints, 26 August 2024 ([doi.org/10.31219/osf.io/6g5zq](https://doi.org/10.31219/osf.io/6g5zq), [PDF](https://dcknox.github.io/files/GrimmerKnoxWestwood_AssessingReliabilityPresidentialElectionForecasts.pdf)). It is a preprint. On 2026-12-28, OSF listed one version, and Crossref listed no correction or retraction. The PDF names no funding, and links to no code or data of its own.

**Status.** **Used.** [`papers/election-forecasts-against-markets/`](../../papers/election-forecasts-against-markets/README.md) (#4622) cites its counts of elections. This review adds an addendum to that paper on when shared error matters.

**Read.** Read on 2026-12-28 by an AI agent, from the text of the PDF on Dean Knox's page. It read all 25 pages in the source's own words, with the appendix. It did not see the curves in Figures 1 and 2, only their labels and captions. It did not compare the PDF with the file on OSF.

## Summary

**Claim.** Presidential elections are too rare to show whether a probabilistic forecaster has skill. The results of single states add little, because they are correlated and because the national winner depends on a weighted sum of them.

**Method.**

- **Against a coin flip.** A forecaster calls each election correctly with a fixed probability, and a pundit guesses at random. Exact binomial formulas give the first election at which the forecaster is ahead with a probability of 95%.
- **Calibration, one national result.** The true chance is always 0.89, FiveThirtyEight's final chance for Biden in 2020. An "oracle" states 0.89, and each competitor states a lower number.
- **State results.** The authors draw whole maps from FiveThirtyEight's 2020 model, which they take as the truth. The draws keep that model's correlation between states. There are 40,000 sequences of 1,000 elections.
- **Competitors.** The Cycle, The Economist, PredictIt, and FiveThirtyEight's forecast of 2016. Each repeats the same forecast at every election.
- **Measures.** The error of the electoral votes (absolute and squared), the Brier score over states, and the share of states called correctly.
- **History.** The error of the two-party vote share, for forecasts from polls and from fundamentals, from 1992 to 2020.

**Findings, as the source reports them.** Elections before the oracle can be told from each competitor (Table 2):

| Competitor | Electoral votes, absolute error | Electoral votes, squared error | States, Brier score | States, accuracy |
| --- | --- | --- | --- | --- |
| The Cycle | 653 | 529 | 17 | 55 |
| The Economist | more than 1,000 | 302 | 21 | 317 |
| PredictIt | 44 | 33 | 22 | 23 |
| FiveThirtyEight 2016 | 39 | 29 | 14 | 27 |

Other counts, for one national result per election:

| Setting | Elections | Years |
| --- | --- | --- |
| 75% accurate, against a coin flip (Figure 1) | 24 | 96 |
| 55% accurate, against a coin flip (Figure 1) | 559 | 2,236 |
| Oracle of 0.89 against a competitor at 0.50 (Table 1) | 7 | 28 |
| Oracle of 0.89 against a competitor at 0.85 (Table 1) | 647 | 2,588 |

Table 3 finds no clear winner between polls and fundamentals. From 2008 to 2020, the average absolute errors are 0.9 and 1.0 points.

## Where the claims go beyond the evidence

We recomputed what the source's formulas and tables allow. Figure 1 and the Brier score column of Table 1 come out exactly as printed.

**Table 1 does not hold for the absolute error.** The source says that its results are "identical regardless of whether absolute-error or Brier-score evaluations are used". Its own formula disagrees. The oracle has the lower absolute error whenever the favourite wins more than half of the elections. That takes 3 elections (12 years) against every competitor in the table.

**The absolute error does not reward an honest chance.** With a true chance of 0.89, a forecaster who always says 1 gets the lowest expected absolute error. The source says that the oracle gets it. The electoral-vote column with absolute errors has a related problem. The oracle states the mean number of votes, and the median is what minimises that error.

**The counts are the least that any test could need.** The appendix stops at the first election where the oracle leads with a probability of 95%. At that point, a one-sided test at 5% detects the difference only about half the time. A power of 80% takes about 2.3 times as many elections, by the normal approximation. The authors do say that their design understates the time.

**The first crossing is not the last.** In Table 1, the probability falls below 95% again after the first crossing. For the competitor at 0.50, it stays above 95% only from 40 years, not 28.

**Two criteria for one count.** The text describes a 95% envelope that excludes zero. The appendix describes the share of sequences that the oracle leads. A two-sided envelope needs about 1.4 times as many elections. The source does not say which one gives Table 2.

**Equation 1 is about one forecaster, not a comparison.** It shows that correlation limits how well we can know one forecaster's accuracy. Table 2 compares two forecasters on the same results, where part of the shared error can cancel. The source does not say how much of its counts comes from correlation. The next section measures it for one pair.

**"Centuries" is not true of every row.** The text says that state accuracy needs "centuries of elections". Its own table gives 92 years for PredictIt and 108 for FiveThirtyEight 2016.

**The caption of Table 3 has an error.** It gives an average absolute error below 0.1 points for polls in 2008 and 2012. The rows give 0.53. The table also compares the mean of many forecasts from fundamentals with single forecasts from polls. Averaging cancels errors, so this favours the fundamentals.

**The truth is one of the competitors.** FiveThirtyEight's 2020 model is right by design. The authors say that the counts do not rank the real forecasters.

## Use in this repo

The calculations in this section are ours. They are diagnostics for this review.

**Correlation matters when the disagreement is one-sided.** We compared [FiveThirtyEight's archived state chances](https://github.com/fivethirtyeight/checking-our-work-data) of 2020 and 2016, in the "polls-plus" version, over 51 states. The chances of 2020 are the truth. One shared normal error gives the results of any two states the correlation ρ, before they become wins or losses. We count the first election at which the oracle leads in 95% of 40,000 sequences. In a second version, we rank the states by the size of the difference and alternate its sign. Chances are capped at 0 and 1. We tried both orders of the signs.

| ρ between states | Elections, differences as they are | Elections, signs alternated |
| --- | --- | --- |
| 0 | 3 | 4 or 5 |
| 0.25 | 6 | 4 or 5 |
| 0.50 | 9 | 4 or 6 |
| 0.75 | 13 | 4 or 6 |
| 0.90 | 15 | 4 or 6 |

The source's count for this pair is 14, which fits a high correlation. The 2020 forecast is more Democratic in 33 states, and less so in 2, by over one point of probability. A single national swing therefore helps one forecaster everywhere. With mixed signs, the swing helps each forecaster in some states, and it cancels.

**This limits a reason in our election paper.** The paper finds that shared error hardly changes its count, and says that the error "moves both scores together". That is true for its races, where the model is above the price in 15 and below it in 29. We put the model above the price in all 53 races, capped at 1, and repeated the count. It rises from 8.7 to 32 two-year cycles. An addendum to the paper says so. Its numbers and its conclusion stay.

**How to make the judgement testable.** The paper's judgement is that a claim of skill needs enough events. Its testable form is a stated probability with a proper score, compared with a rival on the same events. [`scoring.py`](../../open_familyoffice/evaluation/stats/scoring.py) has the scores and the paired test. The data are the two forecasts and the results, which `papers/election-forecasts-against-markets/` has for 2026. Before the test, compute the events that it needs from the two forecasts alone. The harm that forecasts do to voters is outside what this repo can test.

**The argument carries to other rare events, in three parts.**

- **The event is the unit.** Many contracts on one election, one storm or one data release share its error. [`docs/soundness.md`](../soundness.md) already asks for errors that are clustered by event.
- **The size of the disagreement decides the count.** A rule that trades where it differs widely from the price can be judged sooner. Table 1 shows the range: 7 elections against a poor rival, and 647 against a close one.
- **The frequency sets the years.** The Federal Reserve has eight scheduled meetings a year, against one presidential election in four. A need for 40 events is 5 years of meetings and 160 years of elections.

It carries less well to a rule judged on its returns. A return also depends on how far the price moves, so one event says more than a win or a loss does.

**Our minimum track record has the same reading.** `metrics.min_track_record` gives the length at which the observed Sharpe ratio becomes significant. Take a strategy whose true ratio equals the observed one. By the normal approximation, it passes at that length only about half the time. So the number is a least length, as the source's counts are. It is reported, and it does not decide the verdict.

**What would change.** Two open issues get this result as a comment. #4653 pools the 2028 elections with 2026, and #1753 compares a contract strategy's Brier score with the market's. Both should report how one-sided the differences are, and cluster by event. The review changes no decision rule.
