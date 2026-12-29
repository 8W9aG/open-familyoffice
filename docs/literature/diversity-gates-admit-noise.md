# Diversity Gates Admit Noise: Correlation Filters and False Discoveries in Large-Scale Alpha Mining

**Citation.** Shreehitha Arushan Cheekoti (the paper gives no affiliation). "Diversity Gates Admit Noise: Correlation Filters and False Discoveries in Large-Scale Alpha Mining." December 2026 (revised). [SSRN 7825340](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7825340). Preprint, no venue given. The paper says that code is "provided with the paper", but the PDF has no link to it. The data are public: two price panels from the skfolio library, and Binance's archive. The paper discloses no funding and no use of tools. The abstract on Crossref describes two markets. The revised PDF adds a third, crypto.

**Status.** **Used.** [`null-twins.md`](../analyses/null-twins.md) plants null strategies among the climb's candidates and counts how many it admits (#4823). That is this paper's test, applied to our own selection. At a cap of 1, every planted climb admitted at least one null.

**Read.** Read on 2026-12-29 from the PDF that the maintainer supplied, 22 pages. A model (Claude) read all of it in the source's own text: Sections 1 to 9, Tables 1 to 4, and Appendices A and B. It saw Figures 1 to 5 as page images, so any value taken from a figure is approximate. It didn't look for the code or run it.

## Summary

**Claim.** Alpha searches often keep a candidate only if its correlation with each kept alpha is below a cap. As the search grows, this gate fills the pool with false discoveries. Without the gate, the false share stays constant.

**Method.**

- **The gate.** A candidate joins if its in-sample Sharpe ratio is above a hurdle and its highest correlation with the pool is below a cap. The base case is a t-statistic of 2.17 and a cap of 0.7. The hurdle is a Sharpe ratio of 1.25 a year on three years of days.
- **The theory.** Real premia lie near a subspace of few dimensions, so a pool under the cap holds a bounded number of them (Theorem 1). A lucky series points in a random direction among as many dimensions as there are days. It passes the cap almost always (Proposition 1). So the false share tends to one (Theorem 2).
- **Decoys.** At each step, a synthetic null also goes through the gate, and never joins. The count of decoys that pass estimates the false discoveries (Proposition 3).
- **Simulations.** 40,000 candidates, of which 90% are null, with 10 premium streams and 30 replications. A second model adds null families, shared risk factors and heavy tails.
- **Real data.** 12,000 formulaic alphas from close prices in each of three markets: 1,455 NASDAQ stocks, 64 FTSE 100 stocks and 614 crypto pairs. The crypto universe keeps the delisted coins. Each planted null applies a real alpha's weights to randomly relabelled assets. Results are means over 20 random orders of the search.

**Findings, as the source reports them.** "OOS" means out of sample. Sharpe ratios are a year, and before costs except where the table says so.

| Setting | Number | Gated | Ungated |
| --- | --- | --- | --- |
| Gaussian simulation, 250 candidates | false share | 0.30 | about 0.19 |
| The same, 1,000 candidates | false share | 0.49 | about 0.19 |
| The same, 40,000 candidates | false share | 0.92 | 0.19 |
| Second simulation, 40,000 candidates | false share | 0.70 | 0.22 to 0.24 |
| Simulation, cap of 0.5, 20,000 candidates | false share | 0.97 | 0.20 |
| Simulation, cap of 0.9, 20,000 candidates | false share | 0.20 | 0.20 |
| Simulation, hurdle of 2.0, 20,000 candidates | OOS Sharpe ratio of the pool | 3.81 | 3.21 |
| NASDAQ, 500 to 24,000 candidates | share of planted nulls | 0.14 to 0.53 | 0.06 to 0.07 |
| FTSE 100, the same | share of planted nulls | 0.07 to 0.29 | 0.04 to 0.04 |
| Crypto, the same | share of planted nulls | 0.20 to 0.48 | 0.16 to 0.15 |
| NASDAQ, FTSE 100, crypto | mean OOS Sharpe ratio of a member | 0.61, 0.45, 0.58 | 0.83, 0.52, 0.75 |
| NASDAQ, FTSE 100, crypto | OOS Sharpe ratio of the pool | 1.75, 1.13, 2.14 | 1.45, 0.97, 1.90 |
| The same, clusters weighted equally | OOS Sharpe ratio of the pool | | 1.78, 1.15, 2.15 |
| Costs of 5 bp of turnover | share of planted nulls | 0.07, 0.00, 0.15 | 0.00, 0.00, 0.04 |
| Costs of 5 bp of turnover | mean OOS Sharpe ratio of a member | 0.22, −0.38, −0.22 | 0.23, −0.17, −0.14 |

