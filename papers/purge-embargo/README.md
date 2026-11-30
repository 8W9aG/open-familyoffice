# How Long Should a Purge and an Embargo Be? Cross-Validation Leakage From Quarterly to Hourly Labels

Cross-validation of a trading signal leaks when a label spans several periods, because neighbouring observations then share returns. The usual remedies are a purge and an embargo around each test fold, yet their lengths are set by habit. We measure the leak, defined as the cross-validated rank correlation minus the score of the same model on returns a year later, on simulated paths with labels from one hour to one quarter. Shuffled five-fold cross-validation overstated the score by up to 0.80 when labels overlapped, and by at most 0.02 when they did not. Contiguous folds removed nearly all of it. A purge and an embargo of one label horizon brought a learner that memorises time to a leak whose interval held zero in all 15 settings, and longer embargoes, up to 252 days, moved the leak by at most 0.008. Ridge regression and nearest neighbours kept a leak of up to 0.09 with five folds, which no embargo removed. For ridge regression, a follow-up found that walk-forward kept the largest such leak, so training on both sides does not explain it. Scoring the forward returns in blocks as long as the test folds removed most of the gap, which is consistent with a bias of scores averaged over short folds. Walk-forward kept up to 0.05 after matching.

**Status:** Published 2026-11-30. Changes since are in the addenda at the end.

## Introduction

A forecast of returns over a horizon of $h$ periods has a label that spans $h$ periods. Two observations closer than $h$ periods share part of their labels, and features built from trailing windows share part of their inputs. A model trained on one of them and scored on the other saw part of the answer. In ordinary k-fold cross-validation, which assigns observations to folds at random, almost every test observation has such a neighbour in training. The score is then too high, and a selection rule that relies on it promotes signals that do not exist.

López de Prado (2018) proposed two guards for this. A *purge* drops from training each observation whose label overlaps a test label. An *embargo* drops a further stretch of training observations after each test fold, because features computed from trailing windows can still carry the test period's returns. He suggested an embargo of about 1% of the sample, and said that a small embargo "often suffices", with no derivation. Arian et al. (2024) used an embargo of 2% and never varied it. Paleologo (2025) suggests a buffer of one or two days between folds for equities, also without a test. Some tools leave a gap of one label horizon before each test window ([review](../../docs/literature/ml-for-algorithmic-trading.md)), and others default to no purge and no embargo ([review](../../docs/literature/skfolio.md)). How long each guard must be, and whether it depends on the label's horizon, has no measured answer that we know of.

This paper measures it. It simulates paths of returns with known structure, and compares cross-validated scores with the score of the same model on later data. The difference is the leak. A split is clean when the leak is zero on average.

The paper makes these contributions:

- It measures the leak of shuffled k-fold and of purged k-fold for labels of 63, 21, 5 and 1 days, and of one hour, with three learners. One of them can only score by recognising when an observation was made.
- It measures how the leak changes with the purge, from zero to one horizon, and with the embargo, from zero to 252 days.
- It measures how the leak changes with the number of folds.
- It gives a rule for the purge and the embargo at each horizon, with the conditions under which the rule holds.
- It tests walk-forward and CPCV beside k-fold for ridge regression, on simulated paths and on the S&P 500. Most of the leak that no embargo removes closes when the forward score is computed over blocks of the folds' length.

The question is the fourth of the project's research questions, [*Purge and embargo length for each horizon*](../../docs/research-questions.md).

## Related work

López de Prado (2018, chapter 7) defines purged and embargoed k-fold cross-validation, and the repository's splitters follow that definition. The book's embargo of about $0.01\,T$, for a sample of $T$ observations, has no derivation, and the book offers a test in place of one: raise $k$ toward $T$ and see whether performance stops improving ([review](../../docs/literature/advances-in-financial-ml.md)). We measure the embargo's effect directly, against a forward score, at five horizons. Our results agree that a small embargo suffices, but they show that its length should follow the label's horizon rather than the sample size.

