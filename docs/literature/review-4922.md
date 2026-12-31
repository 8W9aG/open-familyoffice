# Belief in the Law of Small Numbers

## Citation

Amos Tversky and Daniel Kahneman, Hebrew University of Jerusalem. Psychological Bulletin 76(2), 105–110, 1971. [Belief in the Law of Small Numbers](https://oxfordstrat.com/coasdfASD32/uploads/2018/12/Belief-in-the-Law-of-Small-Numbers.pdf).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read the PDF questionnaire examples, argument and discussion on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** People expect small samples to resemble the population too closely. This can encourage both premature confidence and expectations that runs must reverse.

**Method.** Researchers answered questions about replication and power. The authors compared judgments with estimates under statistical assumptions.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Initial experiment and proposed replication | 20 then 10 subjects |
| Replication probability between 0.40 and 0.60 | 9 of 84 respondents. Authors suggest about 0.48 |

## Where the claims go beyond the evidence

**External validity.** Psychologists predicting replication differ from bettors forecasting teams. Sports outcomes can share changing team strength. Apparent persistence can also encourage hot-hand beliefs.

## Use in this repo

**Connection.** `registry/strategies/football-draw-streak.md` tests reversal pricing. The competing hot-hand account (#2573) predicts a different betting response.

**Test.** Compare de-vigged draw odds after streaks with similar teams and opponents from `registry/datasets/football-data.yaml`. Test both signs out of sample. Treat repeated teams as clusters and deduct the bookmaker margin.