- **Rejected against admitted.** After the first quarter of the search, candidates that the gate rejects earn an OOS Sharpe ratio of 0.84, 0.52 and 0.78. Those that it admits earn 0.66, 0.44 and 0.58.
- **Decoys.** Relabelled decoys give 0.97, 1.05 and 0.97 times the planted nulls that joined. Decoys from block sign flips give 1.56 to 1.65 times, or 1.17 to 1.53 times with the mean removed.
- **A hurdle from the decoys.** A decoy estimate below 0.1 needs a t-statistic of about 3.5 on NASDAQ and in crypto, and 3.0 on the FTSE 100.

## Where the claims go beyond the evidence

**The paper doesn't test that clustering keeps out noise.** The abstract says that clustering matches the gate's balance "without admitting noise". Table 2 reports clusters only for the stream with no planted nulls. By the paper's own geometry, a lucky series is close to nothing else, so it forms a cluster of its own. I simulated the paper's Gaussian model to check. At 20,000 candidates and 10 seeds, the gate's pool is 87% null, close to the paper's 86%. The best member of each cluster is null in 89% of clusters. So in this model clustering admits as much noise as the gate. The hurdle has to remove the noise.

**The gated pool is better on real data.** Its OOS Sharpe ratio beats the ungated pool's in all three markets. The author reports this plainly, and explains it by unequal family sizes. But the title and abstract stress the mean member, which isn't what an investor holds.

**The headline effect is before costs.** At 5 bp, the planted share on the FTSE 100 is 0.00 with and without the gate. The mean OOS Sharpe ratio is negative there and in crypto. The effect that remains is 0.07 on NASDAQ and 0.15 in crypto.

**"Novelty is a warning sign" rests on one market.** Only the FTSE 100 shows a lower OOS Sharpe ratio at a lower correlation. In Figure 5, the least correlated NASDAQ and crypto candidates earn as much as the others or more, with wide intervals. The author says that those bins are too noisy to show a slope.

**The bound is far from the simulated case.** With 10 streams and a cap of 0.7, Theorem 1 allows about 350,000 signals that lie exactly in the subspace. The simulated variants lie about 22 degrees from it. There I get a bound near 5 × 10¹⁷. The simulated pool stops near 49. So the simulations show the saturation, and the theorem doesn't predict its size.

**The 20 orderings aren't 20 samples.** Each one shuffles the same candidates over the same OOS years. "Every ordering" and the small standard deviations describe the order of arrival. They don't give the error from one history of returns, and the paper gives no interval for that.

**The decoys match the planted nulls by design.** Both relabel assets, so a ratio near 1 is no surprise. The block sign flips are the independent test, and they overstate the count by 17% to 65%.

**Credit.** The author calls the theory stylised. The limitations section adds that both equity panels have survivorship bias, and that costs remove most of the alphas. The paper also shows the settings where the gate helps.

## Use in this repo

**Our rules have no cap on pairwise correlation, but they prefer a low one.** `pool_score.select` and the climb (`open_familyoffice/pooling/climb_pool.py`) add the strategy that most raises the pool's achievable return. When risk binds, that is the pool's Sharpe ratio, so a low correlation helps a candidate ([soundness.md](../soundness.md) §6, S2). The proofs cover only a hard cap. The mechanism still applies, because a lucky series is close to uncorrelated with the pool.