Arian et al. (2024) compared k-fold, walk-forward, purged k-fold and combinatorial purged cross-validation on synthetic prices, with one embargo of 2% ([review](../../docs/literature/backtest-overfitting-ml-era.md)). Their outcomes were the probability of backtest overfitting of a strategy family and the deflated Sharpe ratio of its best trial, not the leak of one score. They reported no sensitivity to the embargo or to the number of splits. Both are the variables of this paper.

Paleologo (2025, §8.2) lists the objections to cross-validation on returns: serial dependence, leakage when the test fold precedes training, and a holdout that becomes "just another variable to be optimized" ([review](../../docs/literature/elements-of-quantitative-investing.md)). His remedy within cross-validation is a buffer of one or two days. Our results support a buffer of one label horizon. That is one or two days only for daily labels.

Lusompa (2025) argues that time-series cross-validation is biased in finite samples even when the errors are a martingale difference sequence, because a left-out prediction correlates with the held-out error. The note treats leave-one-out cross-validation, gives no simulation, and says the bias vanishes as the sample grows ([review](../../docs/literature/time-series-cv-bias.md)). Its mechanism, a model estimated on later observations that depend on the held-out error, affects any k-fold split that trains on both sides of a test block. It is one candidate explanation for the leak that our guards leave (see *Discussion*).

## Method

**The world.** Each replicate draws one path of returns, $r_t = m_t + e_t$. The noise $e_t$ is Normal, with a deviation of 1% a day, or $1\%/\sqrt{7}$ an hour for hourly bars. The drift $m_t$ is the only signal. It is an AR(1) process with a stated half-life, 21 or 126 days, and a stationary deviation of 5% of the noise's, or it is zero:

$$
m_t = \phi\, m_{t-1} + \eta_t, \qquad \phi = 0.5^{1/(\text{half-life in bars})}.
$$

A drift with no signal (a half-life of zero) shows the leak in its purest form, because any positive score is then a leak.

**Features and labels.** The features at bar $t$ use only returns up to $t$. They are the trailing means over 5, 21, 63 and 252 days, and the trailing deviation over 21 days. Two further *state* series stand for slow features such as an interest-rate level. They are AR(1) with a half-life of 252 days, independent of the returns, and carry no signal. They tell a flexible learner *when* an observation was made. The label of bar $t$ is the sum of the next $h$ returns:

$$
y_t = \sum_{s=1}^{h} r_{t+s}.
$$

The horizons are quarterly ($h = 63$ days), monthly (21), weekly (5), daily (1) and hourly (one bar of seven a day). Labels overlap when $h > 1$.

**Learners.** Three learners fit each training set:

- *ridge*: ridge regression on the standardised features, with a penalty of 1.
- *nearest neighbours*: the mean label of the 20 nearest training observations, on all the features.
- *time only*: the mean label of the 5 nearest training observations, on the two state series only.

The time-only learner can score only by finding training observations made near the test observation. Its leak is close to an upper bound on what memorising time can gain.

**Splits.** The scored part of each path covers 10 years of daily bars, or 3 years of hourly bars, after a warm-up of 252 days for the features. *Shuffled k-fold* assigns observations to $k$ folds at random, with no purge. *Purged k-fold* uses $k$ contiguous test blocks. It drops from training each observation within the purge before a test block, and within the embargo after it (`open_familyoffice.splits.purged_kfold`). The purges are 0 and $h$. The embargoes are 0, $h$, $2h$, $0.01\,T$, and 21, 63, 126 and 252 days. The main grid uses $k = 5$. A second grid uses monthly labels with a drift half-life of 126 days, and $k$ of 2, 10 and 20.

**The leak.** The score is the rank correlation (rank IC) of predictions with labels. Cross-validation scores each test fold and averages the folds. The forward score fits the same learner on the whole scored part, and scores it on a block of the same length that starts a year after the scored part ends. The scored part's labels end inside it, so no label reaches the forward block. The leak of a split is its cross-validated score minus the forward score, averaged over 200 replicates, with a 95% interval from the replicates' standard deviation.

**Why the mean of fold scores.** We also recorded the rank IC of all out-of-fold predictions pooled. For purged splits its leak ranged from −0.104 to +0.018, below the per-fold leak in every setting with overlapping labels. Pooling mixes folds whose predictions differ in level, so it penalises a model for differences between folds that have nothing to do with ranking within a fold. Each fold's own correlation is the score a strategy would use, so we report it.

