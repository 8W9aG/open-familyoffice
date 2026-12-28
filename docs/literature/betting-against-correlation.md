# Betting Against Correlation: Testing Theories of the Low-Risk Effect

**Citation.** Clifford Asness (AQR), Andrea Frazzini (AQR), Niels Joachim Gormsen (Chicago Booth), and Lasse Heje Pedersen (CBS, NYU Stern, AQR). "Betting Against Correlation: Testing Theories of the Low-Risk Effect." *Journal of Financial Economics*, Vol. 135, No. 3 (March 2020), pp. 629–652. DOI: <https://doi.org/10.1016/j.jfineco.2019.07.003>. Three authors work at AQR Capital Management.

**Status.** **used** — `docs/tickers/SPHD.md` and the `sphd-*` strategy family use this decomposition to distinguish total-volatility screening from systematic correlation risk.

**Read.** Read via web search summaries of the *Journal of Financial Economics* abstract and CBS/AQR working paper summaries on 2026-12-28. The full PDF, tables, and online appendix were not read verbatim.

**Summary.**

- **Claim:** Both leverage constraints and behavioral lottery demand independently drive the low-risk anomaly, operating through separate components of market beta.
- **Method:** Decomposes CAPM beta into correlation with the market and volatility ratio ($\beta_i = \rho_{i,m} \sigma_i / \sigma_m$). Constructs a Betting Against Correlation (`BAC`) factor neutralizing volatility to test leverage constraints. Also builds a Scaled MAX (`SMAX`) factor isolating lottery-like daily returns across U.S. and global equities.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Betting Against Correlation (`BAC`) factor | Earns significant positive risk-adjusted returns in U.S. and international equities. Links empirically to margin debt and funding constraints. |
| Scaled MAX (`SMAX`) lottery factor | Earns independent positive risk-adjusted returns. Links empirically to investor sentiment and lottery-demand proxies. |
| Joint test of theories | Neither channel crowds out the other. Systematic leverage constraints and behavioral skewness demand coexist. |

*Note: We did not read the exact annualized alpha and Sharpe ratio numbers from the paper's tables verbatim, so we omit them.*

**Where the claims go beyond the evidence.**

- **Practitioner affiliation.** Three authors are principals or researchers at AQR Capital Management, a major commercial provider of defensive and low-beta equity strategies.
- **Long-short leverage assumption.** Like `BAB` (`docs/literature/betting-against-beta.md`), `BAC` requires leveraging low-correlation stocks and shorting high-correlation stocks, which incurs margin interest, borrow fees, and crash-time funding risk.
- **Long-only total-volatility ETFs mix both channels.** A long-only fund that sorts on trailing 252-day total volatility (such as `SPHD`) blends correlation and idiosyncratic volatility without separating them or applying leverage.

**Use in this repo.**

- **Interpreting `SPHD`'s volatility screen.** `SPHD` ranks its 75 high-yield stocks by trailing 252-day total daily return volatility rather than correlation or beta. Under Asness et al. (2020), this filter avoids high-volatility distressed dividend traps while retaining moderate market correlation during systemic equity sell-offs.
- **Why standalone low-volatility ETFs still crash.** Because `SPHD` holds long-only U.S. equities with positive market correlation, systemic shocks (such as March 2020) still produce deep drawdowns. Our `sphd-*` strategies therefore test explicit crisis-regime exits (`VIXCLS`, trailing realized volatility scaling) and low-correlation diversifiers (`GLD`, `TLT`).
- **Extends repo literature.** Pairs directly with `docs/literature/betting-against-beta.md` and `docs/literature/betting-against-betting-against-beta.md`.
