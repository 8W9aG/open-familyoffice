# Margin-Based Asset Pricing and Deviations from the Law of One Price

**Citation.** Nicolae Gârleanu (Haas School of Business, UC Berkeley, and NBER) and Lasse Heje Pedersen (NYU Stern, and NBER). The affiliations are the working paper's. "Margin-based asset pricing and deviations from the law of one price". *Review of Financial Studies* 24(6), 2011, pp. 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027). The journal details come from Crossref. The open version is [NBER working paper w16777](https://www.nber.org/papers/w16777), February 2011, 51 pages. The CDS-bond basis data come from "a major broker-dealer", and the margins from "a broker's estimates". No code is shared, and the working paper states no funding.

**Status.** **Used.** The capital-efficiency paper (`papers/capital-efficiency/`, #30) cites it as the economics of margin. The paper's return on capital divides by the margin that this model prices.

**Read.** Read on 2026-11-29 from the NBER working paper, 51 pages, with a text layer. I read the abstract, the introduction, the model's set-up and Propositions 1 to 4 in the source's own text. From Section 3, I read the CDS-bond basis's time-series and cross-sectional tests. I read the parts on covered interest parity, the Fed's lending facilities and capital requirements only in part. I didn't read the appendix's proofs. I saw the tables only where the text quotes them.

## Summary

**Claim.** When investors face margin constraints, a security's required return depends on its margin as well as its beta. The required excess return is the CAPM's beta term plus the margin times a "margin premium". In a funding crisis the premium rises. Then securities with the same cash flows but different margins trade at different prices, which is a "basis".

**Method.**

- **The model.** Agents differ in risk aversion. The risk-tolerant agents want leverage, but each position needs margin. A Lagrange multiplier $\psi_t$ on the margin constraint is their shadow cost of capital.
- **Proposition 1.** The spread between uncollateralized and collateralized loans equals $\psi_t$.
- **Propositions 2 and 3, the margin CAPM.** This is the required return of a long position.

  $$\mu^i_t - r^c_t = \lambda_t \beta^i_t + x_t \psi_t m^i_t.$$

  Here $m^i_t$ is the margin, and $x_t$ is the risk-tolerant agents' share of the aggregate risk tolerance.
- **Alpha per margin.** The authors define $AM^i = (E[r^i] - r_f - \beta^i \times \text{premium})/m^i$, the abnormal return on "a maximally leveraged dollar". In equilibrium every asset has the same alpha per margin, equal to the margin premium.
- **Proposition 4, the basis.** Two securities with the same cash flows differ in required return by $\psi_t$ times their margin difference, adjusted for their betas.
- **The tests.** Monthly data, 2005 to 2009. The time-series test regresses the CDS-bond basis on the LIBOR–repo spread, the Fed's survey of credit standards, and the dividend yield. The cross-sectional test compares the investment-grade basis with the high-yield basis, each over its margin difference.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| A worked example, crisis | shadow cost $\psi$, risk-tolerant share $x$, margin premium | 10%, 40%, 4% |
| The same, a margin of 50% | extra required return | 2% |
| CDS-bond basis, investment grade | bond margin, CDS margin, basis effect | 25%, 5%, 10% × 20% = 2% |
| High yield against investment grade | margin difference | about 50% against 20% |
| Basis regressed on credit standards, levels | $R^2$, investment grade and high yield | up to 75% and 67% |
| Basis regressed on the dividend yield, levels | $R^2$ | over 80% for both |
| The same regressions, in changes | $R^2$ | 23% to 47% |

## Where the claims go beyond the evidence

**Margins are estimated, and opaque.** The authors say the margins "are based on a broker's estimates". They are "subject to a substantial amount of uncertainty since margins are opaque and vary between brokers and clients and over time". The cross-sectional test divides each basis by these estimates.

**One crisis, persistent series.** The data are monthly from 2005 to 2009, around one funding crisis. The authors warn that regressions of persistent series in levels can be biased, and report changes too. The $R^2$ falls from over 75% in levels to 23% to 47% in changes.

**Two points in the cross-section.** The cross-sectional slope is fitted each month on two bases, investment grade and high yield, so the test of proportionality rests on two margin differences.

**Credit.** The model nests the CAPM when margins are zero. The authors give worked magnitudes that a reader can check, and they report the regressions in changes as well as levels.

## Use in this repo

**Alpha per margin is a return on capital.** The capital-efficiency paper's return on capital, mean profit over mean capital locked, is this paper's alpha per margin without the beta adjustment. The model says what it should be in equilibrium. When margin constraints bind, every asset earns the same alpha per margin, the margin premium. Suppose a strategy earns more per unit of margin than others. Then it either takes a risk the beta misses, or exploits a constraint that others face. That is the model's reading, and the project has no test of it.

**Capital use and the pool score.** `open_familyoffice/costs/capital.py` measures capital use as gross exposure, because the harness records no margin. The pool score's capital part (S5) penalises strategies that need capital when the others do. This paper says that the cost of capital is not constant: it is $\psi_t$, which rises in a funding crisis. So the overlap matters most exactly when funding is scarce. A pool that needs capital in a crisis pays the most for it then. That is my reading of Proposition 1, not a test.

**Margins differ by market, which Table 1 of the capital-efficiency paper lists.** The basis example, a bond at 25% margin against a CDS at 5%, shows why the same exposure can lock very different capital. A return on capital must use the margin that the venue actually charges, not a notional.

**A basis strategy is out of reach.** The CDS-bond basis needs bond and CDS prices and margins, which the project's datasets don't have. Covered interest parity, the paper's other basis, needs forward and money-market rates, which FRED has only in part. No issue is opened.

**Related pages.** `betting-against-beta.md` reviews Frazzini and Pedersen (2014), which applies the same idea, leverage constraints, to the cross-section of stocks. `efficiently-inefficient.md` reviews Pedersen's book, which lists alpha-to-margin among performance measures.
