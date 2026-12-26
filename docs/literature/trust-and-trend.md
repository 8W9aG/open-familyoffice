# Trust and Trend: How a Transformer Learns Which Risk Premia to Believe

**Citation.** Jim Kyung-Soo Liew (SoKat and Johns Hopkins University, Whiting School of Engineering) and Katherine Liew (Frank J. Fabozzi Associates and University of Chicago). "Trust and Trend: How a Transformer Learns Which Risk Premia to Believe." Working paper, draft of December 22, 2026, 40 pages. [SSRN 7855381](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7855381). Preprint, no venue given. Footnote a discloses that Claude (Anthropic) wrote the code, ran the analyses, and drafted the text under the authors' direction. Appendix C prints abridged and verbatim Python snippets from `new_asset_allocation/v4`, but the paper releases no public code repository or trained weights.

**Status.** **Planned.** CORAL's full leveraged long-short design does not fit `open_familyoffice/portfolio_weights.py`, which combines strategies long-only without return forecasts. However, its non-neural rules are directly testable on tradable ETFs (#4408). Those rules are the fixed ridge rule of Kozak, Nagel, and Santosh (2020) and the distilled three-feature rule. Its factor-momentum finding also supports #3640.

**Read.** Read on 2026-12-27 from the 40-page PDF that the maintainer supplied after SSRN blocked automated fetches (`403`). I read every page verbatim: Sections 1 to 7, Tables 1 to 11, Figures 1 to 9, and Appendices A, B, and C. That includes the printed Python code. I did not run the code or inspect the unlinked repository.

## Summary

**Claim.** CORAL anchors on the value-weighted market portfolio and lets a committee combine a trend agent with a transformer-guided risk-premium agent. That design beats the market, risk parity, and equal weight across seven equity testbeds after costs. Leverage is essential because the tilts are long-short. A 150/50 cap keeps about 90% of the gain, whereas a long-only cap erases it.

**Method.**

- **Data.** Seven value-weighted portfolio sets from Kenneth French's data library, with monthly returns above the one-month Treasury bill. Daily returns enter where five complete years exist. The sets are US 10 and 49 industries (from July 1926) and US 5×5 size-value (25, from July 1926). Four regional 5×5 size-value sets cover Europe, Japan, Asia Pacific ex-Japan, and North America (25 each, in US dollars, from July 1990). Empty holiday rows in regional daily files drop without imputation.
- **Anchor and committee (CORAL).** Each month $t$, using only data before $t$, CORAL sets target weights $\mathbf{w}_t^* = \mathbf{m}_t + \theta_{1,t}\mathbf{a}_{1,t} + \theta_{2,t}\mathbf{a}_{2,t}$ around value weights $\mathbf{m}_t$. A fixed chair takes $b = 0.3$ of the trend tilt and $b\beta = 0.3 \times 0.375 = 0.1125$ of the premium tilt. A mean-variance committee sets non-negative seats $c_{k,t}$ for the remaining $1 - b = 0.7$. It assumes equal information ratio $0.1$, scales committee tracking error to $0.3$, and smooths seats 30% per month. Trades move weights halfway toward $\mathbf{w}_t^*$ outside a $0.25/N$ no-trade band and cap gross exposure at 3× capital.
- **Trend agent ($\mathbf{a}_1$).** Computes normalized daily MACD signals at (8, 24), (16, 48), and (32, 96) trading days. It maps each signal through $\varphi(z) = z e^{-z^2/4}/0.89$ and floors the average at zero. It allocates risk budgets in proportion to the score, scales by breadth, and subtracts $\mathbf{m}_t$.
- **Premium agent ($\mathbf{a}_2$).** Splits a forecasted covariance matrix $\mathbf{S}_{\mathrm{prem}}$ into orthonormal eigenvectors $\mathbf{u}_j$ and eigenvalues $\lambda_j$, then drops the market direction $j_{\mathrm{mkt}}$. It sets $\mathbf{p}_2 \propto \sum_{j \neq j_{\mathrm{mkt}}} h_j (\hat{\pi}_j / \lambda_j)\mathbf{u}_j$ and moves 20% per month toward target. The fixed rule (Kozak, Nagel, and Santosh, 2020, KNS) sets $h_j^{\mathrm{KNS}} = \lambda_j / (\lambda_j + 10\bar{\lambda})$. That matches ridge regression $(\mathbf{S}_{\mathrm{prem}} + 10\bar{\lambda}\mathbf{I})^{-1}\hat{\boldsymbol{\mu}}$ without the market mode.
- **Attention network.** A five-seed ensemble of small set transformers without position encoding replaces $h_j^{\mathrm{KNS}}$. Each network reads 18 sign-invariant features per direction: 10 direction features and 8 month features including VIX and NFCI $z$-scores. It applies two 16-unit layers, layer normalization, two 8-dimensional attention heads, and a logistic head. Each network has 1,409 parameters in the trust path and 1,579 active parameters including the 170-parameter covariance forecast $g_\psi$.
- **Training and evaluation.** Each network maximizes average Sharpe gain over $\max(SR^{EW}, SR^{\mathrm{tan}})$ plus half the worst-quarter gain, minus turnover and mean-trust penalties. Training spans 49 universes: the seven testbeds, 11 asset classes, four emerging-market sets, one coarse US set, and 36 random subsets or composites. Early stopping fits through 1990 and validates on 1991–1995. The authors refit through 1995 (evaluated on 1996–2005) and through 2005 (evaluated on 2006–2025). Every rule pays 0.1% of one-way value traded (0.25% in training) and borrows at T-bill + 0.5%/year. Every rule scales monthly returns to equal weight's trailing 36-month volatility (capped at 3×). Common-block bootstraps test Sharpe differences.

