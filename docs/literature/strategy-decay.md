# When Do Systematic Strategies Decay?

**Citation.** Antoine Falck, Adam Rej (both Capital Fund Management, New York) and David Thesmar (Capital Fund Management, and MIT, NBER and CEPR). "When do systematic strategies decay?" *Quantitative Finance* 22(11), 2022, pp. 1955–1969, published online 8 August 2022. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810). Preprint: "Why and how systematic strategies decay", [arXiv 2105.01380](https://arxiv.org/abs/2105.01380), v1, 4 May 2021, also SSRN 3845928. No code. The U.S. data are CRSP–Compustat, which isn't free, and the international data are CFM's own. All three authors work at a hedge fund, and the paper builds on a co-author's earlier work (Rej et al. 2019). No funding or conflicts are stated.

**Status.** **Planned.** #12 (the verdict) and RQ5 (#32) need an expected decay for a backtest. This paper gives one, and names signs of overfitting that predict more decay. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from arXiv v1 (May 2021), 45 pages. The journal version, retitled, is behind a paywall, and I couldn't read it, so its numbers may differ. A subagent extracted the whole text with `pdftotext` and read it, and checked pages 10, 12 and 29 against page images. Nobody looked at the figures beyond their captions and fitted lines. I checked the quotes behind two errors listed below, and the conversion of the date slope.

## Summary

**Claim.** Published U.S. equity anomalies lose about half their Sharpe ratio after publication. The publication year explains 30% of the variation in decay: later papers decay more, by 5 percentage points a year. Signs of overfitting, such as the number of operations in the signal and its sensitivity to outliers, explain more. The costs of arbitrage explain little.

**Method.**

- **The sample.** 72 anomalies published 1977 to 2008, rebuilt from CRSP–Compustat with each paper's formulas, mostly top against bottom decile. Annual accounting data wait four months. The beta hedge uses a rolling 36-month regression. Daily returns run January 1963 to April 2014.
- **In and out of sample.** In sample is the paper's own sample period. Out of sample is after publication, to April 2014. Two other checks: the largest 500 and 1,000 U.S. stocks, and ten international stock pools from about 2000 to 2018.
- **The decay measure.** The discount ratio q = SR_OOS / SR_IS, for the 60 factors with an in-sample Sharpe ratio of at least 0.3.
- **The candidate causes.** Four measures of the cost of arbitrage: holding period, Amihud illiquidity, and two market-cap ratios. Eight measures of overfitting, including a t < 3 dummy and the number of operations in the signal. Two measure sensitivity to outliers: the Sharpe ratio after dropping 10% of stocks at random, and after dropping the top 0.1% of contributions. Plus the publication date.
- **The regressions.** Univariate OLS of q on each measure, then a "horse race" with an average of the arbitrage measures and an average of the overfitting measures.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| 72 factors, in sample | mean annual Sharpe ratio (t) | 0.98 (4.52) |
| 60 factors with SR ≥ 0.3, after publication | OOS SR against IS SR, slope through the origin | 0.57 |
| The same | median discount ratio | 0.55 |
| Largest 1,000 and 500 U.S. stocks | decay | 33% and 20% |
| Ten international pools, average | median discount ratio, simple size adjustment | 0.41 |
| Publication year | univariate coefficient on q (t), R² | −0.35 (−5.06), 0.31 |
| Number of operations > 2 | the same | −0.49 (−2.72), 0.11 |
| Sharpe ratio after dropping the top 0.1% | the same | −0.21 (−2.99), 0.14 |
| t-statistic < 3 | the same | −0.15 (−0.8), 0.01 |
| Year − 1990 alone (Table 8) | coefficient (t), R² | −0.05 (−4.9), 0.30 |
| Year, arbitrage, overfitting (Table 8) | coefficients (t), R² | −0.041 (−4.9), −0.13 (−1.5), −0.28 (−3.0), 0.47 |

The paper says performance decays "about one year and a half before publication", which fits the circulation of preprints. The date slope in Unix time, 1.60 × 10⁻⁹ a second, is 0.05 a year, as the text says.

## Where the claims go beyond the evidence

**About 60 points, with naive errors.** Every decay regression has one observation per factor, 55 to 60 in all. The t-statistics are plain OLS, with no clustering, although several factors come from the same paper. Thirteen candidate variables are tested with no correction, and the composite indices are built after seeing the univariate results.

**Publication year is confounded with the length of the test.** Recent factors have short out-of-sample windows ending in 2014, so their out-of-sample Sharpe ratios are noisier. The paper's own correlation table shows the publication date related to sample length (−0.54), but it doesn't discuss this.

**No test of the prediction.** The paper explains decay in the same 60 factors it fits. It never holds factors out to check that its measures predict decay.

**The international results are fragile.** The size adjustment gives discount ratios above 1 for two pools (1.78 for the FTSE 100). The authors call the international data "not a perfect out-of-sample test".

**An R² through the origin.** The slope of 0.57 comes from a fit through the origin, so its R² of 67% is uncentred and overstates the fit.

**Errors in the preprint.**

- Page 4 says that "every decade the applicable haircut decreases by approximately 50%". With q falling 0.05 a year, the haircut increases.
- The text speaks of "six proxies signaling overfitting" and "11 variables". The tables define eight overfitting measures, 13 variables in all.
- The abstract credits three overfitting measures with 15% more R². Table 8 uses the average of all of them, on a different sample (55 factors against 60).
- A footnote says "the factor 12 is simply" an integral that equals 1/12.

**Credit.** The authors call the international test "an abuse of language" and say they may have missed proxies. They report that the t < 3 screen didn't predict decay, against their expectation. They rebuild each factor causally, and wait four months for accounting data.

## Use in this repo

**Halve a published backtest, and more for recent ones.** The decay here, about half, agrees with McLean & Pontiff (`docs/literature/post-publication-decay.md`). It is larger for later signals. The verdict (#12) can take a strategy's expected forward Sharpe ratio as about half its backtest, as a starting point.

**Measure sensitivity to outliers.** Two checks are cheap and predicted decay. The first recomputes the Sharpe ratio after dropping the top 0.1% of contributions. The second gives the spread of the Sharpe ratio when 10% of the assets are dropped at random. #11's sensitivity report should include both.

**Count the operations in a signal.** Signals that need more than two operations decayed more. The registry can record a strategy's operations and fields, and the trial ledger (#7) its variants.

**Don't rely on t > 3 alone.** The paper found that the t < 3 screen didn't predict decay. The haircut and multiple-testing tests remain needed for false discoveries, but they don't measure decay.

**Decay is smaller in large, liquid stocks.** Here, the largest 500 stocks lost 20% and the whole market about half. That is the opposite of McLean & Pontiff's finding that cheap-to-trade predictors decay more. The two papers measure different things, and the repo shouldn't rely on either sign without its own data.

**A question for the maintainer.** Should the verdict (#12) halve a backtest's Sharpe ratio by default, and shrink it further for strategies that are sensitive to outliers or complex?
