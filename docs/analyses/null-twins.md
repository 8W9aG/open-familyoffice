# Null strategies in the climb (#4823)

The climb builds a pool by adding, one at a time, the strategy that most raises the pool's score. Its only guard against luck is a floor: the 5% bootstrap quantile of the rise must be above 0. This study plants strategies with no skill among the candidates, and counts how many the climb admits. It read the records on 2026-12-29, and ran no new backtest.

## Findings

**The floor doesn't keep luck out.** With one null for each real strategy, every climb at a cap of 1 admitted at least one null, in 20 seeds of 20. On average, 2.4 of its 6.0 members were null.

**The floor still helps.** Without it, about half of the first 10 members are null. That is the share of nulls among the candidates, so a climb with no floor filters nothing.

**The climb builds a pool from nothing.** When every candidate is null, each climb admits at least one, and 1.9 to 2.9 on average.

**The later members are the doubtful ones.** In the real climb at a cap of 1, few nulls beat the first three choices. A null beats the fourth and the fifth in at least 98% of the seeds.

**Regime gates make it worse.** They multiply the candidates by five. From the fourth of the 11 choices on, some null beats the choice in every seed.

**The "offsetting" rule prefers nulls.** Nulls are 44% of its candidates and 52% of its first 10 members. They are 13% of the "strongest" rule's.

The study only reports. A stricter floor would change the decision rule, so it is the maintainer's choice.

## The method

`scripts/null_twins_study.py` runs the arms, `scripts/null_twins_model.py` holds the rules, and `scripts/null_twins_summary.py` the summaries. The plan on #4823 fixed them before any run.

- **A null twin** copies one strategy's days and exposures. Its return over the bills loses its mean over the days in the market. Then each block of 21 of its days gets a random sign. So a twin has its strategy's volatility, idle days and capital use, and no skill.
- **The candidates** are those of `open-familyoffice climb-pool`: 1,298 strategies over 2016-01-01 to 2026-12-28, of which 1,291 vary enough to size. The risk target is 10% a year, and the floor uses 200 draws.
- **Planted:** each strategy's twin is a candidate too. A climb has no limit on its members, except without the floor, where it stops at 10.
- **Decoys:** the real climb runs as it is. At each step the twins are scored, and never admitted.
- **The check:** the study scores every candidate at once, for speed. At a cap of 1 on the real records, it gives the members of `climb_pool.climb` at every step, and the same scores within 10⁻¹³ a year.

## Planted nulls

Each row is 20 seeds. The standard deviation is over the seeds.

| Cap on capital | Members | Nulls (standard deviation) | Climbs with a null | Null share, with the floor | Null share of the first 10, no floor |
| --- | --- | --- | --- | --- | --- |
| 1 | 6.0 | 2.4 (1.0) | 100% | 39% | 48% |
| 2 | 5.4 | 1.6 (1.1) | 95% | 30% | 50% |
| 3 | 3.5 | 0.9 (1.0) | 60% | 26% | 50% |
| 5 | 3.8 | 0.8 (0.8) | 55% | 20% | 48% |
| 10 | 4.0 | 1.1 (0.8) | 80% | 26% | 42% |

- **By step, at a cap of 1.** A null is the first choice in 7 climbs of 20, the second in 3 of 19 and the third in 1 of 17. Then it is the fourth in 15 of 17.
- **The floor works as built on one candidate.** At the first step, 71 of the 1,291 nulls pass, or 5.5%. The floor doesn't allow for the number of candidates, so some null almost always passes.
- **Nulls only.** The climbs admit 2.9, 2.7, 2.2, 1.9 and 1.9 members at caps of 1, 2, 3, 5 and 10.

## Decoys beside the real climb

The real climb at a cap of 1, over 50 seeds. A null "beats" the choice when it passes the floor with a higher score.