**Findings, as the source reports them.**

| Setting | Comparison | Reported result |
| --- | --- | --- |
| Table 5: 2006–2025, seven testbeds | Average Sharpe: CORAL / Market / RP / EW | 0.67 / 0.51 / 0.46 / 0.45 |
| Table 5: 2006–2025, CORAL gain (bootstrap $p$) | vs Market / Risk parity / Equal weight | +0.16 (0.052) / +0.21 (0.006) / +0.22 (0.002) |
| Table 5: 2006–2025, extra return a year | vs Market / Risk parity / Equal weight | +3.0% / +4.0% / +4.2% (turnover 3.2×/yr) |
| Figure 1: 2006–2025, equal stake in 7 testbeds | Growth of \$1 (max drawdown) | \$11.91 (35%) vs \$6.32 (56%) Market, \$5.28 (54%) RP, \$5.07 (54%) EW |
| Section 6.1: 1996–2005 (trained through 1995) | CORAL vs Market / RP / EW Sharpe | 0.63 vs 0.36 (+0.28, $p=0.021$) / 0.43 (+0.20, $p=0.084$) / 0.41 (+0.23, $p=0.040$) |
| Table 6: 2006–2025 sequential additions | +Trend / +Premium (KNS) / +Attention | +0.06 ($p=0.57$) / +0.07 ($p=0.40$) / +0.04 ($p=0.33$) |
| Table 6: 1996–2005 sequential additions | +Trend / +Premium (KNS) / +Attention | +0.14 ($p=0.23$) / +0.11 ($p=0.12$) / +0.03 ($p=0.68$) |
| Table 6: removing one ingredient (2006–2025) | Trend / Premium / Attention / Committee / Chair | −0.07 (0.39) / −0.11 (0.060) / −0.04 (0.33) / −0.07 (0.19) / −0.03 (0.47) |
| Table 8: 2006–2025 interpretability | Network / Both heads off / Distilled 3-feature / KNS | 0.670 / 0.624 (−0.046, $p=0.004$) / 0.671 (+0.001, $p=0.95$) / 0.629 (−0.040, $p=0.33$) |
| Table 10: 2006–2025 leverage | CORAL long / short / gross / after vol-scale | 156% / 59% / 2.15× (max 3.00×) / 2.64× (borrows 98% of months) |
| Table 11: 2006–2025 leverage caps | Unconstrained / 150/50 / Long-only vs Market | 0.67 (+0.16, $p=0.052$) / 0.66 (+0.15, $p=0.012$) / 0.51 (+0.005, $p=0.006$) |
| Table 11: 1996–2005 leverage caps | Unconstrained / 150/50 / Long-only vs Market | 0.63 (+0.28, $p=0.021$) / 0.61 (+0.25, $p=0.029$) / 0.36 (−0.005, $p=0.27$) |

## Where the claims go beyond the evidence

**The attention ablation conflicts with the distilled formula.** Switching off both attention heads inside the trained network cuts Sharpe by 0.046 ($p = 0.004$), which the paper calls its cleanest evidence for the transformer. Yet replacing the five-network ensemble with a three-feature logistic formula that uses no attention earns 0.671 against 0.670 ($p = 0.95$). That formula (eq. 21) is $h_j = \sigma(-3.44 + 1.63\,\widetilde{\mathrm{trend}}_j + 0.56\,\log(\widetilde{\lambda_j/\bar{\lambda}}) - 0.50\,|\tilde{t}_j|)$. Zeroing attention inside weights trained with attention breaks internal calibration. It does not prove that cross-direction attention beats a simple formula.

**The transformer's gain over the fixed rule is not significant.** Across both periods, replacing KNS with the attention network adds +0.03 ($p = 0.68$) in 1996–2005 and +0.04 ($p = 0.33$) in 2006–2025. Three alternative architectures also failed to clear $p < 0.05$ against KNS (Section 6.2). Even CORAL's headline 2006–2025 gain over the market sits just above 5% ($p = 0.052$).

