# How Does the US Government Finance Fiscal Shocks?

**Citation.** Antje Berndt (Carnegie Mellon University), Hanno Lustig (UCLA and NBER), and Şevin Yeltekin (Carnegie Mellon University). "How Does the US Government Finance Fiscal Shocks?" *American Economic Journal: Macroeconomics*, Vol. 4, No. 1, pp. 69–104, January 2012. DOI: [10.1257/mac.4.1.69](https://doi.org/10.1257/mac.4.1.69).

**Status.** **used** — links defense-equity fiscal shocks to Treasury bond valuations and maturity structure in `docs/tickers/PPA.md` and `ppa-*` Treasury-paired strategies.

**Read.** Read bibliographic details, intertemporal budget decomposition, and headline financing shares via web search summaries on 2026-12-28. We did not inspect the full PDF or online appendix verbatim.

## Summary

- **Claim:** Adding defense-contractor stock returns sharpens fiscal-shock identification and shows that postwar US spending surprises rely mostly on future primary surpluses rather than bond-price write-downs.
- **Method:** Berndt, Lustig, and Yeltekin log-linearize the US federal intertemporal budget constraint. They decompose surprise defense-spending shocks into two financing channels: higher expected primary surpluses and lower market values of existing Treasury debt. They include defense-contractor excess stock returns in a postwar VAR to capture fiscal news before outlays arrive.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Primary-surplus financing share | Postwar US defense spending shocks | ~70% to 73% |
| Debt-valuation financing share | Reduction in market value of Treasury debt | ~9% |
| Identification gain | Adding defense stock returns to macro VAR | Sharper news timing |
| Maturity risk-sharing | Long-term vs short-term Treasury debt | Long-term debt absorbs more fiscal risk |

## Where the claims go beyond the evidence

- **Linearized budget approximation.** Log-linearizing the government budget constraint assumes stationary debt-to-output dynamics and stable discount-rate behavior.
- **Residual financing gap.** Primary surpluses and debt-valuation shifts together account for roughly four-fifths of the variance, leaving a non-trivial unexplained share.
- **Postwar US sample only.** The financing split reflects US reserve-currency borrowing capacity and may not transfer to other sovereigns.

## Use in this repo

- **Motivates pairing `PPA` with `TLT` and `VGSH`.** Defense spending shocks move long-duration Treasuries (`TLT`) differently from short-duration Treasuries (`VGSH`) because long bonds absorb fiscal-valuation risk.
- **Tests barbell vs rotation designs.** Pairing `PPA` with `TLT` or `VGSH` lets us test whether duration hedges defense-sector equity drawdowns without surrendering defense-spending upside.
- **Grounds `docs/tickers/PPA.md` Section 5.** Extends [Using Stock Returns to Identify Government Spending Shocks](defense-stock-fiscal-shocks.md) into the sovereign-bond channel.