**Setup.** The simulation is `scripts/purge_experiments.py`, and the figures are drawn from its results by `scripts/purge_figures.py`. Each setting's seed is the CRC-32 of its settings. Appendix A gives the commands.

## How much does shuffled k-fold leak?

The first question is how large the leak is when the folds ignore time. Figure 1 shows the leak of shuffled five-fold cross-validation, then of purged five-fold cross-validation, at each horizon, for a drift half-life of 126 days. Table 1 gives all three half-lives.

![Figure 1](media/splits.svg)

**Figure 1.** The leak of shuffled five-fold cross-validation (hollow dots), then of purged five-fold cross-validation with a purge and an embargo of one horizon (filled dots), by label horizon and learner. Drift half-life 126 days, 200 replicates, 95% intervals. The animation shows the shuffled split first, then the purged one.

**Table 1.** The leak of shuffled five-fold cross-validation, in rank IC, by horizon and drift half-life.

| Horizon | Half-life | Ridge | Nearest neighbours | Time only |
| --- | --- | --- | --- | --- |
| quarterly | 0 | 0.273 | 0.762 | 0.592 |
| quarterly | 21 | 0.267 | 0.769 | 0.588 |
| quarterly | 126 | 0.282 | 0.796 | 0.590 |
| monthly | 0 | 0.159 | 0.644 | 0.470 |
| monthly | 21 | 0.194 | 0.674 | 0.480 |
| monthly | 126 | 0.203 | 0.683 | 0.489 |
| weekly | 0 | 0.081 | 0.359 | 0.275 |
| weekly | 21 | 0.089 | 0.371 | 0.265 |
| weekly | 126 | 0.087 | 0.369 | 0.274 |
| daily | 0 to 126 | −0.002 to 0.011 | 0.002 to 0.006 | −0.005 to 0.004 |
| hourly | 0 to 126 | 0.005 to 0.013 | 0.007 to 0.022 | −0.002 to 0.004 |

When labels overlap, shuffled k-fold overstates the score by far more than any plausible signal. At the quarterly horizon the nearest-neighbour learner gained 0.76 to 0.80 of rank IC, although its forward score was between −0.015 and +0.012. The leak grows with the horizon, from about 0.36 for weekly labels to 0.80 for quarterly ones with that learner, which suggests that it scales with the share of a test label that its training neighbours already contain. The time-only learner leaked 0.27 to 0.59, so most of the leak needs no information about returns at all. It needs only a way to recognise neighbours in time.

The drift's half-life barely changed the leak, and the leak was as large with no drift as with one. So the leak does not come from the signal, but from the overlap of labels. When labels did not overlap, at the daily and hourly horizons, shuffled k-fold leaked at most 0.022, and its intervals mostly held zero. A random assignment is therefore safe for one-period labels in this world, and dangerous for any longer one.

## How much do the purge and the embargo add to contiguous folds?

The second question is what each guard adds once the test folds are contiguous blocks. Table 2 gives the leak of purged five-fold cross-validation with neither guard, with a purge of one horizon, and with a purge and an embargo of one horizon each.

**Table 2.** The leak of contiguous five-fold cross-validation for the time-only learner, in rank IC, with no purge or embargo, with a purge of $h$, and with a purge and an embargo of $h$. The last column is the 95% interval of the last setting.

| Horizon | Half-life | Neither | Purge $h$ | Purge and embargo $h$ | Interval |
| --- | --- | --- | --- | --- | --- |
| quarterly | 0 | 0.026 | 0.021 | 0.008 | −0.014 to 0.029 |
| quarterly | 21 | 0.009 | 0.004 | −0.011 | −0.032 to 0.011 |
| quarterly | 126 | 0.014 | 0.002 | −0.009 | −0.033 to 0.016 |
| monthly | 0 | 0.001 | −0.002 | −0.006 | −0.020 to 0.008 |
| monthly | 21 | 0.012 | 0.006 | 0.001 | −0.015 to 0.016 |
| monthly | 126 | 0.006 | 0.002 | −0.001 | −0.017 to 0.015 |
| weekly | 0 | 0.001 | 0.000 | 0.001 | −0.007 to 0.009 |
| weekly | 21 | −0.004 | −0.005 | −0.007 | −0.014 to 0.001 |
| weekly | 126 | −0.001 | −0.002 | −0.002 | −0.010 to 0.007 |

