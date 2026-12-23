# STUMPY: Matrix Profiles for Motifs, Anomalies and Regime Changes

**Citation.** Sean M. Law (TD Ameritrade). "STUMPY: A Powerful and Scalable Python Library for Time Series Data Mining". *Journal of Open Source Software* 4(39), 1504, 2019. [DOI 10.21105/joss.01504](https://doi.org/10.21105/joss.01504). Read with the method's source, by Chin-Chia Michael Yeh, Yan Zhu, Liudmila Ulanova, Nurjahan Begum and Yifei Ding. Its other authors are Hoang Anh Dau, Diego Furtado Silva, Abdullah Mueen and Eamonn Keogh. "Matrix Profile I: All Pairs Similarity Joins for Time Series". *ICDM* 2016, 1317–1322, [DOI 10.1109/ICDM.2016.0179](https://doi.org/10.1109/ICDM.2016.0179). The software is [TDAmeritrade/stumpy](https://github.com/TDAmeritrade/stumpy), version 1.14.1 of 8 February 2026. Its `LICENSE.txt` is the 3-Clause BSD licence with a trademark line, which is why GitHub shows no licence.

**Status.** **Not applicable.** A causal profile was tested in two uses that need no motif search (#3782), and neither helped enough to adopt: [the paper](../../papers/matrix-profile-novelty/README.md). A rule built on motifs carries a vast search, and neither paper shows that motifs in prices predict anything. The library can be used without look-ahead, but only with care. Use the left matrix profile, read at the end of each window, and FLOSS rather than FLUSS. STUMPY isn't a dependency.

**Read.** Read on 2026-11-28. I read the JOSS paper in full, two pages. I read the abstract, method and complexity of Yeh et al. (2016), and its experiments in outline, from the extended version at [cs.ucr.edu](https://www.cs.ucr.edu/~eamonn/PID4481997_extend_Matrix%20Profile_I.pdf), 10 pages. Through the GitHub API at tag v1.14.1, I read `LICENSE.txt`, the left and right outputs in `stumpy/stump.py`, and `stumpy/floss.py`. I didn't read `stumpi`, `scrump` or the tutorials, and I didn't run it. On 2026-12-23, #3782 ran `stump` and read what `mstump` returns, both at version 1.14.1.

## Summary

**Claim.** The matrix profile is "a vector that represents the distances between all subsequences within a time series and their nearest neighbors". Yeh et al. say their algorithm "is exact, providing no false positives or false dismissals". They add that it is "simple and parameter-free", and needs space "just O(n) with a small constant factor".

**What the code does.**

- **`stump`.** For each subsequence of length m, the z-normalised distance to its nearest match, and that match's index. For self-joins it also returns "the top-1 left matrix profile" and the right one. The left profile looks only at matches that start earlier. The docstring notes that "left and right matrix profiles are only available for self-joins". An exclusion zone stops a subsequence from matching itself.
- **`fluss`.** It finds regime changes from the matrix profile index. It counts the "arcs" from each subsequence to its nearest match, and finds the points that few arcs cross. It calls `_cac` with `bidirectional=True`, so arcs go both forward and back in time.
- **`floss`.** The streaming form. It slides a window, uses "the right matrix profile index", and updates as data arrive.
- **The edges.** `_cac` sets the arc curve to 1.0, meaning "no change", for the first and last `L * excl_factor` points. The default `excl_factor` is 5, and L is the subsequence length.
- **Normalisation.** Distances are z-normalised by default, so a match is a match of shape.

**Findings.** Yeh et al. report speed and exactness, and show uses such as finding events in seismology data. The JOSS paper reports no results. Neither paper tests prices.

## Where the claims go beyond the evidence

**"Parameter-free" isn't free in practice.** The join itself needs no threshold, but every use of it needs a window length m, and motif and discord rules add thresholds. Each choice is a trial (#7).

**No evidence that motifs predict prices.** The papers show that the profile finds repeated shapes. A shape that repeated in the past is a pattern found by comparing every subsequence with every other one. In a random walk, that search always finds close pairs. Without a test after the search, a motif is not a signal (`evidence-based-technical-analysis.md`, #118).

**z-normalisation discards what matters for trading.** Two windows match if their shapes match, whatever their size. A 1% rise and a 20% rise can be nearest neighbours, though they mean very different profits. The library's non-normalised option keeps size, and a trading use would need it.

**The left profile is causal only when read late.** The profile at index i describes the window from i to i + m − 1. Its value is known only when that window ends, m − 1 steps after i. A backtest that reads it at i looks m − 1 steps ahead.

**FLUSS looks both ways, and FLOSS is slow by design.** FLUSS's arcs go into the future, so its regime changes are found with hindsight. FLOSS removes that, but its arc curve is fixed at "no change" for the last 5L points. With a window of 20 days, that is a delay of about 100 days before a change can show.

**Credit.** The method is exact, and the paper says plainly what it is fast at. The library exposes the left and right profiles that a causal use needs.

## Use in this repo

**Count the search.** A rule that trades a motif has searched every pair of windows, at each window length and threshold tried. It enters the trial ledger at that size, and the selection tests charge for it (#7, #11). The honest test is out of sample, on a later period, with the window and threshold fixed before.

**Use only past matches, read at the window's end.** For a feature at time t, take the left profile of the window that ends at t, built from data up to t. An expanding computation with `stumpi`, updated one point at a time, does that. The harness's oracle can't catch a profile computed on the whole series, because the leak is inside the strategy's own code (#87).

**Discords flag odd shapes, not bad data.** A discord is a window with no close match. A crash is one, and so is a bad tick. A data check still needs a second source to tell them apart (#181, `tsmoothie.md`).

**Regime changes: compare with a filter.** FLOSS's delay of about five window-lengths is a cost to set against a Markov-switching filter's (`hmmlearn.md`, #139). Both should be scored on the same planted changes in synthetic data (#5).

**Similar isn't causal.** An AB-join finds when two series move alike. That is similarity, not a cause, and it is no substitute for the dependency graph's tests (#187).

**The cost is low.** The join is O(n²) in time with O(n) memory. Ten years of hourly bars is under 90,000 points, which a laptop handles. If a motif study is ever worth running, an optional extra would do.

**What the test found (#3782).** The paper [When Nothing Like Today Has Happened Before](../../papers/matrix-profile-novelty/README.md) tests a causal profile with no z-normalisation:

- **As a risk gate.** On 49 strategies, a gate that closes when the market's state is novel changes the mean Sharpe ratio by −0.01. No strategy beats its own random shifts on the Sharpe ratio. The mean largest loss is 1.6 points shallower, with a pooled p-value of 0.06. A gate on the strategy's own novelty lowers the mean Sharpe ratio by 0.06.
- **As a forecast.** The returns after the 50 nearest past windows beat all past returns, one and five days ahead, on 13 tickers. They don't beat past returns rescaled to today's volatility, and they don't predict the sign. With the same rescaling on both sides, the close windows gain 0.6% over all windows at one day, and nothing at 5 or 21 days. That control was added after the other results.
- **Novelty fades.** Once a new state has lasted two windows, its own first days are its nearest match. So the gate opens again, however extreme the state is.
- **`mstump` has no left profile.** For several series, it returns only the profile that also matches later windows. A causal use needs its own code, `scripts/matrix_profile_model.py`. On one series, that code agrees with `stump(normalize=False)` to 3e-13.
