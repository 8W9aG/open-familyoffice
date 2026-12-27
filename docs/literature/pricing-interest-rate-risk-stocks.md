# The Pricing of Interest-Rate Risk: Evidence from the Stock Market

**Citation.** Richard J. Sweeney (Claremont McKenna College) and Arthur D. Warga (University of Michigan). "The Pricing of Interest-Rate Risk: Evidence from the Stock Market." *The Journal of Finance*, 41(2), 393–410, June 1986. DOI: `10.1111/j.1540-6261.1986.tb05044.x`.

**Status.** **used** — motivates `docs/tickers/VZ.md` by documenting priced interest-rate risk in capital-intensive, regulated utility and telecommunications equities.

**Read.** Read via journal abstract and academic summaries on 2026-12-27. We did not read the full PDF or inspect Tables I through V verbatim, so this page reports only verified metadata and headline findings.

## Summary

- **Claim.** Investors demand an ex ante risk premium for bearing unanticipated interest-rate risk in equities. Sensitivity to long-term government bond yields concentrates heavily in regulated, capital-intensive industries such as electric utilities.
- **Method.** The authors estimate a two-factor Arbitrage Pricing Theory model on monthly CRSP stock returns from 1960 through 1979. The two factors are the broad stock market return and unanticipated changes in long-term government bond yields. They apply Full Information Maximum Likelihood estimation across firm groups with cross-equation nonlinear constraints.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Sample period | Monthly CRSP equity returns, 1960–1979 |
| Model specification | Two-factor APT (market return plus unanticipated long-term bond yield changes) |
| Sector concentration | Rate-sensitive equities cluster heavily in regulated electric utilities |
| Factor pricing | Unanticipated interest-rate risk carries a statistically significant risk premium |
| Economic mechanism | Regulatory lags delay rate relief when financing costs rise |

## Where the claims go beyond the evidence

- **Historical inflation era.** The 1960–1979 sample covers rising inflation and regulated monopoly utilities. Modern wireless carriers face competitive pricing rather than formal utility rate boards.
- **Two-factor omission.** A two-factor market-and-yield model omits modern size, value, profitability, and credit-spread factors that correlate with bond yields.
- **Sub-period instability.** Risk-premium estimates vary across firm blocks and sub-periods, leaving open whether the premium persists out of sample.

## Use in this repo

- **Frames `VZ`'s macro exposure.** Verizon carries utility-like fixed-network capital intensity and large debt balances. Its equity returns respond directly to shifts in long-term Treasury yields.
- **Connects to existing literature.** Complements `docs/literature/bond-like-stocks.md`, `docs/literature/reaching-for-dividends.md`, and `docs/literature/operating-leverage-returns.md`.
- **Motivates rate and credit conditioning.** Conditioning `VZ` exposure on `fred.DGS10` trends or credit spreads (`fred.BAMLH0A0HYM2`) tests whether avoiding rate-shock regimes improves risk-adjusted returns.
