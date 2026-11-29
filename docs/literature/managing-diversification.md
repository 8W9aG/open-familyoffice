# Managing Diversification

**Citation.** Attilio Meucci. "Managing Diversification." *Risk* 22(5), 2009, pp. 74–79. The working paper, "this version: September 27 2010", is on [SSRN 1358533](https://ssrn.com/abstract=1358533), 23 pages with appendices. Its footnote says the article "is published as" the *Risk* paper. MATLAB code is on [MATLAB Central File Exchange 23271](http://www.mathworks.com/matlabcentral/fileexchange/23271). The working paper gives no affiliation beyond an e-mail at symmys.com, and no funding disclosure.

**Status.** **Planned.** #767 reports the effective number of bets for each portfolio, and #614 builds the first portfolios. This is one of the 32 reviews that #614 rests on. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the SSRN working paper, which the maintainer supplied on the issue. I read the main text in full with `pdftotext`, and skimmed the appendices. The text layer garbles the figures, so I saw them only through their captions and the text. I did not see the *Risk* article, which may differ from the working paper.

## Summary

**Claim.** A portfolio's diversification is best seen in uncorrelated sources of risk, its principal portfolios. The entropy of its risk across them gives one number, the effective number of uncorrelated bets, that works for any market and for long/short positions.

**Method.**

- **Principal portfolios.** Decompose the covariance of returns as E′ΣE = Λ. The columns of E are uncorrelated portfolios, and Λ holds their variances.
- **The diversification distribution.** Write the weights as w̃ = E⁻¹w. The share of variance from the n-th principal portfolio is

  $$p_n = \frac{\tilde w_n^2 \lambda_n}{\operatorname{Var}(R_w)}.$$

  The shares are positive and sum to 1. Each one equals the R² of the portfolio's return on that principal portfolio (Appendix A.2).
- **The effective number of bets.** The exponential of the shares' entropy:

  $$N_{\mathrm{Ent}} = \exp\left(-\sum_n p_n \ln p_n\right).$$

  It is 1 when one principal portfolio carries all the risk, and N when the risk is spread evenly.
- **Against a benchmark,** replace w by w − b. **Under constraints,** replace the principal portfolios by *conditional* ones that span only the trades the constraints allow (equations 10–17). The same device can drop eigenvectors that random matrix theory marks as noise.
- **The mean-diversification frontier.** Maximise N_Ent subject to an expected return of at least φ and the investment constraints (equation 19). With trading costs, a greedy search adds one trade at a time (Appendix A.7).

**Findings, as the source reports them.** All are illustrations, with no test out of sample.

| Setting | Number | Value |
| --- | --- | --- |
| 30 mid-cap stocks, equal weights against a cap-weighted benchmark | tracking error | 1.89% |
| The same | effective number of relative bets | about 5.5 |
| The same, frontier with weights from −10% to 100%, low φ | effective number of relative bets | approaches 30 |
| A fund benchmarked to the Russell 3000, equal weights | effective number of relative bets | about 9 |
| The same, after two trades chosen by the greedy search | effective number of relative bets | about 110 |

The 30-stock example sets the expected returns to half of each stock's volatility. The author says the equal-weight allocation "is heavily suboptimal" on the frontier.

## Where the claims go beyond the evidence

**No test of whether more bets pay.** The paper defines the measure and shows what it gives. It never tests whether portfolios with more effective bets have lower drawdowns or better risk-adjusted returns out of sample.

**The number depends on the covariance estimate.** The principal portfolios come from an estimated covariance, smoothed exponentially from daily data in the examples. The paper does not show how much N_Ent moves with the window or the smoothing. It names random matrix theory's doubts about small eigenvalues, and offers only to condition them away.

**Another basis gives another number.** The principal components are one choice of uncorrelated portfolios. The paper does not discuss whether another uncorrelated basis would give a different count. This point is my own reading of the method, not a claim of the paper.

**The frontier needs expected returns.** The mean-diversification frontier brings back the expected returns that minimum variance avoids. The example sets them by assumption.

## Use in this repo

**It measures a portfolio, not a pool.** N_Ent depends on the weights. So it answers "how many independent bets does this mix of strategies take?", not "how many independent strategies does the pool hold?". `independence.py` answers a different question: how many independent trials a family holds, for the deflated Sharpe ratio (#89). The two should stay apart. Its docstring already warns that a count of common factors is not a count of independent bets (#325).

**Report it, don't optimise it, at first.** #767 adds N_Ent and the risk shares to each portfolio's tearsheet. #614 can then compare its three portfolios by their effective bets. 1/N and inverse volatility on the same strategies are the baselines. Maximising N_Ent is itself a weighting rule, close to risk parity across principal portfolios. It could be one of #614's candidates later, with the window and the basis as trials (#7).

**Few strategies and short histories.** With about 10 strategies (#425), N_Ent is at most 10. The principal components of a short history are noisy, so the number should come with its window. The paper's conditioning device can drop the smallest components, but that is a choice, and so a trial.

**It could join the score.** #591 rewards low correlation with the pool. A strategy's effect on the pool's N_Ent is the bets added when it joins at its weight. It measures the same thing, and it accounts for the weights. That would be a change to the score, which needs the maintainer's decision.
