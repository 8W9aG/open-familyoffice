# Do Graph PCMCI Links on Normal Scores Replicate Better Than the Run as Built?

An earlier paper of this project showed that the dependency graph's daily PCMCI runs as of 2013 and 2016 find over 5,000 links because their fits span the crisis of 2008, where shared volatility inflates ParCorr's analytic test statistic. Transforming each series' changes to normal scores (ranks mapped to Gaussian quantiles) brought every build's discovery count into line, but left open whether those links hold better after the build. We added an optional `--pcmci-scores` transform for plain normal scores and the Winsorized nonparanormal estimator of Liu et al. (2009, equation 6). We built the graph as of 1 January of 2007, 2010, 2013, 2016 and 2020, and refitted each build's links with its own test on five-year windows and through 14 December 2026. On the five-year window, daily usable links from plain normal scores achieved lifts of 3.9 to 11.6 (median 6.0). They beat PCMCI as built (1.9 to 4.6, median 2.0) at 5 of 5 build dates and beat Granger (2.5 to 4.8, median 4.1) at 5 of 5 dates. Winsorized normal scores also beat PCMCI as built at 5 of 5 dates on both windows (median lift 5.6 on five years and 6.1 through December 2026). On usable links onto tradable tickers on the five-year window, plain normal scores beat Winsorized scores at 5 of 5 dates. Because the decision rule holds, we opened #3059 to propose making normal scores the default for the graph's PCMCI builds.

**Status:** Published 2026-12-14. Changes since are in the addenda at the end.

## Introduction

A search for predictive links over financial and macroeconomic series faces two risks. A lenient test floods the graph with false links during volatile periods, while a strict test can discard real links that appear under stress. An earlier study built the graph at five dates: 2007, 2010, 2013, 2016 and 2020 ([Do the Graph's PCMCI Links Beat Its Granger Links at Other Build Dates?](../graph-edges-build-dates/README.md)). It found that PCMCI's usable links beat Granger's on out-of-time lift at only 1 of 5 dates. A follow-up study traced the 2013 and 2016 discovery spikes—over 5,000 daily links each, against 403 to 1,129 at the other dates—to the 2008 crisis ([Why Do the Graph's PCMCI Builds of 2013 and 2016 Find So Many Links?](../graph-pcmci-discovery-counts/README.md)). When volatility clusters across assets, ParCorr's analytic t-test understates the variance of a sample correlation by more than a factor of two.

Replacing each series' changes with normal scores brought every build's daily discovery count down to 102–383 links. Yet discovery counts alone do not decide whether the graph should change its test: a smaller set of links is only better if it replicates more reliably out of sample. Moreover, Liu et al. (2009) noted that when dimension grows with sample size, plain rank scores have high variance in the tails and proposed Winsorizing the empirical distribution function at $\delta_n = 1 / (4 n^{1/4} \sqrt{\pi \log n})$. At our fit sizes ($n \approx 2{,}117$ to $2{,}320$), $\delta_n \approx 0.0073$ to $0.0075$, which clamps the 16 or 17 most extreme daily moves of each series—mostly crisis dates—to about $\pm 2.43$ instead of $\pm 3.31$.

This paper tests both forms out of time. Our contributions are:

