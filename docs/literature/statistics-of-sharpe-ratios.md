# The Statistics of Sharpe Ratios

**Citation.** Andrew W. Lo (Sloan School of Management, MIT, and AlphaSimplex Group). "The Statistics of Sharpe Ratios." *Financial Analysts Journal* 58(4), July/August 2002, pp. 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453). No code. The mutual fund returns come from CRSP and the hedge fund returns from the Altvest database. Neither is free, and the paper omits the hedge funds' names. AlphaSimplex Group, the author's firm, supported the research.

**Status.** **Used.** `open_familyoffice/evaluation/stats/metrics.py` (#8) computes the Sharpe ratio with Lo's IID standard error, tested against the paper's values (0.188 at SR 1.5 with T = 60).

**Read.** Read on 2026-11-27. The journal is behind CFA Institute membership, and I found no copy on the author's site. I read a copy that a Berkeley student group hosts ([traders.studentorg.berkeley.edu](https://traders.studentorg.berkeley.edu/papers/The-Statistics-of-Sharpe-Ratios.pdf)), 17 pages. It carries the journal's layout, page numbers 36 to 52 and "©2002, AIMR", so I take it as the published text. I extracted it with `pdftotext` and read the body, Tables 1 to 4 and the first two sections of Appendix A in its own words. I skimmed the rest of Appendix A, and saw Figure 1 only as axis labels. I recomputed Tables 1, 2 and 3 in full, and the claims that the text makes about Table 4.

## Summary

**Claim.** A Sharpe ratio is an estimate, and its error can be large. Serial correlation changes how a monthly Sharpe ratio converts to an annual one. Multiplying by √12 is correct only for IID returns, and for hedge funds it can overstate the annual Sharpe ratio by 65%.

**Method.**

- **The IID error.** With IID returns, √T (SR̂ − SR) is asymptotically normal with variance V_IID = 1 + SR²/2 (Eq. 8). So SE(SR̂) = √((1 + SR̂²/2) / T) (Eq. 9). SR and T are at the same frequency, such as monthly.
- **The non-IID error.** For stationary returns, a GMM estimator gives V_GMM, with the covariance matrix from the Newey–West procedure (Eq. 14 and 15, Appendix A).
- **Time aggregation.** For a q-period Sharpe ratio, SR(q) = η(q) SR, with η(q) = q / √(q + 2 Σ_{k=1}^{q−1} (q − k) ρ_k) (Eq. 20). Here ρ_k is the k-th autocorrelation. With all ρ_k = 0, η(q) = √q. Eq. 22 gives η(q) in closed form for AR(1) returns.
- **The cost of the GMM estimator.** When returns are in fact IID and Normal, the GMM estimate of SR(q) has a larger variance than √q SR̂ (Eq. 26 and 27). The paper advises the GMM estimator only when the Ljung–Box Q-statistic shows serial correlation (Eq. 28).
- **The example.** Monthly returns of the 10 largest U.S. mutual funds (T from 102 to 450) and of 12 hedge funds (T from 72 to 139). The hedge funds were chosen for a range of annual Sharpe ratios and at least five years of history. The risk-free rate is 5/12% a month. Standard errors use Newey–West with lags m = 3 and m = 6.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| IID, T = 60, SR = 1.50 and 3.00 (Table 1) | standard error | 0.188 and 0.303 |
| IID, SR = 0.25, 2.00 and 3.00 | share of V_IID due to the error of µ̂ | 97.0%, 33.3%, 18.2% |
| AR(1), ρ = 0, q = 12 (Table 2) | η(12) | 3.46 |
| AR(1), ρ = 20% and −20%, q = 12 | η(12) | 2.88 and 4.17 |
| IID Normal, SR = 2.00 a period, q = 2 (Table 3) | V_GMM(q) / V_IID(q) | 1.33 |
| IID Normal, SR = 1.00 a month, q = 12 | V_GMM(q) / V_IID(q) | 3.34 |
| 10 mutual funds | monthly SR̂ | 0.14 to 0.32 |
| The same | largest first-order autocorrelation | 12.4% (Fidelity Magellan) |
| The same | p-value of Q₁₁ | 13.2% to 80.2% |
| Fidelity Magellan | √12 SR̂ against SR̂(12) | 0.73 against 0.66 |
| Vanguard 500 Index | SR̂(12), 95% interval | 0.85, (0.33, 1.36) |
| 12 hedge funds | monthly SR̂ | 0.56 to 1.26 |
| The same | first-order autocorrelation | −20.2% to 49.0% |
| The same | funds with p-value of Q₁₁ below 5% | 7 of 12 |
| Convertible/option arbitrage | √12 SR̂ against SR̂(12) | 4.35 against 2.99 (overstated by 45%) |
| Mortgage-backed securities | the same | 4.03 against 2.44 (overstated by 65%) |
| Risk arbitrage A, ρ̂₁ = −4.9% | the same | 3.25 against 3.83 |
| Multistrategy B | SR̂(12), 95% interval | 1.17, (0.68, 1.66) |

My recomputation agrees with every cell of Tables 1, 2 and 3. From Table 4, I checked the 45% and 65% overstatements and the count of 7 funds. I also checked the new rank order "3, 2, 5, 7, 1, 6, 8, 4, 10, 9, 12, and 11" and the Multistrategy B interval.

## Where the claims go beyond the evidence

**The "IID" error assumes Normal returns.** Eq. 5 gives σ̂² the asymptotic variance 2σ⁴. That holds for Normal returns, not for IID returns in general, where it is E[(R − µ)⁴] − σ⁴. Skew and fat tails change V_IID. Mertens (2002) gives the general form, which the PSR paper uses (`docs/literature/sharpe-ratio-efficient-frontier.md`).

**No check of the intervals.** All the results are asymptotic. The paper doesn't simulate whether its 95% intervals cover the true Sharpe ratio at its sample sizes. Those go down to 72 months for the hedge funds.

**The GMM estimator's own error is large.** Table 3 shows a cost of 334% of the variance at a monthly Sharpe ratio of 1.00. The paper's Ljung–Box gate is a pretest, and the paper doesn't study how the pretest changes the final interval.

**The hedge funds are a chosen sample.** The author picked them for "a diverse range of annual Sharpe ratios" and at least five years of history, and their names are withheld. So no one can reproduce the example, and the funds that closed early are absent.

**The paper treats serial correlation as a property of returns.** It doesn't ask what causes the autocorrelation of hedge fund returns. It points to Getmansky, Lo & Makarov (2002) for "more detailed analysis".

**A small inconsistency.** Table 4's note cites Newey–West (1982), and Appendix A cites Newey and West (1987).

**Credit.** The author states that the IID assumption is "extremely restrictive". The paper says the Sharpe ratio "should never be used as the sole criterion" for a decision. It also states that the GMM estimator has a cost when returns are IID, and gives a diagnostic for when to pay that cost.

## Use in this repo

**#8 needs three errors, not one.** Lo's Eq. 9 is the Normal IID error. The PSR review gives the non-Normal IID error (Mertens). The LdP 2025 review (`docs/literature/how-to-use-the-sharpe-ratio.md`) adds AR(1) autocorrelation to it. #8 should state which one each result uses, and report the Ljung–Box Q-statistic beside it, as Lo advises.

**The tables are ready tests.** Tables 1, 2 and 3 recompute exactly from Eq. 9, 20 and 27. For example, SE = 0.188 at SR = 1.50 and T = 60, η(12) = 2.88 at ρ = 0.2, and V_GMM/V_IID = 3.34 at SR = 1.00 and q = 12. #8 can use any cell as a test value.

**Annualising is a real risk here.** The repo's strategies run on hourly, daily and event-driven clocks. A √q rule from hourly returns to a year uses q in the thousands, and Table 2 shows that small autocorrelations then move η(q) far. Comparing strategies at different frequencies needs η(q), or a Sharpe ratio computed on returns aggregated to one common horizon.

**The cost of the GMM estimator is smaller for realistic Sharpe ratios.** Table 3's rows start at a Sharpe ratio of 0.50 a period. At a monthly Sharpe ratio of 0.25, Eq. 27 gives V_GMM/V_IID = 1.21 for q = 12. So the pretest matters less for typical strategies than Table 3 suggests.

**Stale prices make autocorrelation.** Paper trades in thin markets, such as prediction markets and small crypto tokens, can mark positions at stale prices. That smooths returns and inflates √q SR̂, as the hedge funds show. The harness (#87) should report ρ̂₁ and Q with each Sharpe ratio.

**The tests downstream depend on it too.** The haircut (#94) and StepM (#11) turn Sharpe ratios into t-statistics. With autocorrelated returns, those statistics need Lo's correction or a HAC error. The haircut and StepM reviews say the same.

**A question for the maintainer.** Which horizon does the verdict (#12) compare Sharpe ratios at: a year for every strategy, or each strategy's own frequency with η(q)?
