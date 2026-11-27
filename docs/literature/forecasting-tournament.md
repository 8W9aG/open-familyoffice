# Psychological Strategies for Winning a Geopolitical Forecasting Tournament

**Citation.** Barbara Mellers, Lyle Ungar, Jonathan Baron, Jaime Ramos, Burcu Gurcay, Katrina Fincher, Sydney E. Scott, Don Moore, Pavel Atanasov, Samuel A. Swift, Terry Murray, Eric Stone and Philip E. Tetlock (University of Pennsylvania, Rice University and UC Berkeley). "Psychological Strategies for Winning a Geopolitical Forecasting Tournament." *Psychological Science* 25(5), 2014, pp. 1106–1115. [doi.org/10.1177/0956797614524255](https://doi.org/10.1177/0956797614524255). Received June 2013, accepted January 2014. IARPA funded the work, through contract D11PC20061. The authors declare no conflicts. The data were to be released after the tournament ended. No code.

**Status.** **Planned.** #8 holds the metrics with their errors, and #109 compares a strategy's probabilities with the market's. This paper shows what improves judgemental probability forecasts, scored by the Brier score. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF in the University of California's eScholarship ([escholarship.org](https://escholarship.org/uc/item/4rg4n9vr)), 10 pages. I extracted it with `pdftotext` and read all of it. I saw Figures 1 to 4 only through their captions and the text. I recomputed four p-values from the reported statistics. Nobody read the supplemental material.

## Summary

**Claim.** Three psychological interventions made geopolitical forecasts more accurate. They were a short training module in probability, working in teams, and elite teams of the best forecasters. Each improved both calibration and resolution, the two parts of the Brier score that measure skill.

**Method.**

- **The tournament.** IARPA's tournament, run by five university groups. This group's forecasters, recruited with a bachelor's degree or higher, forecast 199 questions over two years, 2011–2013. Questions were open for an average of 102 days, and forecasters could update until they closed.
- **The experiment.** Forecasters were randomly assigned to conditions. Year 1: no training, scenario training or probability training, crossed with working alone, alone but seeing the crowd's forecasts, or in a team. Year 2: no training or probability training, alone or in a team. The 60 best Year 1 forecasters formed five "superforecaster" teams. Prediction-market results are reported elsewhere.
- **Scoring.** The Brier score, summed over the outcomes of each question, so it runs from 0 to 2, averaged over days and questions. Forecasters chose their own questions, so scores are standardised within each question. The results also held under the spherical and logarithmic scores.
- **Decomposition.** Brier score = calibration − resolution + variability. Calibration uses bins of the forecast probability.
- **Incentives.** A flat payment of $150 in Year 1 and $250 in Year 2, whatever the accuracy, and leaderboards.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Year 1 forecasters, survey and market | count | 2,246 (1,593 and 653) |
| Year 2 forecasters | count | 1,648 (943 and 705) |
| Questions scored, Years 1 and 2 | count | 85, 114 |
| Training, Year 1 | F test | F(2, 1586) = 14.29, p < .001 |
| Group influence, Year 1 and Year 2 | F test | F(2, 1586) = 60.68, F(1, 882) = 62.76 |
| Comments per team member and accuracy, Years 1 and 2 | correlation | −0.19, −0.22 |
| Last week of a question, Year 2: untrained individuals, trained teams, superforecasters | Brier score | 0.25, 0.19, 0.07 |
| Predictions per question: individuals, teams, superforecasters (Year 2) | mean | 1.4, 1.6, 7.8 |
| Forecasts of 100% early in a question, and late in it | share correct | about 70%, about 90% |
| South China Sea question: trained teams, untrained individuals | Brier score | 1.44, 1.31 |

The Brier examples check: a 90% forecast scores (0.9 − 1)² + (0.1 − 0)² = 0.02 if the event happens, and 1.62 if it doesn't.

## Where the claims go beyond the evidence

**Tracking is not a randomised test.** The superforecasters were chosen as the best of Year 1, then given elite teams, the title and a richer setting. No comparable top group stayed in ordinary teams. So the result can't separate skill from the treatment. "No evidence of … regression to the mean" is shown only by Figure 1, with no test.

**The effect sizes are in figures, not numbers.** The text reports F and t tests, but not the size of the improvement in Brier score. Table 1 gives raw scores by period, without standard errors.

**Some p-values don't match their statistics.** I recomputed them from the reported tests, two-sided:

- Year 2 calibration and training, F(1, 938) = 3.78, is reported as "p < .05". It gives p = 0.052.
- Scenario training against none, t(1056) = 3.25, is reported as "p < .001". It gives p = 0.0012.
- Scenario training in the Year 1 regression, t(1588) = 2.70, is reported as "p < .001". It gives p = 0.007. Its sign is also positive, where the other benefits are negative.

**The counts are unclear.** The superforecasters are "the top 2%" of Year 1, but 60 of 1,593 survey forecasters is 3.8%. The text says 5 came from each condition, which implies 12 conditions, while Year 1 had nine survey conditions.

**Errors in the text.** The decomposition in the footnote is the form for one probability, scored from 0 to 1. The paper's Brier score sums two outcomes and runs from 0 to 2.

**Credit.** The authors randomised the training and teaming, ran the study in the field for two years, and controlled for when and how often people forecast. They checked three proper scores. They show a question where training and teams did worse, and say some uncertainty can't be removed.

## Use in this repo

**Score judgement with a proper rule and decompose it.** A strategy that turns judgement or a model's opinion into probabilities should report its Brier score, with calibration and resolution apart. Resolution is the skill: superforecasters won mainly by it. #8 can add the decomposition beside the score of `docs/literature/proper-scoring-rules.md`.

**Standardise when questions are chosen.** These forecasters chose their questions, as a strategy chooses its markets. Compare scores within each question or market, not pooled. Otherwise a strategy that picks easy markets looks skilled.

**Update often.** Superforecasters made 7.8 forecasts per question, against 1.4 to 1.6 for others. Early forecasts of certainty were right only 70% of the time. A forecasting strategy should update as news arrives, and the harness (#87) should score it at each update.

**Skill persists, but test it out of sample.** Year 1's best stayed best in Year 2. #109 can use this design: pick the best forecasting method in one period, and score it in the next.

**Combine forecasts.** The paper's best results combined forecasters with weighting and "extremising" algorithms, reported elsewhere. A strategy that combines several LLM forecasts can do the same. The LLM forecaster review (`docs/literature/llm-forecaster-pitfalls.md`) lists how such forecasts can mislead.

**A question for the maintainer.** Should #8 report the Brier score's calibration and resolution parts for every probability-forecasting strategy, or only the total score?
