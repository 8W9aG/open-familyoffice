# The Impact of Product Recalls on the Wealth of Sellers

**Citation.** Gregg Jarrell and Sam Peltzman (University of Chicago), *"The Impact of Product Recalls on the Wealth of Sellers,"* *Journal of Political Economy*, Vol. 93, No. 3 (June 1985), pp. 512–536. DOI: `10.1086/261313`.

**Status.** **used**: motivates the product-liability and safety-shock analysis in `docs/tickers/JNJ.md` and the volatility-gated drawdown rules in `jnj-vix-defensive-vol-target` and `jnj-recall-shock-reversion`.

**Read.** Read on 2026-12-24 via bibliographic summaries and published abstracts of Jarrell and Peltzman (1985) and the Dowdell, Govindaraj and Jain (1992) Tylenol follow-up. Full JSTOR PDF tables and appendices were not inspected verbatim.

## Summary

- **Claim:** Capital markets impose large wealth losses on firms that announce drug or auto product recalls. Those equity losses exceed the direct cost of the recall itself.
- **Method:** Event-study methodology measuring abnormal equity returns around FDA drug recalls and NHTSA auto recalls. The study compares total market-capitalisation losses against estimated direct recall, replacement and legal expenses, and tests spillover returns on industry rivals.
- **Findings, as the source reports them:**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Direct vs. market-value loss | FDA drug and auto recalls | Equity loss substantially exceeds direct recall cost |
| Mechanism | Brand-name capital | Market penalises impaired brand reputation and lost future demand |
| Rival spillovers | Same-industry competitors | Recalls trigger complex spillover effects and tighter industry rules |
| Tylenol extension (Dowdell et al., 1992) | 1982 Johnson & Johnson cyanide crisis | Roughly 29% market-value loss (~$2.3B at the time) |

## Where the claims go beyond the evidence

- **Historical sample:** The recall sample ends before modern social media, mass-tort multidistrict litigation and social-inflation verdicts. Modern liability tails unfold over years rather than a single recall window.
- **Direct-cost measurement:** Direct recall expenses are hard to estimate cleanly at the announcement date. Unreported legal exposure can blur the line between direct cost and reputational penalty.
- **No trading rule:** The paper measures event-window losses and does not test a post-shock mean-reversion or momentum strategy after costs.

## Use in this repo

- **Matches JNJ's historical left tail:** `JNJ`'s worst idiosyncratic sessions in `yahoo-finance` are product-safety and litigation shocks. Examples include the 1982 Tylenol recall, the 2000-03-24 Propulsid withdrawal (`-9.69%`), and the 2002-07-19 FDA Eprex probe (`-15.85%`). Later shocks include the 2018-12-14 Reuters talc report (`-10.04%`) and the 2026-10-13 Q3 talc charge (`-5.73%`).
- **Testable implication:** Short-horizon post-shock bounces can fail when litigation risk drags on for years. `jnj-recall-shock-reversion` tests whether buying short-term `JNJ` dips in an uptrend earns net risk-adjusted returns, while `jnj-vix-defensive-vol-target` tests volatility gating.
- **Data gap:** Our store lacks a structured FDA recall, Class I MedTech safety notice or MDL docket feed. Adding FDA enforcement feeds would allow direct event-window tests.
