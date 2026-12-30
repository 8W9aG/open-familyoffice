# Defense procurement fraud, penalties, and contractor influence

**Citation.** Jonathan M. Karpoff (University of Washington), D. Scott Lee (Texas A&M University), and Valaria P. Vendrzyk (University of Richmond). "Defense Procurement Fraud, Penalties, and Contractor Influence." *Journal of Political Economy*, 107(4), 809–842, 1999. DOI: `10.1086/250080`.

**Status.** **used**. The study documents asymmetric equity penalties for top-tier defense contractors during procurement scandals, informing risk framing in `docs/tickers/NOC.md`.

**Read.** Read on 2026-12-30 from RePEc and publisher bibliographic records and secondary summaries. We did not read full JPE tables verbatim, so this page omits exact cumulative abnormal return percentages and subsample counts.

**Summary.**

- **Claim.** Announcements of military procurement fraud investigations, indictments, and suspensions trigger negative abnormal stock returns. The equity penalty is smaller for Top 100 Department of Defense contractors than for unranked firms.
- **Method.** The authors examine stock-price event windows around press reports of defense procurement fraud investigations, indictments, and suspensions. They compare abnormal returns and legal penalties between Top 100 DoD contractors and unranked firms. Regressions control for firm size and offense traits.
- **Findings, as the source reports them.**

| Finding | Setting | Reported result |
| :--- | :--- | :--- |
| Overall fraud announcements | U.S. defense procurement investigations and indictments | Significantly negative average abnormal stock returns |
| Top 100 contractor effect | Top 100 DoD contractors vs. unranked firms | Significantly less negative abnormal returns for Top 100 primes after controls |
| Implied mechanism | Government monopsony dependence | Switching costs and political influence insulate top primes from permanent debarment |

**Where the claims go beyond the evidence.**

- **Pre-2000 procurement regime.** The sample covers Cold War and 1990s enforcement actions before modern False Claims Act qui tam volumes and today's consolidated five-prime market.
- **Influence vs. switching costs.** Lower equity losses for top primes cannot easily separate political influence from the Pentagon's lack of alternative suppliers for complex weapons systems.
- **No trading rule tested.** The paper is a corporate-governance event study and does not test whether post-announcement drawdowns in prime contractors mean-revert.

**Use in this repo.**

- **Explains prime-contractor tail resilience.** Along with `docs/literature/defense-industry-market-value.md` (Capelle-Blancard & Couderc, 2008), this paper explains prime-contractor tail resilience. Top-tier primes like `NOC`, `LMT`, and `RTX` rarely face existential debarment risk after overruns or compliance disputes.
- **Risk management implication.** Event-driven headline drops remain real short-term drawdown risks for single-name defense equities, motivating cross-asset diversification (`GLD`, `VGIT`, `VGSH`) and regime-aware volatility targeting in `noc-*` strategies.
