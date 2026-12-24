# ETF Activity and Informational Efficiency of Underlying Securities

**Citation.** Lawrence Glosten (Columbia Business School), Suresh Nallareddy (Duke University), and Yuan Zou (Harvard Business School). "ETF Activity and Informational Efficiency of Underlying Securities." *Management Science*, Vol. 67, No. 1, January 2021, pp. 22–47. DOI: `https://doi.org/10.1287/mnsc.2019.3427`. The journal page links no public code archive.

**Status.** **used** — Shows that ETF trading speeds up the pricing of systematic earnings information and reduces post-earnings drift, especially for smaller constituents. It motivates `docs/tickers/SMH.md`, `smh-equipment-capex-lead`, and `smh-megacap-breadth-filter`.

**Read.** Read on 2026-12-25 through published journal abstract, working-paper summary, and citation records. The sample window, core mechanism, and qualitative findings come from indexed academic summaries. Full regression tables and appendices were not read verbatim.

## Summary

- **Claim.** Increased exchange-traded fund (ETF) trading improves short-run informational efficiency for underlying stocks with weak information environments. It helps prices absorb systematic earnings news faster and reduces post-earnings announcement drift.
- **Method.** The authors analyze a cross-section of U.S. equities from January 2004 to December 2013. They link stock-level ETF trading activity and active share lending to earnings-response speed, return comovement, and post-earnings announcement drift.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Sample period | U.S. equities cross-section | January 2004 to December 2013 |
| Efficiency gain | Weak information-environment stocks | Faster incorporation of systematic earnings news |
| Strong-coverage stocks | Large, heavily covered equities | No significant gain in short-run efficiency |
| Earnings drift | Post-earnings announcement window | Attenuated drift as systematic news prices in |
| Lending channel | Active share lending | Higher ETF activity increases lending supply |

## Where the claims go beyond the evidence

- **Large-cap concentration in `SMH`.** The efficiency gain is strongest in smaller stocks with weak analyst coverage. `SMH`'s top holdings (`NVDA`, `AVGO`, `ASML`, `AMD`) already have dense institutional coverage.
- **Sample period ends in 2013.** The dataset predates the post-2020 rise of single-stock leveraged ETFs, zero-commission retail flow, and 0DTE options.
- **Comovement ambiguity.** Faster incorporation of systematic news raises return synchronicity, which is hard to separate from non-fundamental arbitrage noise in daily price data alone.

## Use in this repo

- **Balances the ETF microstructure view.** Alongside `etf-dark-side-information` and `etf-volatility-arbitrage`, this paper shows why `SMH` transmits sector-wide earnings news rapidly across chipmakers and equipment suppliers.
- **Motivates constituent-confirmation rules.** `smh-equipment-capex-lead` and `smh-megacap-breadth-filter` test whether constituent trend confirmation (`AMAT`, `LRCX`, `NVDA`, `AVGO`) improves `SMH` timing over unfiltered buy-and-hold.
- **Explains tight 2026 correlations.** In `docs/tickers/SMH.md`, `SMH` shows 2026 daily correlations above 0.83 with `LRCX`, `AMAT`, `ASML`, `MU`, and `AMD`, reflecting rapid systematic repricing across the chip chain.