| Step | Choice | Real strategies that pass | Nulls that pass | Nulls that beat the choice | Seeds where one does |
| --- | --- | --- | --- | --- | --- |
| 1 | `crypto-dollar-falling` | 401 | 71.7 | 0.3 | 32% |
| 2 | `football-flb-calibration-portugal` | 3 | 0.4 | 0.2 | 20% |
| 3 | `msft-nvda-cloud-silicon-pair` | 6 | 1.8 | 0.2 | 18% |
| 4 | `jnj-recall-shock-reversion` | 2 | 3.8 | 3.5 | 100% |
| 5 | `fomc-pre-window-tlt` | 1 | 3.2 | 2.9 | 98% |
| 6 | none: the climb stops | 0 | 2.3 | 2.3 | 96% |

- **The first choice isn't clear of luck either.** The best of 1,291 nulls beats it in a third of the seeds.
- **At step 4, more nulls pass than real strategies**, from an equal number of each.
- **Higher caps are safer.** At caps of 3, 5 and 10, a null beats any one choice in 20% to 36% of the seeds. When the climb stops, one still passes in 26%, 44% and 56%.

**With regime gates**, at a cap of 1 and over 20 seeds, there are 6,455 candidates of each kind. The real climb takes 11 members. This is how `all-kinds-climbed-pool` was climbed, from the 2,955 candidates of its time.

| Step | Choice | Real candidates that pass | Nulls that pass | Nulls that beat the choice |
| --- | --- | --- | --- | --- |
| 1 | `crypto-dollar-falling@calm` | 1,439 | 356.8 | 1.1 |
| 2 | `msft-nvda-cloud-silicon-pair@calm` | 16 | 5.0 | 1.0 |
| 3 | `football-flb-calibration-portugal` | 25 | 26.1 | 1.9 |
| 4 | `kmi-vol-managed-long-trend@fear` | 17 | 20.7 | 5.0 |
| 5 | `football-flb-calibration-rolling-margin-free@fear` | 12 | 20.7 | 8.9 |
| 6 | `fomc-pre-window-tlt-macro@calm` | 11 | 18.3 | 5.8 |
| 7 | `jnj-recall-shock-reversion` | 8 | 14.5 | 7.6 |
| 8 | `tlt-month-end-penultimate-session@rates-rising` | 5 | 14.2 | 10.8 |
| 9 | `hyg-baa-wide-easing@fear` | 4 | 13.4 | 11.9 |
| 10 | `gold-fomc-statement-gld@fear` | 3 | 12.0 | 11.1 |
| 11 | `tlt-month-end-refunding-last-session@fear` | 2 | 11.4 | 10.4 |
| 12 | none: the climb stops | 0 | 9.8 | 9.8 |

One twin can count up to five times in this table, once for each gate and once ungated.

## The strongest and the offsetting rules

These are the rules of [strongest-or-offsetting.md](strongest-or-offsetting.md) (#2268), at each 1 January from 2008 to 2026, over 20 seeds. A twin is a candidate only with a positive mean before the date, as a strategy is. So nulls are 44% of the candidates.

| Members | Null share, strongest | Null share, offsetting |
| --- | --- | --- |
| 5 | 11% | 43% |
| 10 | 13% | 52% |
| 20 | 15% | 58% |

The strongest rule filters nulls well. From 10 members on, the offsetting rule holds more of them than a random choice would. It rewards a low correlation, and a null is close to uncorrelated with everything. That is the effect that [Cheekoti (2026)](../literature/diversity-gates-admit-noise.md) describes.

## Limits

- **The null share isn't the share of luck in a real pool.** Half of the candidates are null by design. Nobody knows how many of the real strategies have no skill.
- **The twins favour the nulls.** Each twin has its own signs, so twins of one family don't move together as real strategies do. That makes more independent chances. Cheekoti finds that sign flips with the mean removed count 1.17 to 1.53 times the nulls that relabelled assets give.
- **A bet's twin is symmetric.** A sign flip removes the skew of a bet's returns. The records keep no odds, so the random-bets null of #744 can't run on them.
- **The seeds share one history.** The spread over the seeds is that of the twins' signs. It isn't the error from one sample of returns.
- **The search has grown.** The climb on #3483 read 595 strategies, and this one reads 1,298. So these members aren't those of that climb.

The figures are in [null-twins.json](null-twins.json).
