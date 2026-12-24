# Execution Realism and Reproducibility in LLM-Based Trading Systems

**Citation.** Junyi Yao, Zihao Zheng (Washington University in St. Louis) and Baichuan Li (Southern Methodist University). "Execution Realism and Reproducibility in LLM-Based Trading Systems: A Systematic Scoping Review and Evidence Audit." Preprint, [arXiv 2606.08285](https://arxiv.org/abs/2606.08285), v3, 7 October 2026 (v1 6 June 2026, v2 22 September 2026), cs.AI, cs.CE, q-fin.CP and q-fin.TR. No venue. The authors call v3 an internal draft from a post-rejection redesign. Mismatch: arXiv metadata lists a fourth author, Jiayu Long, who never appears anywhere in the 17-page PDF. The paper gives no repository URL for its accompanying review package. The authors report no external funding and no conflicts. Their AI statement says AI tools helped with organization, passage retrieval, drafting, code editing, tables and build checks, not final coding decisions.

**Status.** **Planned.** Follow-up #1001 states and enforces execution-timing semantics in `open_familyoffice/evaluation/harness.py` and `docs/soundness.md`. The paper's prompt-separation and artifact rules also bear on #800.

**Read.** Read on 2026-12-01 from the arXiv v3 PDF (17 pages, extracted to text) and the arXiv abstract HTML. A research subagent read the abstract, Sections 1 to 5, Tables 1 to 7, all backmatter statements and References [1] to [100] verbatim. I did not see Figure 1's visual diagram (only its caption), v1 or v2, or the unlinked external review package.

## Summary

**Claim.** Reported performance in LLM trading papers depends heavily on unstandardized execution and reproducibility assumptions. Readers can't compare or reproduce results across backtests, simulations and benchmarks without auditing those assumptions separately by study subgroup.

**Method.**

- **Protocol and search.** A PRISMA-ScR scoping review with a nested execution-reproducibility audit, not prospectively registered. The authors searched OpenAlex across eight query families for English papers from 1 January 2023 to 30 May 2026. They re-ran the search on 4 October 2026, capped at 100 relevance-ranked records per family, plus citation searching.
- **Screening and retrieval.** Deduplication by DOI and normalized title fed a three-step cascading title/abstract filter requiring both LLM/agent and trading terms in the title. Open-access fallback routes retrieved full texts. Regex scripts extracted candidate passages, while two blank blind author packets await completion before final coding.
- **Subgroups.** The audit keeps `Direct trading/simulation`, `Portfolio/alpha` and `Benchmark/decision` separate rather than pooling returns or building a composite score.
- **Seven audit fields.** Each study carries provisional machine-assisted codes `Y` (explicit, reconstructable), `P` (partial), `NR` (not recovered) or `N/A`. The seven fields cover `Split/PiT` (point-in-time controls and dated splits), `Held-out` (test separation from tuning and prompt work) and `Costs` (commissions, spreads, slippage and turnover). They also cover `Exec.` (same-close, next-open, next-close or delayed timing), `Univ.` (survivorship and inclusion rules), `Arch.` (architecture, descriptive only) and `Art.` (code, prompts, data identifiers and model versions).

**Findings, as the source reports them.**

| Setting | Metric | Value |
| --- | --- | --- |
| Search and deduplication (Table 1, p. 4) | query records, duplicates removed, unique screened | 796, 109 and 687 |
| Title/abstract screen (Table 1, p. 4) | excluded total (concept, title rule, triage) | 586 (308, 260 and 18) |
| Retrieval and full text (Table 1, p. 4) | sought, unretrieved, full texts assessed | 101, 42 (41.6%) and 59 |
| Provisional eligibility (Table 1, Sec. 4.1, pp. 4, 10) | eligible reports (formal venues vs preprints) | 53 (13 formal vs 40 preprints), 6 pending exclusion |
| Provisional `Y or P` across all 53 (Table 7, p. 11) | `Arch.`, `Split/PiT`, `Art.`, `Held-out` | 51, 43, 39 and 38 of 53 |
| Provisional `Y or P` across all 53 (Table 7, p. 11) | `Costs`, `Exec.`, `Univ.` | 36, 36 and 24 of 53 |
| Subgroup sizes (Table 7, p. 11) | Direct trading, Portfolio/alpha, Benchmark | 32, 15 and 6 |
| Explicit `Y` only, counted from Tables 4–6 (pp. 7–9) | `Arch.`, `Held-out`, `Split/PiT`, `Art.` | 43, 27, 26 and 24 of 53 |
| Explicit `Y` only, counted from Tables 4–6 (pp. 7–9) | `Exec.`, `Univ.`, `Costs` | 23, 12 and 9 of 53 |
| Final checked `Y/P/NR/N/A` totals (Abstract, p. 11) | status in v3 | intentionally withheld pending blind two-author review |

## Where the claims go beyond the evidence

**No author-checked results yet.** Even at v3, the paper calls itself an internal draft with blank review packets. Every matrix cell in Tables 4 to 6 comes from machine-assisted regex triage with no human consensus or inter-rater agreement.

**An unreconciled duplicate inflates the sample.** Table 4 (p. 7) enters Li et al.'s `CryptoTrade` (2024) twice: row 2 ([58], RePEc, without the title prefix, coded `Art.=P`) and row 14 ([7], arXiv:2407.09546, coded `Art.=Y`). That inflates the provisional sample from 52 to 53 and assigns conflicting artifact codes to the same paper.

**The paper misses its own reproducibility bar.** Despite auditing artifact availability and citing PRISMA-S, the PDF prints zero URLs to its accompanying review package. It omits exact query strings for all eight OpenAlex families and leaves codes `E5–E10` and `I1–I3` undefined. It also omits the standalone minimum reporting checklist promised in the introduction.

**Pooling `Y` and `P` hides sparse explicit reporting.** Table 7 reports `Costs` as 36 of 53 (`Y or P`), yet Tables 4 to 6 show only 9 of 53 explicit `Y` codes (17%). Likewise, `Univ.` has only 12 `Y` codes. All 371 provisional cells contain zero `N/A` codes despite the text stressing subgroup-dependent applicability.

**Large retrieval and search gaps.** OpenAlex alone, capped at 100 records per query, misses lower-ranked work. Requiring both LLM and trading terms in the title excluded 260 records, and open-access fallback routes failed to retrieve 42 of 101 sought reports (41.6%).

**No risk metrics, passive baselines or pretraining contamination.** The audit omits risk-return metrics (Sharpe, drawdown, Sortino), passive or random baselines (buy-and-hold, 1/N) and LLM pretraining contamination. A study could pass all seven audit fields while testing on pre-cutoff prices with no benchmark.

**Metadata and draft inconsistencies.** arXiv lists Jiayu Long as fourth author, yet the PDF lists only three authors. The Ethics statement (p. 11) claims the study uses publicly available market data even though v3 runs no market-data experiment.

**Credit.** The authors state their single-database, 100-record cap, title-filter, retrieval-gap and unverified-draft limits candidly. They withhold final counts instead of publishing raw machine tallies as final findings.

## Use in this repo

**Execution timing needs an explicit rule (#1001).** Table 2 warns that same-close fills overstate returns when signals read closing prices. In `open_familyoffice/evaluation/harness.py::simulate`, `policy(start, weights)` sees bars known at `start` and fills at `m.closes[ticker][start]`. Back-filled Yahoo daily bars carry a one-day delay (`fetchers.BACKFILL`), so strategies effectively trade next-close. Live-pulled bars or zero-delay datasets can expose `start`'s own close before filling at `start`. Follow-up #1001 documents and enforces execution-timing semantics in `docs/soundness.md` and `harness.py`.

**Most other audit fields already exist in the harness.** Point-in-time feeds (`feed.py`, `actions.py`, `oracle.py`), explicit costs (`costs.py`, `spreads.py`, `quotes.py`, `futures.py`, `fills.py`) and survivorship checks (`harness_checks.py`) cover four fields. Strategy plus context hashes (`backtests.py`, #988) cover artifact tracking. The repo goes further by enforcing passive benchmarks (`M7`), statistical testing (`verdict.py`) and a trial ledger (`trials.py`). It also enforces post-release LLM testing (`O10`, `real-time-versus-replay.md`, `ktd-fin.md`).

**Prompt separation and model snapshots bear on #800.** Table 3 treats prompt development as tuning that must stay outside the held-out window. It also asks authors to record prompts, data snapshots and exact model versions. For #800 (the narrative-to-numbers LLM strategy), every prompt edit counts as a trial in the ledger. Its strategy spec should pin the exact model version and prompt template.

**For the maintainer.** None. The review supports #800 and opens #1001 without changing `PROTOCOL_VERSION`.