**The bootstrap floor does most of the work.** I ran our greedy rule on the paper's Gaussian model, with and without the floor. The floor lets a strategy join only when the 5% bootstrap quantile of its score is above 0. The candidates are those that pass the paper's hurdle. The table gives the null share, with the mean number of members in brackets.

| Sample and search | Ungated | Gate at 0.7 | Greedy, no floor | Greedy, with the floor |
| --- | --- | --- | --- | --- |
| 3 years, 1,000 candidates | 0.21 | 0.55 (26) | 0.58 (25) | 0.04 (2.5) |
| 3 years, 4,000 candidates | 0.20 | 0.71 (79) | 0.82 (63) | 0.05 (2.8) |
| 3 years, 20,000 candidates | 0.20 | 0.87 (322) | 0.95 (203) | 0.22 (3.7) |
| 10 years, 1,000 candidates | 0.14 | 0.50 (29) | 0.45 (32) | 0.00 (3.8) |

- Each row has 20 seeds, except 20,000 candidates, which has 10. The floor's 0.22 has a standard deviation of 0.26 across seeds.
- So a soft preference is no safer than a cap. The floor protects the pool by stopping it early.
- The model is kind to the floor. Its returns are independent and Gaussian, and its real streams have Sharpe ratios of 0.8 to 2.0. Our records have fat tails and weaker signals.

**The size of our search is where the effect starts.** The climb on #3483 read 595 strategies, and the study on #2268 read 770. In the paper, the gated false share is already 0.30 at 250 candidates and 0.49 at 1,000. The climb stopped at 3 members at a cap of 1, about where the floor stops in the simulation.

**We have already admitted a planted null.** With regimes, the climbs on #3483 at caps of 1, 5 and 10 chose `insider-copy-hashed` third. That control copies insiders that a hash chooses, so it has no skill by design. The climb now leaves controls out. That removes the known null, but it doesn't measure the unknown ones. [`null-twins.md`](../analyses/null-twins.md) does (#4823).

**The "offsetting" rule has no floor.** `offsetting` in `scripts/pool_selection_model.py` stops at *k* members, or when none raises the Sharpe ratio. In the simulation with 3 years and 1,000 candidates, its first 10 members are 51% null. The 10 highest Sharpe ratios are 1% null. [The study on #2268](../analyses/strongest-or-offsetting.md) found a Sharpe ratio of 0.34 for offsetting and 0.57 for strongest, with p = 0.30. The paper gives a reason to expect that order, but our data don't settle it. The simulation also shows the other side. With 10 years of days, the offsetting 10 are 20% null, yet their pool has the higher OOS Sharpe ratio, 3.7 against 2.9.

**We already count trials, not admissions.** Each candidate at each step of a climb is a trial of the pool in the ledger. The climbs on #3483 made 11,278 trials, and the pool's deflated Sharpe ratio is 0.00. This is the paper's first recommendation. #1208 reports how dependent the trials are, and keeps the nominal count in the deflation. The paper supports that choice.

**The draw's correlation threshold isn't a gate.** `open_familyoffice/research/needs.py` counts a market's strategies with a weekly correlation below 0.3 with the live portfolio. It only weighs which market the next draw researches. A lucky strategy with a low correlation makes its market look less in need, so noise can misdirect the draw. It can't put a strategy in the portfolio.

**Diversity across draws (#2089).** A high effective rank of returns can come from noise alone. So #2089 should report diversity beside the out-of-sample Sharpe ratio, and never as evidence of independent discoveries.

**Costs and the hurdle help us.** Our records are net of costs, which the paper finds is where the gate does least harm. Its decoy hurdle of 3.0 to 3.5 agrees with the t-statistic near 3 of Harvey, Liu and Zhu, which the paper cites.

**A question for the maintainer.** The climb scores every strategy, whatever its verdict (S1, #598), so the floor is its only guard before the paper trade. #4823 finds that nulls pass the floor. Should the climb use a stricter quantile, or a hurdle that rises with the number of candidates?