Contiguous folds did most of the work. With neither guard, the time-only learner's leak fell from 0.27–0.59 under shuffling to at most 0.026. That is because only the observations at the edges of a test block have training neighbours closer than $h$. With $k$ folds and $T$ observations, about $2hk/T$ of the test rows sit at an edge. For quarterly labels that is about 0.25 of the rows, and for weekly labels about 0.02.

The purge and the embargo removed what remained at the edges. A purge of $h$ lowered the time-only learner's leak by up to 0.012, and an embargo of $h$ lowered it by up to 0.014 more. With both, the leak's 95% interval held zero in all nine settings with overlapping labels, and in the six without. For the nearest-neighbour learner the two guards together removed 0.001 to 0.022, and its leak was 0.031 or less at the quarterly horizon. For daily and hourly labels, where $h = 1$, a purge and an embargo of one bar changed no leak by more than 0.001.

## Does a longer embargo help?

The third question is whether an embargo longer than one horizon buys anything. Figure 2 shows the leak of purged five-fold cross-validation, with a purge of $h$, as the embargo grows from zero to 252 days.

![Figure 2](media/embargo.svg)

**Figure 2.** The leak of purged five-fold cross-validation with a purge of one horizon, against the embargo in days on a log scale, for the quarterly, monthly and weekly horizons. Drift half-life 126 days, 200 replicates. The vertical line marks an embargo of one horizon.

Past one horizon, the embargo made no difference that the replicates could detect. At embargoes of $h$ or more, the leak of each learner moved by at most 0.004 at a drift half-life of 126 days, against intervals 0.02 to 0.05 wide. At the other half-lives it moved by at most 0.007. An embargo of 1% of the sample, which López de Prado (2018) suggests, was 25 days here: longer than one horizon for weekly labels, and shorter for quarterly ones. It gave the same leak as an embargo of $h$ wherever it was at least $h$. So the sample's length is the wrong unit for the embargo. The label's horizon is the right one.

## Does the number of folds matter?

The fourth question is whether $k$ changes the leak that purging leaves. Figure 3 shows the leak of purged cross-validation, with a purge and an embargo of 21 days, for monthly labels and 2, 5, 10 and 20 folds.

![Figure 3](media/folds.svg)

**Figure 3.** The leak of purged k-fold cross-validation with a purge and an embargo of one horizon, against the number of folds on a log scale, monthly labels, drift half-life 126 days, 200 replicates, 95% intervals.

The time-only learner's leak stayed within 0.008 of zero at every $k$, so the guards worked whatever the number of folds. Ridge regression and nearest neighbours behaved differently. With two folds their leak was 0.007 and 0.006. With five to 20 folds it was 0.030 to 0.043, with intervals that excluded zero. Two folds put each test block at one end of the sample, with training data on one side only. Five or more folds put most test blocks between two training blocks.

## Does training on both sides explain the leak that no embargo removes?

**Setup.** The main grid left ridge regression with a leak of up to 0.094 that no embargo moved. The Discussion's first hypothesis was two-sided training: a test block between two training blocks interpolates slow structure. That hypothesis predicts that walk-forward, which trains on the past only, would not leak. We test it on paths with no signal in the returns, which isolates the leak. The features are trailing means over 5, 21 and the longest window's days, and the 21-day deviation, with the two state series. So the 252-day setting lacks the main grid's 63-day mean. The state series' half-life is 21, 252 or 1,008 days, and the longest feature window 63 or 252 days, so the leak can be seen to follow them. The labels are monthly or quarterly, and each setting has 200 paths. Ridge regression is scored by four splits on the same paths:

- purged five-fold and two-fold, each with a purge of $h$ and an embargo of 252 days.
- an expanding walk-forward, which trains on the first two years, then tests each next year on all the years before it, with a purge of $h$.
- CPCV with six groups and two in each test set, with the same purge and embargo.

