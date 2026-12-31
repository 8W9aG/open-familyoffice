# Evaluating Natural Resource Investments

**Citation.** Michael J. Brennan (University of British Columbia) and Eduardo S. Schwartz (University of British Columbia). "Evaluating Natural Resource Investments." *The Journal of Business*, Vol. 58, No. 2 (April 1985), pp. 135–157. DOI: <https://doi.org/10.1086/296288>. No code or data appendix applies because this is a theoretical valuation paper with a numerical copper-mine example.

**Status.** **used** — `docs/tickers/XME.md` and the `xme-*` strategies use its real-options framework to explain why mining equities have convex commodity exposure, high volatility, and deep cyclical drawdowns.

**Read.** Read on 2026-12-31 from published bibliographic records and academic summaries of the *Journal of Business* article. I did not read the full PDF derivations or boundary-condition proofs verbatim.

**Summary.**

- **Claim**: Standard discounted cash flow undervalues natural resource projects because it ignores managerial flexibility. Contingent-claim valuation captures the options to open, temporarily close, reopen, and abandon a mine as commodity prices move.
- **Method**: Continuous-time stochastic optimal control applied to a depletable copper mine whose spot price follows geometric Brownian motion. The authors derive partial differential equations for an open mine and a closed mine, subject to fixed switching costs and maintenance fees. They compare real-option values against static discounted cash flow.
- **Findings, as the source reports them**:

| Model setting | Parameter or trigger | Numerical result |
| --- | --- | --- |
| Baseline copper mine | Average production cost | \$0.50 per pound with a 15-year reserve profile |
| Switching hysteresis | Cost to open or close | \$200,000 switching cost creates a wide inaction band |
| Optimal opening trigger | Closed mine activation | Opens only when copper rises near \$0.76 per pound |
| Optimal closing trigger | Open mine mothballing | Closes only when copper falls near \$0.44 per pound |
| Abandonment threshold | Permanent shutdown | Abandons the mine when copper falls below \$0.20 per pound |

**Where the claims go beyond the evidence.**

- **Stylized single-mine model.** The numerical illustration assumes one homogeneous copper deposit, constant operating costs, and a single stochastic output price without energy or labor cost shocks.
- **Geometric Brownian motion price process.** Real industrial metal prices exhibit mean reversion and inventory-driven spikes rather than pure geometric Brownian motion with constant volatility.
- **No empirical equity test.** The paper derives theoretical mine values and optimal operating policies rather than testing realized stock returns across listed mining firms.

**Use in this repo.**

- **Why miners behave like leveraged options.** `docs/tickers/XME.md` uses Brennan and Schwartz's real-options model to explain `XME`'s equity-like upside convexity during metal rallies. It also explains `XME`'s deep multi-year drawdowns during price slumps. Fixed operating costs and switching hysteresis make mining cash flows far more volatile than spot metals.
- **Portfolio sizing over static exposure.** Real-option convexity amplifies volatility and left-tail risk. The `xme-*` strategies therefore use inverse-volatility sizing and trend filters. They pair `XME` with uncorrelated assets such as `GLD` and `VGIT` rather than buy-and-hold exposure.
- **Related repo literature.** Complements [Gold Mining Stock Price Exposure](gold-mining-stock-price-exposure.md), which estimates gold-price betas across 48 North American gold miners. It also pairs with [Business Cycles and the Behavior of Metals Prices](business-cycles-metals-prices.md) on inventory cycles.
