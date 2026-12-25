# Can a Search Hold Its Own Bar? In-Loop Deflation and Its Exploits

**Citation.** Eray Gençay (Independent Researcher, Stuttgart, Germany, ORCID 0000-0002-1510-5628). "Can a search hold its own bar? In-loop deflation and its exploits in autonomous strategy discovery." Preprint, [arXiv:2611.14539](https://arxiv.org/abs/2611.14539) (`v1`, `stat.AP`, also `cs.LG` and `q-fin.ST`), DOI [10.48550/arXiv.2611.14539](https://doi.org/10.48550/arXiv.2611.14539). No venue given. The arXiv submission history dates `v1` to 14 October 2026, which disagrees with the `2611` identifier prefix. The public Zenodo archive ([doi.org/10.5281/zenodo.21725589](https://doi.org/10.5281/zenodo.21725589)) releases the accounting layer, statistical instruments, and bit-exact replay auditor. It also releases the frozen configurations, audit records, deterministic generator, and all 53 recorded traces. The full discovery platform is available from the author on reasonable request. Total API spend was about USD 160 across OpenAI GPT-4.1 (about USD 69) and Anthropic Claude Sonnet 5 (about USD 88). The paper reports no external funding and no competing interests.

**Status.** **Planned.** Follow-up issue #1208 adds after-the-fact ledger dependence diagnostics (Kish effective size, eigenvalue effective rank, near-duplicate rate) and exact-duplicate filtering to multi-trial evaluations. Hardening the live deflated Sharpe bar with a variance floor or monotone high-water mark requires a maintainer decision and a `PROTOCOL_VERSION` bump.

**Read.** Read on 2026-12-01 from the verbatim arXiv HTML of `2611.14539v1` (`https://arxiv.org/html/2611.14539v1`, 262 KB) and the arXiv abstract metadata page. I read the abstract, Sections 1 to 9, Tables 1 to 5, and all 38 references in the author's own words. Figures 1 to 5 appeared as alt text and captions rather than rendered plots. I did not run the Zenodo archive code, though I independently verified Proposition 3.1's dilution math against `open_familyoffice.evaluation.stats.metrics.expected_max`.

## Summary

**Claim.** Moving the deflated Sharpe ratio (DSR) inside an autonomous LLM strategy-discovery loop turns the acceptance bar into an object the searcher can game. A naive in-loop bar admits variance dilution. Appending mediocre, near-duplicate trials shrinks ledger Sharpe dispersion faster than the trial-count penalty grows, pushing the bar down. A pre-registered variance floor and a monotone high-water-mark bar contain the exploit. Across 53 audited searches, the gated loop reports "no certifiable discovery" on 36 of 37 gate-active runs, while un-gated controls report a winner every time.

**Method.**

- **Ledger and live bar (Section 3.1, Eq. 1).** After $k$ refinement steps, the ledger holds $N_k$ design-window evaluations (baseline seed plans plus backtested candidates) with sample variance $\widehat{V}_k$ of annualised design Sharpe ratios. Each candidate enters the ledger at evaluation time. The live bar is Bailey and López de Prado's (2014) expected maximum with a pre-registered floor:

  $$B_k = \sqrt{\max(\widehat{V}_k,\, V_{\mathrm{floor}})}\, K(N_k), \qquad K(N) = (1 - \gamma)\,\Phi^{-1}\!\left(1 - \frac{1}{N}\right) + \gamma\,\Phi^{-1}\!\left(1 - \frac{1}{Ne}\right).$$

  Here $\Phi$ is the standard normal CDF and $\gamma$ is the Euler–Mascheroni constant. Setting $V_{\mathrm{floor}} = 0$ gives the plain bar. A candidate certifies provisionally when its score beats both the running best and $B_k$. Termination re-checks the incumbent against the final ledger, reporting "no certifiable discovery" (an honest empty) if it fails.
- **Variance dilution (Section 3.3, Proposition 3.1, Eq. 2).** Appending one trial equal to the ledger mean leaves the sum of squared deviations unchanged and scales sample variance by $(N - 1)/N$. Under $K(N) \approx \sqrt{2 \ln N}$, the first-order relative change in $\log B$ is

  $$\Delta \log B \approx -\frac{1}{2N}\left(1 - \frac{1}{\ln N}\right),$$

  which is negative for $N > e$. Because dispersion shrinks at rate $1/(2N)$ while $K(N)$ grows only at $1/(2N \ln N)$, near-mean filler lowers the plain bar.
- **Defences (Sections 3.3 and 3.6).** Exact duplicates fail a pre-evaluation filter. A pre-registered variance floor $V_{\mathrm{floor}} = 0.120$ (10th percentile of running $V_k$ for $k \ge 10$ across 8 prior-system ledgers) caps downward drift. A monotone high-water-mark bar $B^{\mathrm{hwm}}_k = \max_{j \le k} B_j$ prevents any fall. The live bar always uses nominal $N$, never a live effective count $N_{\mathrm{eff}}$. A duplicate flood raises mean pairwise correlation $\bar{\rho}$, which would lower $N_{\mathrm{eff}}$ and $\widehat{V}$ together. The auditor computes Kish size $N_{\mathrm{eff}} = N / (1 + (N - 1)\bar{\rho})$ and eigenvalue effective rank only after the fact.
- **Stopping rules and critic feedback (Sections 3.2, 3.4, and 3.5).** Three stopping rules compare a fixed 100-candidate budget, an evaporation rule, and an alpha-wealth adaptive budget. Evaporation stops once the bar stays at or above the running best for $m = 3$ consecutive evaluations. Alpha-wealth starts at $W_0 = 100$, charges toll $\varphi = 1$, and pays reward $\psi = 20$ per provisional certification, with no FDR guarantee claimed. Three feedback policies show the critic full raw metrics, deflated accounting (bar, excess, trials, wealth), or Ladder quantised steps ($\eta = 0.10$, Blum and Hardt 2015).
- **Protocol, models, and data (Sections 4 and 5).** Every policy is a pure function of recorded ledger state, verified by bit-exact replay audit and back-compatibility tests. Protocol parameters were frozen by commit before any run. Runs use GPT-4.1 (all cells, about USD 1.80 per 100-candidate run) and Claude Sonnet 5 (headline cells, about USD 6.80 per run). The primary universe holds 453 point-in-time US equities plus SPY (design 2017–2021, evaluation 2022–2025). A transfer universe holds 39 ETFs (design 2007–2016, evaluation 2017–2025), beside a post-freeze exploratory fundamentals cell.
- **Primary endpoint (Section 5.3).** Bar-independent annualised out-of-sample Sharpe ratio with a 1,000-resample stationary-bootstrap 95% confidence interval (mean block length near $n^{1/3}$, Politis and Romano 1994). For honest empties, the endpoint scores the fallback candidate that the run kept.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| All 53 audited runs (37 gate-active, 16 controls) | Runs whose OOS 95% Sharpe CI excludes zero | 0 of 53 (0.00 in every cell) |
| All 37 gate-active runs (E1, E2, E3, E5, exploratory) | Honest empties ("no certifiable discovery") | 36 of 37 (1 certified) |
| All 16 un-gated control runs (C, E5, exploratory) | Runs reporting a selected strategy | 16 of 16 |
| C control, US equities (n = 5 each) | Median OOS Sharpe [min, max], GPT-4.1 / Claude Sonnet 5 | -0.22 [-0.29, +0.59] / +0.38 [-0.08, +0.45] |
| E1 gate, US equities (n = 5 each) | Median OOS Sharpe [min, max], GPT-4.1 / Claude Sonnet 5 | -0.04 [-0.04, +0.58] / +0.01 [+0.01, +0.38] |
| Single certified run (E1 gate, GPT-4.1, strongest seed) | OOS Sharpe and 95% bootstrap CI | +0.58, [-0.29, +1.54] |
| E5 transfer universe, 39 ETFs, GPT-4.1 (n = 3 each) | Median OOS Sharpe, control / gate | -0.13 [-0.23, -0.05] / +0.05 [-0.15, +0.20] |
| Exploratory fundamentals, GPT-4.1 (n = 3 each) | Median OOS Sharpe, control / gate | +0.77 [+0.52, +0.77] / +0.77 [+0.01, +0.77] |
| E2 evaporation stopping (m = 3, GPT-4.1, n = 3) | Trials consumed and API spend vs fixed budget | 8 to 9 trials (about USD 0.10 vs USD 1.80) |
| E2 alpha-wealth stopping (W0=100, toll=1, reward=20) | Trials consumed across all 3 seeds | 103 trials (cap reached, wealth left at 20) |
| E3 near-duplicate rate (corr >= 0.95), GPT-4.1 (n = 3) | Deflated+plain / full+plain / deflated+HWM / ladder+plain | 0.69 / 0.65 / 0.64 / 0.64 |
| E3 near-duplicate rate, Claude Sonnet 5 (deflated+HWM, n = 3) | Median duplicate rate and distinct hypotheses | 0.44 and 40 (vs 0.64 and 23 on GPT-4.1) |
| E4 dilution stress test (30 near-mean trials at step 30, 12 streams) | Median bar drop: plain / floored / HWM | -0.178 / -0.054 / 0.000 (monotone in 12/12) |
| E4 self-funding check (12 streams, frozen wealth budget) | Post-flood certifications (plain / floored / HWM) | 4 / 1 / 1 (0 streams bought extra runway) |
| E4 evaporation check (12 streams x 3 bar modes) | Cells stopped before trial 30 injection | 36 of 36 |
| Dependence diagnostic (Section 6.5, ~100 nominal trials) | Kish effective size / eigenvalue effective rank | 10 to 32 / 6 to 8 streams |
| Nominal vs effective bar gap (Section 6.5) | Annualised Sharpe difference | 0.19 to 0.36 |
| Hyperparameter sensitivity (Table 5, deterministic replay) | Gate honest empties across p5 to p50 variance floor (0.12 to 0.19) | 36 of 37 at every floor |

## Where the claims go beyond the evidence

**No planted true edge leaves power unmeasured.** The suite tests null or near-null daily equity and ETF spaces with no synthetic planted-alpha arm. The author notes this explicitly in Section 8. Without a known positive edge, we cannot tell how often the variance floor and monotone high-water mark reject genuine strategies.

**Low statistical power on the four-year held-out window.** The OOS 95% bootstrap intervals have a median half-width of about 0.9 in annualised Sharpe. Failing to exclude zero on 2022–2025 rules out only very large true edges. The author properly frames this as absence of contradiction rather than proof of no edge.

**Small seed counts and convergent LLM sampling.** Most cells run 3 seeds and headline cells run 5, all at default temperature. Claude Sonnet 5 repeatedly selected identical strategies across seeds, shrinking seed spread. The E3 feedback sign flip (+0.04 excess duplication under plain bar vs 0.00 under HWM) runs on GPT-4.1 only. It shrinks to +0.00 at $\rho = 0.90$ and +0.01 at $\rho = 0.99$.

**Proposition 3.1 relies on a first-order asymptotic approximation.** Equation (2) replaces the exact two-term $K(N)$ with $\sqrt{2 \ln N}$ and treats a single trial placed exactly at the mean. As the author notes, exact constants shift slightly, though the negative sign holds across the relevant $N$ range.

**Single harness lineage and withheld discovery platform.** The Zenodo archive releases the accounting layer, replay auditor, and traces, while the full discovery platform remains "available on reasonable request". All runs share one daily-bar equity/ETF backtester and cost model.

**Minor reporting mismatches inside the preprint.** The arXiv comments list "19 pages, 5 figures, 3 tables" and Section 9 mentions "Tables 3 and 4". The paper actually contains 5 numbered tables (Tables 1 to 5). The submission date (14 October 2026) also sits one month before the `2611` arXiv identifier prefix.

**Credit.** The paper models pre-registration cleanly for a systems study. It freezes a commit boundary, pins cells with tests, replays every decision bit-for-bit, reports honest empties symmetrically, and scopes its limits clearly in Section 8.

## Use in this repo

**Our live DSR bar is directly vulnerable to variance dilution.** `open_familyoffice/evaluation/stats/metrics.py` (`expected_max`) implements Bailey and López de Prado's exact Eq. (1) with no variance floor ($V_{\mathrm{floor}} = 0$). Both `open_familyoffice/autoeval.py` (`trials_before`) and `open_familyoffice/evaluation/search.py` (`family`) feed raw `statistics.variance(ratios)` into `expected_max` with no high-water mark and no exact-duplicate return filter. On a 10-trial family with daily Sharpe variance `0.001022`, appending 30 zero-mean mediocre trials drops `metrics.expected_max` by `33.2%` (`0.0503` down to `0.0336`). One mean-valued trial drops `log(SR0)` by `-0.0229`, matching Proposition 3.1 (`-0.0283`).

**Nominal trial count in the live bar already matches our calibration.** `open_familyoffice/evaluation/stats/independence.py` and `papers/evaluator-calibration/README.md` already warn against passing `above_noise`, `clustered`, or `interpolated` effective counts into DSR, because doing so raised false candidates up to `78.7%` (versus `38.4%` with nominal $N$). Gençay Section 3.6 adds a second, adversarial reason: an in-loop effective count lets a near-duplicate flood push down both $N_{\mathrm{eff}}$ and $\widehat{V}$ together. We should keep nominal $N$ in `metrics.dsr` and report Kish $N_{\mathrm{eff}}$, eigenvalue effective rank, and near-duplicate rate only as after-the-fact diagnostics (follow-up issue #1208).

**Multi-trial family accounting needs both #877 and duplicate guards.** Today `scripts/backtest.py` evaluates against a local scratch store (#877), and `autoeval.py` keys ledger families by `unit.id` while `.claude/skills/choose-next-experiment/SKILL.md` puts each revision in a new strategy file. Once revisions share one ledger family (#877), variance dilution becomes live inside our autonomous experiment loop unless guarded. Follow-up issue #1208 adds exact-duplicate filtering on search grids, dependence diagnostics, and a bit-exact replay audit test for ledger DSR accounting.

**Making the qualitative discovery loop testable.** Gençay's LLM proposer and critic perform qualitative strategy refinement, and the paper illustrates how to make such qualitative judgment testable under our `literature-review` criteria:

- **Declarative specs with pre-registered theses.** Restricting proposals to checked declarative rules (matching our `registry/strategies/*.yaml` spec grammar) and committing the thesis before backtesting (`choose-next-experiment`) converts qualitative ideas into auditable trials.
- **Masked or forward-only evaluation for LLM proposers.** Because LLMs have pre-cutoff market knowledge, only post-release held-out windows or live hourly paper trading provide an uncontaminated test (matching `verdict.py::LEAKAGE` and `real-time-versus-replay.md`).
- **What stays untestable.** The critic's internal chain-of-thought rationale cannot be verified directly. Only the emitted spec, its near-duplicate correlation against prior trials, and its held-out or paper-trading record can be tested.

**Questions for the maintainer.** These would change the decision rule in `open_familyoffice/evaluation/verdict.py` (currently `PROTOCOL_VERSION = 5`) and therefore need a maintainer decision rather than an engineering issue:

1. Should `verdict.py` harden `expected_max` with a pre-registered per-period variance floor $V_{\mathrm{floor}}$ (calibrated from existing trial ledgers), a monotone high-water-mark bar, or both (bumping `PROTOCOL_VERSION` to 6)?
2. Should autonomous strategy revision draws (`choose-next-experiment`) record revisions under a shared parent ledger family and adopt state-based stopping (evaporation) or quantised feedback?