Each split gives three leaks. The *raw* leak is the mean of the test folds' scores less one forward score, as in the main grid. The *matched* leak scores the forward part in consecutive blocks as long as the split's test folds, so both sides average correlations over equally short samples. The *pooled* leak compares one score over all out-of-fold predictions with the one forward score. Last, we run the four splits on the S&P 500's daily price returns from Yahoo Finance, which run from 1928 to 2025. There are 16 windows of 10 years scored, a year's gap and 10 years forward, which start every 5 years and so overlap. The real cells have the return features only, with no state series.

**Result.** Walk-forward leaked the most, not the least (Figure 4). Its raw leak was 0.025 to 0.168 over the 12 settings, against 0.004 to 0.117 for five-fold, 0.001 to 0.065 for CPCV and −0.007 to 0.062 for two-fold. In 11 of the 12 settings the order is that of the test folds' length: about 252, 491 to 500, 819 to 833 and 1,228 to 1,250 days. The raw leak grew with the longest feature window in 23 of 24 pairs, and was larger at a half-life of 1,008 days than at 21 in every setting. For five-fold with quarterly labels and states of 1,008 days, it rose from 0.053 to 0.117 as the window grew from 63 to 252 days. Matching the forward blocks to the folds removed most of it (Table 3). The matched leak was −0.006 to 0.028 for five-fold, −0.006 to 0.018 for CPCV and −0.009 to 0.027 for two-fold, with an interval above zero in 3, 2 and 2 of the 12 settings. Walk-forward kept a matched leak of 0.007 to 0.050, above zero in 10 of the 12. The pooled leak was negative for every split and setting, from −0.093 to −0.005. On the S&P 500 the raw leaks of five-fold and walk-forward were 0.020 and 0.064 for monthly labels, and 0.094 and 0.099 for quarterly labels. Every matched leak there was between −0.040 and 0.007, with an interval that held zero. Those intervals are wide, about 0.05 to 0.10 either side, and only walk-forward's raw intervals excluded zero, so the real data barely separate the raw and the matched leaks.