**Standalone KNS performance is never reported.** Table 6 adds KNS only on top of the trend agent. Its removal panel drops the trend agent from the full network, not from KNS. A reader cannot see what `Market + KNS` earns alone. In the 2006–2025 buildup, the trend agent adds +0.06 ($p = 0.57$), three-eighths of the +0.16 total. Figure 5 attributes +48 pp of the +111 pp cumulative extra return since 1996 to trend. Removing the committee costs −0.15 ($p = 0.034$) in 1996–2005.

**Untradable research portfolios and optimistic shorting costs.** Every testbed is a Kenneth French research portfolio, including small-cap cells (`ME1`). An investor cannot short those portfolios at T-bill + 0.5%/year or trade them at 10 bps one-way. The paper also scales every rule to equal weight's volatility. That averages 1.21× for CORAL (lifting gross exposure to 2.64×) and 1.10× for the market (borrowing in 79% of months). The authors deserve credit for stating in Section 6.3 that French portfolios are untradable and 0.5% is too low for small-stock shorts.

**Unreported design search and no multiple-testing correction.** The network weights fit chronologically before 1996 and 2006. Yet the paper cites Bailey and López de Prado (2014), White (2000), and Hansen (2005) without reporting a deflated Sharpe ratio or SPA test. Several clues point to iterative design with an unknown trial count. Those include codebase paths (`new_asset_allocation/v4`, `coral5/`, `variant="rone"`), 242 unused stored parameters (Table 3), and three extra tested architectures. Many fixed constants ($b=0.3$, $\beta=0.375$, tracking error $0.3$, partial adjustments 0.2/0.3/0.5, no-trade band $0.25/N$) add further degrees of freedom.

**The gains rely heavily on 2008 and on leverage.** Figure 1 shows that most of CORAL's wealth lead over the market occurred during the 2008 crash and its recovery. Without borrowing or shorting, CORAL collapses to the market. Its long-only Sharpe matches the market in 2006–2025 (0.51 vs 0.51) and in 1996–2005 (0.36 vs 0.36), with turnover of 0.6×.

**Code and weights are not public.** Appendix C prints key functions, which aids transparency. However, the authors link neither the full repository nor the 9,115 stored parameters for independent reproduction.

## Use in this repo

**CORAL does not fit `open_familyoffice/portfolio_weights.py`.** Our portfolio rules (`inverse_volatility`, `hrp`, `shrunk_min_variance`, and `shared_pool`) allocate a unit bankroll (`BUDGET = 1.0`) long-only across strategies. They never estimate mean returns and have no value-weighted market anchor. CORAL's gain vanishes long-only (+0.005 Sharpe in 2006–2025, −0.005 in 1996–2005). Porting its full committee or long-short tilts to `portfolio_weights.py` would add complexity for no expected gain under our unlevered constraint.

**Consistent with `optimal-versus-naive-diversification.md` and `hierarchical-risk-parity.md`.** Like DeMiguel, Garlappi, and Uppal (2009), the paper benchmarks against 1/N and explains why unconstrained sample tangency fails. Noise alone adds $N/T$ to squared Sharpe, or 2.2 annualized for $N=25$ and $T=60$. Our long-only strategy pool avoids mean estimates altogether via HRP and shrunk minimum variance. CORAL restores mean estimation only by shrinking small eigenvalues via KNS ridge regression and allowing 150/50 leverage.

**Reuses concepts already reviewed in the repo.** CORAL's anchor-plus-tilt framing parallels `black-litterman.md`. Its daily correlation cleaning uses the Marčenko–Pastur edge already implemented as `noise_edge` in `open_familyoffice/evaluation/stats/independence.py` (`marcenko-pastur-denoising.md`). Its training and comparison scaling uses Moreira and Muir (2017) volatility management (`volatility-managed-portfolios.md`).

**Supports 12-month factor momentum in #3640.** The paper's most useful empirical finding is that an end-to-end network rediscovered factor momentum. The dominant predictor of next-month direction premia is the trailing 12-month direction return (+1.63 in eq. 21). Meanwhile, the 60-month $t$-statistic enters negatively (−0.50) because stale five-year averages lag turning premia. This reinforces #3640's 12-month factor-timing rule.

**What to test next (#4408).** The repo does not need a 7,895-parameter transformer to test the paper's mechanism. The fixed KNS rule (eq. 11) and the distilled three-feature rule (eq. 21) capture the entire premium sleeve's performance in one line each. #4408 tests both non-neural rules on tradable US sector ETFs under our harness and cost model. It covers long-only and 150/50 sizing, both standalone and paired with a trend sleeve, answering the tradability test the authors leave open.

**For the maintainer.** None. The paper suggests no change to the evaluation protocol or decision rule.