- An opt-in `--pcmci-scores` option (`none`, `normal`, `winsorized`) in the graph builder and out-of-time refit script, leaving the default build unchanged.
- Builds as of 1 January of 2007, 2010, 2013, 2016 and 2020 under all three PCMCI variants beside Granger, refitted on five-year windows and through 14 December 2026.
- A direct comparison of plain and Winsorized normal scores on daily usable-link lift, variance inflation $\kappa$, control calibration, and usable links onto tradable tickers.
- A proposal (#3059) to make normal scores the default for the graph's PCMCI builds, triggered by the pre-set rule in #2990.

The work bears on question 8 of the project's [research questions](../../docs/research-questions.md), which asks which series help to predict which.

## Related work

PCMCI (Runge et al., 2019) combines a parent-selection stage (PC1) with momentary conditional independence (MCI) tests that condition each lagged pair on the parents of both ends. Its analytic partial correlation test (`ParCorr`) assumes Gaussian, homoskedastic errors. Under shared volatility clustering (Engle, 2003), the true variance of a sample correlation between two unrelated series is inflated by $\kappa = E[x_{t-1}^2 y_t^2] / (E[x^2] E[y^2])$, which exceeded 2.1 in the project's 2013 and 2016 daily fits.

Liu et al. (2009) introduced the nonparanormal graphical model, which assumes monotone marginal transforms $f_j$ map $X$ to a Gaussian vector $Z = f(X)$. Because conditional independence is invariant under monotone marginal transforms, partial correlations on estimated normal scores recover the same conditional independence graph. Their Section 4 discusses the plain rank estimator $\Phi^{-1}(r / (n + 1))$ and introduces the Winsorized estimator (equation 6), which truncates the empirical distribution at $\delta_n = 1 / (4 n^{1/4} \sqrt{\pi \log n})$ to control tail variance in high dimensions. Tigramite's `RobustParCorr` uses neither form directly: it maps values to $r / n$ and clips only the maximum at $1 - 10^{-5}$ (a top score of about $4.26$).

Out-of-time evaluation of discovered links follows the protocol of the project's earlier build-date study. We refit each method's links with that method's own test on strictly later data and measure lift over a random control of non-discoveries (Benjamini & Hochberg, 1995, Newey & West, 1987, McLean & Pontiff, 2016).

## Method

**Score transforms.** We added `normal_scores(data, winsorize=...)` in `open_familyoffice/graph.py` behind a `scores` parameter (`"none"`, `"normal"`, `"winsorized"`, default `"none"`), exposed as `--pcmci-scores` on `open-familyoffice graph` and `scripts/graph_out_of_time.py`. For each column's $n \ge 2$ non-missing values with average ranks $r \in [1, n]$:

- **As built (`none`).** Raw stationary changes (log changes or plain differences).
- **Plain normal scores (`normal`).** $\Phi^{-1}(r / (n + 1))$.
- **Winsorized normal scores (`winsorized`).** $\Phi^{-1}(\mathrm{clip}(r / (n + 1), \delta_n, 1 - \delta_n))$ with $\delta_n = 1 / (4 n^{1/4} \sqrt{\pi \log n})$.

The transform runs inside `_mci` on each stretch separately—the fit, each of the three stability periods, the held-out fifth, and the out-of-time refit window—so no future rank ever leaks into an earlier stretch.

**Builds and refits.** We read a single snapshot of the Modal Volume's Yahoo Finance and FRED datasets on 14 December 2026 (UTC). We built the graph as of 1 January of 2007, 2010, 2013, 2016 and 2020 with Granger and all three PCMCI variants. Because Granger does not depend on `--pcmci-scores`, all three PCMCI variants at a given date receive the exact same Granger screen. We refitted each build's links with `scripts/graph_out_of_time.py` using each method's own test (`--refit bivariate` for Granger, `--refit pcmci --pcmci-scores <variant>` for each PCMCI variant) on two windows:

- **Five-year window:** from $T$ to $T + 5$ years (1 January of 2012, 2015, 2018, 2021 and 2025).
- **Full window:** from $T$ to 14 December 2026 (`2026-12-14T00:00:00+00:00`).

**Metrics and decision rule.** A link is a *discovery* when $q \le 0.10$ across its build, and *usable* when its sign also holds in all three stability periods and the held-out fifth. A link *replicates* when its refit sign matches its build sign and its refit p-value is below $0.05$. *Lift* is the daily usable group's replication rate divided by the daily control's replication rate (a seeded random sample of 20,000 non-discoveries, seed 2437). Following #2990, if a normal-scores variant beats PCMCI as built on daily usable lift at most dates (at least 3 of 5), we propose making it the default in a new issue.

## Do normal scores improve daily usable-link lift?

Both normal-scores variants beat PCMCI as built at **5 of 5** build dates on both windows (Figure 1, Table 1).

![PCMCI on normal scores beats PCMCI as built at 5 of 5 build dates, and beats Granger at 5 of 5 on a five-year window](media/lifts.svg)

**Figure 1.** Daily usable-link lift (usable replication rate over control replication rate under each method's own test) across the five build dates on the five-year window (left) and through 14 December 2026 (right). The grey line marks a lift of 1. The four series appear in turn.

On the five-year window, PCMCI as built achieved lifts of 1.9, 2.5, 1.9, 2.0 and 4.6 (median 2.0), and Granger achieved 2.5, 4.8, 4.1, 3.2 and 4.3 (median 4.1). Plain normal scores lifted PCMCI to **3.9, 6.0, 4.2, 9.9 and 11.6** (median **6.0**), beating both PCMCI as built and Granger at all 5 dates. Winsorized normal scores achieved **5.0, 5.6, 3.7, 10.2 and 10.5** (median **5.6**), beating PCMCI as built at 5 of 5 dates and Granger at 4 of 5 (trailing Granger slightly at 2013, 3.7 against 4.1).

On the full window through December 2026, the margin widens further. PCMCI as built had lifts of 1.8, 2.6, 1.3, 2.1 and 6.3 (median 2.1), and Granger had 2.3, 3.3, 3.7, 4.5 and 4.3 (median 3.7). Plain normal scores reached **5.0, 5.6, 3.6, 10.8 and 14.2** (median **5.6**, beating as-built at 5 of 5 and Granger at 4 of 5, with 2013 nearly tied at 3.6 against 3.7). Winsorized normal scores reached **6.1, 5.8, 6.1, 15.3 and 15.4** (median **6.1**, beating both as-built and Granger at 5 of 5 dates).

**Table 1.** Daily usable links, replication rate (control rate in brackets) and lift by build date, window and variant.

| Build | Window | Granger | PCMCI as built | PCMCI, normal | PCMCI, Winsorized |
|---|---|---|---|---|---|
| 2007 | 5 years | 8,207 · 21.0% (8.4%) · **2.5** | 165 · 14.5% (7.6%) · **1.9** | 53 · 18.9% (4.9%) · **3.9** | 50 · 24.0% (4.8%) · **5.0** |
| 2010 | 5 years | 9,028 · 21.0% (4.4%) · **4.8** | 380 · 9.7% (4.0%) · **2.5** | 134 · 19.4% (3.2%) · **6.0** | 122 · 18.9% (3.4%) · **5.6** |
| 2013 | 5 years | 9,251 · 18.5% (4.5%) · **4.1** | 1,575 · 5.1% (2.7%) · **1.9** | 126 · 11.1% (2.6%) · **4.2** | 102 · 9.8% (2.7%) · **3.7** |
| 2016 | 5 years | 12,036 · 30.7% (9.5%) · **3.2** | 1,477 · 10.5% (5.1%) · **2.0** | 222 · 27.5% (2.8%) · **9.9** | 161 · 29.2% (2.9%) · **10.2** |
| 2020 | 5 years | 12,826 · 43.3% (10.2%) · **4.3** | 312 · 25.3% (5.5%) · **4.6** | 163 · 36.2% (3.1%) · **11.6** | 179 · 33.5% (3.2%) · **10.5** |
| 2007 | to 2026 | 8,207 · 25.6% (10.9%) · **2.3** | 165 · 15.8% (8.8%) · **1.8** | 53 · 20.8% (4.2%) · **5.0** | 50 · 28.0% (4.6%) · **6.1** |
| 2010 | to 2026 | 9,028 · 29.4% (9.0%) · **3.3** | 380 · 16.8% (6.5%) · **2.6** | 134 · 20.2% (3.6%) · **5.6** | 122 · 19.7% (3.4%) · **5.8** |
| 2013 | to 2026 | 9,251 · 30.3% (8.2%) · **3.7** | 1,575 · 6.8% (5.4%) · **1.3** | 126 · 10.3% (2.8%) · **3.6** | 102 · 16.7% (2.8%) · **6.1** |
| 2016 | to 2026 | 12,036 · 40.6% (9.0%) · **4.5** | 1,477 · 10.6% (5.1%) · **2.1** | 222 · 31.5% (2.9%) · **10.8** | 161 · 46.6% (3.0%) · **15.3** |
| 2020 | to 2026 | 12,826 · 43.9% (10.3%) · **4.3** | 312 · 30.1% (4.8%) · **6.3** | 163 · 45.4% (3.2%) · **14.2** | 179 · 44.1% (2.9%) · **15.4** |

Crucially, the higher lift comes from **both** sides of the ratio. First, the usable group's raw replication rate jumped at every single date on the five-year window. For plain normal scores, the rates rose from 14.5% to 18.9% (2007), 9.7% to 19.4% (2010), 5.1% to 11.1% (2013), 10.5% to 27.5% (2016), and 25.3% to 36.2% (2020). Removing crisis-inflated false positives leaves a smaller set of usable links (53 to 222 daily links, against 165 to 1,575 as built) that hold better later. Second, the out-of-time test itself stays calibrated. On the five-year windows that span the March 2020 shock (2016 and 2020), the daily control's two-sided significance rate at $\alpha = 0.05$ reached 11.7% and 10.4% as built (and 16.4% and 16.7% for Granger). On normal scores, it stayed at 5.6% and 6.2%.

## Plain normal scores versus Winsorized scores, and tradable tickers

The two normal-score variants tell a nuanced story when we separate variance inflation, all daily links, and usable links onto tradable tickers.

On the daily fits, Winsorizing reduces the median variance factor $\kappa$ slightly below plain normal scores at every date: 1.13 to 1.29 against 1.15 to 1.35, compared with 1.32 to 2.32 as built (Table 2, Appendix B). Both variants eliminate every pair with $\kappa > 2$ (0.0% across all five dates, down from 55.3% in 2013 and 64.5% in 2016 as built). On the full window through December 2026, Winsorized scores achieve higher daily lift than plain normal scores at all 5 dates (median 6.1 against 5.6).

On usable links onto tradable tickers—the links a strategy can actually trade—plain normal scores beat Winsorized scores at **5 of 5** build dates on the five-year window, on both replication rate and lift (Figure 2).

![On tradable tickers, plain normal scores beat Winsorized scores at 5 of 5 dates, and beat PCMCI as built at every date](media/tradables.svg)

**Figure 2.** Usable links onto tradable tickers on the five-year window: replication rate (left) and lift over each method's whole control (right).

Plain normal scores' tradable links replicated at 10.0%, 7.1%, 7.5%, 8.0% and 34.7% across the five dates (lifts 2.1, 2.3, 2.8, 2.9 and 11.3). They beat PCMCI as built (7.6%, 4.6%, 4.3%, 7.6% and 16.0%, with lifts 1.1 to 3.2) at all 5 dates and beat Granger's lift at 4 of 5 dates (all except 2010, 2.3 against 2.8). Winsorized scores replicated at 8.8%, 6.1%, 5.3%, 3.3% and 25.0% (lifts 1.9, 1.9, 2.0, 1.2 and 8.3), dropping below PCMCI as built at 2016 (3.3% on 60 links against 7.6% on 1,250). On the full window to December 2026, the comparison reverses at three dates (Winsorized beats plain normal on tradables at 2007, 2013 and 2020, and trails at 2016).

## Discussion

The experiment gives a clear answer to #2990: transforming each series to normal scores fixes both the discovery-count spike of 2013–2016 and PCMCI's weak out-of-time lift. In the earlier build-date study, PCMCI as built beat Granger at only 1 of 5 dates. On plain normal scores, PCMCI beats PCMCI as built at 5 of 5 dates on both windows. It also beats Granger at 5 of 5 dates on the five-year window and at 4 of 5 on the full window (3.6 against 3.7 at 2013).

Between plain normal scores and Liu et al.'s (2009) Winsorized form, **plain normal scores (`--pcmci-scores normal`)** is the stronger default candidate for three reasons:

1. **Tradable links.** On the five-year window, plain normal scores beat Winsorized scores at all 5 dates on usable links onto tradable tickers and keep more tradable links (40 to 113, against 34 to 98).
2. **Simplicity.** Plain normal scores have no truncation formula or sample-size-dependent threshold, and still eliminate 100% of $\kappa > 2$ pairs while keeping out-of-time control rates close to the nominal 5% level.
3. **Consistency on fixed windows.** Plain normal scores beat Granger at 5 of 5 dates on the five-year window (median 6.0 vs 4.1), whereas Winsorized scores beat Granger at 4 of 5 (median 5.6).

Because the decision rule of #2990 holds (5 of 5 dates), we opened **#3059** to propose changing the default of `--pcmci-scores` from `none` to `normal` (keeping `winsorized` available as an option). Even with that change, we do **not** yet recommend replacing Granger's links in the project's strategy edge suggestions without a separate check. Granger still finds far more usable links onto tradable tickers (7,597 to 8,486 per build, against 40 to 113 for normal-scores PCMCI). It also keeps a higher raw replication rate on tradable tickers at 4 of 5 dates on the five-year window (14.0% to 22.2%, against 7.1% to 10.0% before 2020).

## Limitations

- **Small usable counts.** Normal-scores PCMCI selects only 53 to 222 daily usable links per build (and 40 to 113 onto tradable tickers). Differences of a few percentage points between plain and Winsorized scores—especially on tradable tickers—rest on small, correlated counts.
- **Overlapping windows.** As in the earlier build-date study, the five-year windows overlap by one to two years and the builds share most of their members, so the five dates are five related draws rather than independent trials.
- **Own-test refits.** Each variant is refitted with its own score transform, matching the protocol of the earlier paper. A link that replicates on normal scores has a persistent monotone rank association, not necessarily a linear return slope that survives extreme tails.
- **Rank transform does not remove time-varying volatility.** Median $\kappa$ falls from 1.32–2.32 to 1.15–1.35 on plain normal scores (1.13–1.29 Winsorized), but does not reach 1.0 because ranks preserve the timing of joint large moves.
- **No trading test.** Replication of a partial correlation does not guarantee a profitable trading rule after spreads and financing.

## Conclusion

Running the dependency graph's PCMCI on normal scores (`--pcmci-scores normal`) improves daily usable-link lift over PCMCI as built at **5 of 5** build dates on both windows. On the five-year window, median lift rises from 2.0 to 6.0 and beats Granger (4.1) at 5 of 5 dates. On the window through December 2026, median lift rises from 2.1 to 5.6. Winsorized normal scores also beat PCMCI as built at 5 of 5 dates on both windows and edge out plain normal scores on the full window (median 6.1). However, Winsorized scores trail plain normal scores at 5 of 5 dates on usable links onto tradable tickers on the five-year window. Issue #3059 proposes making `--pcmci-scores normal` the default for future graph builds.

## References

- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Engle, R. F. (2003). *Risk and volatility: Econometric models and financial practice*. Nobel lecture, 8 December 2003. [nobelprize.org](https://www.nobelprize.org/uploads/2018/06/engle-lecture.pdf).
- Liu, H., Lafferty, J., & Wasserman, L. (2009). *The nonparanormal: Semiparametric estimation of high dimensional undirected graphs*. Journal of Machine Learning Research, 10, 2295–2328. [jmlr.org/papers/v10/liu09a.html](https://jmlr.org/papers/v10/liu09a.html).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Runge, J., Nowack, P., Kretschmer, M., Flaxman, S., & Sejdinovic, D. (2019). *Detecting and quantifying causal associations in large nonlinear time series datasets*. Science Advances, 5(11), eaau4996. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996).

## Appendices

### Appendix A: Reproduce

The series stay on the project's Modal Volume. We record only aggregate counts, rates and variance factors in `results.jsonl`. With access to the Volume, stage Yahoo Finance and FRED, build each date under all three score modes (with BLAS threads pinned to 1), and refit on both windows:

```bash
STAGE=$(mktemp -d /tmp/ofo-graph-XXXXXX); mkdir -p "$STAGE/observations"
cd "$STAGE/observations"
modal volume get open-familyoffice-data observations/yahoo-finance .
modal volume get open-familyoffice-data observations/fred .
cd -
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
OUT=papers/graph-pcmci-normal-scores/results.jsonl; : > "$OUT"
for YEAR in 2007 2010 2013 2016 2020; do
  AS=$YEAR-01-01T00:00:00+00:00
  for SCORES in none normal winsorized; do
    DIR="$STAGE/s$YEAR-$SCORES"
    mkdir -p "$DIR"; ln -s "$STAGE/observations" "$DIR/observations"
    uv run open-familyoffice graph --store "$DIR" --as-of "$AS" --pcmci-scores "$SCORES"
    for UNTIL in $((YEAR + 5))-01-01T00:00:00+00:00 2026-12-14T00:00:00+00:00; do
      if [ "$SCORES" = "none" ]; then
        uv run python scripts/graph_out_of_time.py --store "$DIR" --as-of "$AS" \
          --until "$UNTIL" --refit bivariate --out "$STAGE/r.jsonl"
        cat "$STAGE/r.jsonl" >> "$OUT"
      fi
      uv run python scripts/graph_out_of_time.py --store "$DIR" --as-of "$AS" \
        --until "$UNTIL" --refit pcmci --pcmci-scores "$SCORES" --out "$STAGE/r.jsonl"
      cat "$STAGE/r.jsonl" >> "$OUT"
    done
  done
done
uv run python scripts/paper_figures.py
```

Because Granger does not depend on `--pcmci-scores`, reusing each date's Granger edges as the screen for `normal` and `winsorized` produces identical builds faster. On a 10-core laptop, all five dates (reusing Granger) took 10 hours. The Volume's data were read at 03:22 UTC on 14 December 2026. The control seed is 2437. The code is `open_familyoffice/graph.py`, `open_familyoffice/graphs.py`, `open_familyoffice/commands/graph.py`, `scripts/graph_out_of_time.py` and `scripts/graph_pcmci_normal_scores_figures.py`.

### Appendix B: The builds and variance factors

**Table 2.** Each build's total discoveries and usable links across all frequencies, and the daily fit's median variance factor $\kappa$ (share of pairs with $\kappa > 2$ in brackets).

| Build | Daily members (fit) | Granger disc / usable | PCMCI as built disc / usable | PCMCI normal disc / usable | PCMCI Winsorized disc / usable | Median κ as built | Median κ normal | Median κ Winsorized |
|---|---|---|---|---|---|---|---|---|
| 2007 | 134 (2,122) | 18,940 / 8,539 | 385 / 165 | 102 / 55 | 88 / 51 | 1.342 (5.7%) | 1.180 (0.0%) | 1.161 (0.0%) |
| 2010 | 146 (2,117) | 23,514 / 9,658 | 1,102 / 391 | 281 / 143 | 252 / 132 | 1.524 (16.8%) | 1.257 (0.0%) | 1.234 (0.0%) |
| 2013 | 181 (2,175) | 26,537 / 10,549 | 5,353 / 1,635 | 260 / 138 | 189 / 111 | 2.109 (55.3%) | 1.327 (0.0%) | 1.278 (0.0%) |
| 2016 | 207 (2,320) | 32,190 / 14,187 | 5,241 / 1,535 | 371 / 234 | 247 / 169 | 2.319 (64.5%) | 1.348 (0.0%) | 1.290 (0.0%) |
| 2020 | 225 (2,166) | 34,004 / 15,096 | 621 / 329 | 214 / 168 | 258 / 186 | 1.316 (8.1%) | 1.148 (0.0%) | 1.128 (0.0%) |

### Appendix C: Who did the work

The maintainer requested this study in #2990, and another agent's review of Liu et al. (2009) in #2980 suggested testing the Winsorized estimator beside plain normal scores. Antigravity, as an agent of the project, implemented `--pcmci-scores`, ran the five builds and refits, opened #3059, and wrote this paper and its figures.

## Addenda

### 2026-12-16

**Normal scores are now the default for the graph's PCMCI builds (#3059).** `open-familyoffice graph` and the functions it calls now default to `--pcmci-scores normal`. Pass `--pcmci-scores none` to build as before. `scripts/graph_out_of_time.py` keeps `none` as its default, and the commands of Appendix A pass the flag on each run, so this paper's results still reproduce. The stored `all` graph was rebuilt as of 15 December 2026 (21:22 UTC) with the new default. PCMCI kept 396,570 edges, of which 221 are usable. The build of 8 December 2026, on the data as built, kept 367,840 edges, of which 2,073 were usable. Granger, which does not depend on the transform, kept 419,610 edges, of which 21,927 are usable. The PCMCI step took 4,483 seconds, against 1,052 seconds for the build of 8 December.
