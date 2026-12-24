# Brands Matter: An Empirical Demonstration of the Creation of Shareholder Value Through Branding

**Citation.** Thomas J. Madden (University of South Carolina), Frank Fehle (University of South Carolina), and Susan Fournier (Boston University). "Brands Matter: An Empirical Demonstration of the Creation of Shareholder Value Through Branding". *Journal of the Academy of Marketing Science* 34(2), Spring 2006, pp. 224–235. [doi.org/10.1177/0092070305283356](https://doi.org/10.1177/0092070305283356).

**Status.** **Used.** Motivates brand-franchise analysis and staples peer rotation in `docs/tickers/KO.md` and `ko-staples-momentum-rotation`.

**Read.** Read on 2026-12-24 from the published abstract, Harvard Business School working-paper summary, and Semantic Scholar overview. The full journal PDF sits behind a publisher gate, so monthly Fama-French alpha tables were not inspected verbatim.

## Summary

**Claim.** Companies with strong consumer brands earn higher stock returns with lower systematic risk than the broad equity market. Brand investment acts as both a return driver and a risk-reduction tool.

**Method.**

- **Brand portfolio.** Constructs a portfolio of publicly traded companies ranked in Interbrand's annual list of the world's most valuable brands.
- **Asset-pricing test.** Evaluates monthly portfolio excess returns against the Fama-French three-factor model over 1994 to 2001.
- **Risk controls.** Compares market beta, volatility, and abnormal returns against matched benchmarks controlling for firm size and market share.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Sample period | 1994 to 2001 | Publicly traded Interbrand global brand leaders |
| Return vs benchmark | Higher returns | Outperformed market benchmarks on a risk-adjusted basis |
| Systematic risk | Significantly lower beta | Strong brands cushioned downside market volatility |
| Controls | Held after size and share | Effect persisted after size and market-share controls |

## Where the claims go beyond the evidence

- **Short bull-market sample:** The 1994–2001 window coincides with a strong era for large-cap U.S. consumer brands. It excludes the 2008 financial crisis and 2022 inflation shock.
- **Factor overlap:** Later asset-pricing models show that profitability and low-beta factors absorb much of the abnormal return of mega-cap brand owners.
- **Survivorship in rankings:** Annual brand rankings select winners after they have already achieved global scale, so backward-looking brand lists carry selection bias.

## Use in this repo

- **Franchise risk profile:** Explains why `KO`'s asset-light concentrate brand model produces a 0.55 market beta alongside 12.51% annualized returns in `docs/tickers/KO.md`.
- **Consumer-staples rotation:** Motivates `ko-staples-momentum-rotation`, which rotates among six entrenched global consumer-brand franchises (`KO`, `PEP`, `PG`, `CL.N`, `WMT`, `MO`).