![Most of the leak, up to 0.17, is the short test folds' own bias](media/matched.svg)

**Figure 4.** The mean leak over 200 paths with no signal, quarterly labels and a 252-day feature window, by the state series' half-life. The test folds are about 252 days long for walk-forward, 491 for five-fold, 819 for CPCV and 1,228 for two-fold. The raw leak compares the mean of the folds' scores with one forward score, and the matched leak with the forward part scored in blocks of the folds' length. The bars are 95% intervals.

**Table 3.** The leak of ridge regression on paths with no signal, by split: the range over the 12 settings, and the settings whose interval lay above zero.

| Split | Test fold, days | Raw leak | Matched leak | Matched, above zero | Pooled leak |
| --- | --- | --- | --- | --- | --- |
| Walk-forward | 252 | 0.025 to 0.168 | 0.007 to 0.050 | 10 of 12 | −0.046 to −0.010 |
| Five-fold | 491 to 500 | 0.004 to 0.117 | −0.006 to 0.028 | 3 of 12 | −0.093 to −0.021 |
| CPCV | 819 to 833 | 0.001 to 0.065 | −0.006 to 0.018 | 2 of 12 | −0.079 to −0.015 |
| Two-fold | 1,228 to 1,250 | −0.007 to 0.062 | −0.009 to 0.027 | 2 of 12 | −0.069 to −0.005 |

**Reading.** Two-sided training does not explain the residual, because the split with no training after its test leaked the most. For five-fold and CPCV, most of the residual is not leakage across folds but a gap between two ways of scoring. The main grid compared a mean over short folds with one score over a long sample. Scoring the forward part in blocks of the folds' length removed most of that gap, which is consistent with a bias of per-fold scores for a model fitted on the same path. We did not isolate its mechanism. The pooled score, over one long sample, fell below the forward score instead. So the rule is to compare like with like: a cross-validated score with a forward or live score computed over samples of the same length. Fewer, longer folds probably shrank the gap for the same reason in the main grid, where two folds left 0.007. Matching removed less for two-fold in some settings, and walk-forward kept up to 0.050, about half the main residual, above zero in 10 of 12 settings. A cause we did not test is that walk-forward's first folds train on two years only, and each test year follows its training directly with no embargo.

## Discussion

The results give a simple rule for overlapping labels: assign folds as contiguous blocks, purge one horizon before each test block, and embargo one horizon after it. A longer embargo did not help. For one-period labels the shuffled and the contiguous splits leaked little, at most 0.022, and the guards changed nothing. The rule's lengths therefore follow the label, not the sample, as Table 4 summarises.

**Table 4.** The rule, by horizon, for daily data. An hourly label of one bar follows the daily row.

| Horizon | Label $h$ | Folds | Purge | Embargo |
| --- | --- | --- | --- | --- |
| quarterly | 63 days | contiguous | 63 days | 63 days |
| monthly | 21 days | contiguous | 21 days | 21 days |
| weekly | 5 days | contiguous | 5 days | 5 days |
| daily | 1 day | contiguous or shuffled | 1 day (optional) | 1 day (optional) |
| hourly | 1 bar | contiguous or shuffled | 1 bar (optional) | 1 bar (optional) |

The rule removes leakage across the boundary of a fold, but it does not remove all optimism. With five folds, ridge regression kept a leak of 0.028 to 0.094 at the quarterly and monthly horizons, even with no signal in the returns (Table 5 in Appendix B). Nearest neighbours kept up to 0.031, and their intervals excluded zero in five of those six settings. Ridge kept a smaller leak, up to 0.011, even for one-period labels. No embargo up to 252 days moved these leaks, so they are not information that crosses a boundary within a year. In the one setting with a fold grid, monthly labels with a drift half-life of 126 days, the leak was 0.030 to 0.043 with 5 to 20 folds and 0.007 with two.

Two explanations fit these facts. The main grid tests neither, and the follow-up below tests both. First, the state series have a half-life of 252 days, and the longest feature window is 252 days. A test block between two training blocks can then interpolate slow structure from both sides, which a model used after the sample can never do. Second, Lusompa (2025) shows that a model fitted on later observations that depend on a held-out error is biased in finite samples, and purging does not remove those later blocks. Both explanations predict that a walk-forward split, which trains on the past only, would not leak. The follow-up finds the opposite for ridge regression: walk-forward leaked the most, and most of the residual closed when the forward score was computed like the folds' scores.

The forward score is a fair truth only if the world does not change between the scored part and the forward block. Here the process is stationary, so the forward score differs from the cross-validated one only through leakage and sampling. In real markets, a forward score also falls when the signal decays. The S&P 500 test in the follow-up measures decay and leakage together, and cannot tell them apart. That is why the simulation carries the argument.

The pooled score's negative bias matters for practice too. A score computed over all out-of-fold predictions at once fell below the forward score by up to 0.10. That error goes the other way from leakage, so it can hide leakage of the same size. It comes from mixing folds whose predictions differ in level, which is a different mechanism from Lusompa's.

## Limitations

- **One simulated world.** The returns are Normal, with one drift form and two slow state series. Real features can carry structure longer than 252 days, which the rule would not cover.
- **Weak signals.** The drift is small, so the forward scores are close to zero. The leak is measured against a near-null, which is the setting where leakage does most harm, but not the only one.
- **Three learners.** A deep network or a gradient-boosted model could memorise time more efficiently than five nearest neighbours on two state series.
- **One sample length per frequency.** Ten years of daily bars and three of hourly bars. The edge share $2hk/T$ grows as $T$ shrinks, so shorter samples need the guards more.
- **Five folds in the main grid.** The fold grid covers only monthly labels with one drift half-life.
- **Walk-forward and CPCV for ridge only.** The follow-up tests them with ridge regression, on paths with no signal, and on one real index.
- **Overlapping real windows.** The S&P 500's 16 windows overlap, so their intervals are too narrow, and price returns leave out dividends.

## Conclusion

For labels that span several periods, the purge and the embargo should each be one label horizon, after the folds are made contiguous. Contiguous folds removed nearly all of the leak, the two guards removed the rest for a learner that memorises time, and longer embargoes changed nothing. Shuffled folds overstated the score by up to 0.80 for such labels. For one-period labels every split leaked little, at most 0.022. A leak of up to 0.09 remained for ridge regression and nearest neighbours with five folds, which no embargo removed. For ridge regression it was not two-sided training, since walk-forward showed it most. Most of it closed when the forward score was computed over blocks of the folds' length. So a cross-validated score should be compared with a forward score computed over samples of the same length.

## References

- Arian, H., Norouzi Mobarekeh, D., & Seco, L. (2024). *Backtest overfitting in the machine learning era: A comparison of out-of-sample testing methods in a synthetic controlled environment*. Knowledge-Based Systems, 305, 112477. [doi.org/10.1016/j.knosys.2024.112477](https://doi.org/10.1016/j.knosys.2024.112477).
- López de Prado, M. (2018). *Advances in financial machine learning*. John Wiley & Sons. ISBN 978-1-119-48208-6. [Publisher's page](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086).
- Lusompa, A. (2025). *A note on the finite sample bias in time series cross-validation*. Preprint. [arXiv:2512.05900](https://arxiv.org/abs/2512.05900).
- Paleologo, G. A. (2025). *The elements of quantitative investing*. John Wiley & Sons. ISBN 978-1-394-26545-9. [Publisher's page](https://www.wiley.com/en-us/The+Elements+of+Quantitative+Investing-p-9781394265459).

## Appendices

### Appendix A: Reproduce

The simulation and the figures run from the repository's root:

```bash
uv run python scripts/purge_experiments.py   # papers/purge-embargo/results.jsonl
uv run python scripts/paper_figures.py       # papers/purge-embargo/media/*.svg
```

The run took 1 hour and 44 minutes on 8 processes, with `OMP_NUM_THREADS=1`. The follow-up on splits (#738) runs on its own, in under a minute, and keeps the main study's lines:

```bash
OMP_NUM_THREADS=1 uv run python scripts/purge_followup.py
```

Its real-data test reads the S&P 500's daily closes (`^GSPC`) from Yahoo Finance through the `yfinance` package, caches them outside the repository and never commits them. `tests/test_purge_followup.py` tests its splits, scores and summary. Each setting's seed is the CRC-32 of its settings as JSON, so every run gives the same results. `tests/test_purge_experiments.py` tests the features, the labels, the learners and the splits.

### Appendix B: The results file and the other learners

Each line of `results.jsonl` is one setting: the experiment, the horizon, $h$, the bars a day, the drift half-life and $k$. It holds each learner's mean forward score, and for each split, purge and embargo the mean cross-validated score, the leak with its 95% interval, and the same three for the pooled score. The follow-up's lines come last, with the experiment `split` or `real`, the state series' half-life and the longest feature window. Each holds the mean forward score and, for each of the four splits, its test folds' mean length and its raw, matched and pooled leaks with their 95% intervals.

**Table 5.** The leak of purged five-fold cross-validation with a purge and an embargo of one horizon, for ridge regression and nearest neighbours, in rank IC.

| Horizon | Half-life | Ridge | Nearest neighbours |
| --- | --- | --- | --- |
| quarterly | 0 | 0.094 | 0.030 |
| quarterly | 21 | 0.078 | 0.025 |
| quarterly | 126 | 0.035 | 0.031 |
| monthly | 0 | 0.028 | −0.002 |
| monthly | 21 | 0.045 | 0.018 |
| monthly | 126 | 0.030 | 0.028 |
| weekly | 0 | 0.022 | 0.002 |
| weekly | 21 | 0.027 | 0.003 |
| weekly | 126 | 0.010 | 0.007 |
| daily | 0 to 126 | 0.003 to 0.009 | −0.000 to 0.002 |
| hourly | 0 to 126 | 0.003 to 0.011 | 0.002 to 0.004 |

### Appendix C: Who did the work

An agent of the project (Claude Opus 5.5) designed the experiments, wrote the simulation and the figures, and wrote this paper. A second agent, which did not write it, reviewed its claims and citations against the review pages.
