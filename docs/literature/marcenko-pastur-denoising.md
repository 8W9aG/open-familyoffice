# The Marčenko–Pastur Theorem and Its Use in Portfolio Allocation

**Citation.** Affan Hamid ("Affanhamid" on Medium, no affiliation given). "The Marcenko-Pastur Theorem and its use in portfolio Allocation". Medium, 12 July 2024, an 8-minute read. [medium.com/@affanhamid007](https://medium.com/@affanhamid007/the-marcenko-pastur-theorem-and-its-use-in-portfolio-allocation-3cbe2d976606). A blog post, with no venue and no code repository. The author's full name comes from the post's URL, and the post gives only "Affanhamid". The post cites no source for the theorem.

**Status.** **Not applicable.** The post's one usable idea, the Marčenko–Pastur edge, is already `independence.noise_edge`. Its allocation step has no rule a backtest could run, and two coding errors. The denoising that #614 might use is reviewed from its primary source in `nested-clustered-optimization.md`. #871 reviews Laloux et al. (1999), the source behind the edge for a correlation matrix of returns.

**Read.** Read on 2026-11-30 from a 17-page PDF of the web page, which the maintainer attached to the issue, because Medium refused automated requests (HTTP 403). I read all of its text and code. The equations, the charts and the full weight vectors were images or cut off, so I didn't see them.

## Summary

**Claim.** Most eigenvalues of a stock correlation matrix are noise. The ones above the Marčenko–Pastur upper bound are signal, and their eigenvectors are the "portfolios of interest".

**Method.**

- **The theorem:** take a T × N matrix of independent N(0, σ²) entries, and q = T/N. Its eigenvalues fall between λ₋ = σ²(1 − √(1/q))² and λ₊ = σ²(1 + √(1/q))². The post says "any eigenvalue outside this range is signal and any eigenvalue inside the range is noise."
- **Two simulations:** first a pure random 10,000 × 1,000 matrix, whose eigenvalues match the density. Then a random matrix mixed with a 100-factor structure, whose factor eigenvalues fall outside the bounds.
- **The example:** 48 large US stocks from Yahoo Finance, daily percentage changes of closes, and their correlation matrix with σ = 1. The eigenvalues above λ₊ are kept.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Eigenvalues above λ₊ | 48 stocks, daily returns, full history after dropping gaps | 3 |
| The largest eigenvalue | The same | 20.34, which the post calls "very risky" |
| The other two | The same | 3.45 and 2.21 |

The post gives no sample period, no out-of-sample test, no costs and no comparison with another portfolio.

## Where the claims go beyond the evidence

**No allocation.** The post ends at three eigenvectors, which it calls portfolios. Their weights are signed and scaled to unit length, not to sum to one. The post gives no rule for choosing among them or combining them. Its conclusion claims "more effective portfolio allocation", but nothing in the post allocates capital or tests a result.

**Two coding errors.**

- **Eigenvector rows:** `np.linalg.eigh` returns eigenvectors as columns, but the code pairs each eigenvalue with `eigvectors[i]`, a row. So the "weights" printed for each portfolio are not its eigenvector.
- **Below the band:** the code counts eigenvalues below λ₋ as significant, with `ev > lambda_plus or ev < lambda_minus`. The theorem gives no reason to treat an eigenvalue below the noise band as signal.

**Look-ahead.** The correlation matrix uses the whole history, so a portfolio built from it on any past date would know the future correlations.

**The largest eigenvalue is likely the market.** In correlation matrices of stocks, the largest eigenvalue is usually the market mode, the common move of all the stocks. Its eigenvector then has weights of one sign and similar size, close to an equal-weight portfolio, not a "very risky" bet. That is my reading, not the post's. The post's printed weights can't confirm it, because of the row error above.

**Untested assumptions.** The theorem assumes independent, equal-variance, light-tailed noise. Daily returns have fat tails and volatility clustering, which widen the band. The post doesn't say how much that moves the edge.

**Credit.** The two simulations show the theorem working where its assumptions hold, and the code is complete enough to run.

## Use in this repo

**The edge already exists (point 1).** `open_familyoffice/evaluation/stats/independence.py`'s `noise_edge(m, t)` is (1 + √(M/T))², the post's λ₊ with σ = 1 and q = T/N. `above_noise` counts the eigenvalues above it, to count trials for the deflated Sharpe ratio (#89). The calibration found that count measures common factors, not independent bets (#325, #307). If the repo ever denoises a matrix to allocate capital, it should reuse `noise_edge`, so the edge has one definition.

**Denoising for allocation (point 2).** The post gives no denoising rule. `nested-clustered-optimization.md` reviews the primary one. It fits the Marčenko–Pastur density to the eigenvalues, then replaces those below the edge with their mean. That page also finds the pool's 10 or so strategies too few for these tools, because the edge's fit is loose with so few assets.

**Look-ahead (point 3).** Any denoising in the repo must fit on each rebalance's training window only. The full-sample fit in the post is the same leak as the full-sample transforms in earlier reviews (#250, #263).

**Evaluation (point 4).** Before a denoised matrix is used, it must beat 1/N (`optimal-versus-naive-diversification.md`) and Ledoit–Wolf shrinkage (`honey-shrunk-covariance.md`) out of sample, after costs. The post offers no such test.

**Fat tails (point 5).** At daily horizons, fat tails and volatility clustering push more eigenvalues above the edge than independent noise would. A count above the edge is therefore an upper bound on the signal, which is one more reason `above_noise` counts common factors.

**The primary sources (point 6).** Yes: the review should go to Laloux et al. (1999), which #871 opens. López de Prado's denoising is already reviewed in `nested-clustered-optimization.md`, and Ledoit and Wolf's shrinkage in `honey-shrunk-covariance.md` and `nonlinear-shrinkage.md`.

**For the maintainer.** None. The post suggests no change to the decision rule.
