# Risk-Adjusting the Returns to Private Debt Funds

**Citation.** Isil Erel (Ohio State University), Thomas Flanagan (Ohio State University), and Michael S. Weisbach (Ohio State University). "Risk-Adjusting the Returns to Private Debt Funds." National Bureau of Economic Research Working Paper 32278, March 2024. <https://www.nber.org/papers/w32278>.

**Status.** **used**: tests whether private debt delivers risk-adjusted alpha after fees and equity-factor risk, grounding the benchmark comparisons in `docs/tickers/ARCC.md` and `arcc-*` strategies.

**Read.** Read via web search summaries of the NBER Working Paper 32278 abstract and summary reports on 2026-12-29. We did not read the full PDF or online appendices verbatim.

**Summary.**

- **Claim:** Private debt funds earn positive gross-of-fee abnormal returns, but fees absorb the surplus. Net of fees, private debt delivers statistically insignificant alpha once benchmarks include both debt and equity risk factors.
- **Method:** The authors analyze cash flows of private debt funds from the Burgiss-MSCI database for vintages originated from 1992 to 2015. They build cash-flow-based replicating portfolios using debt benchmarks (Treasuries, corporate bonds, high-yield bonds) and equity factors (market, size, value). Those portfolios measure risk-adjusted abnormal returns gross and net of fees.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Sample vintages (Burgiss-MSCI) | Private debt funds originated 1992–2015 |
| Gross vs net return gap | Roughly 13.9% gross vs 8.6% net, absorbed by ~1.5% management and 15%–20% carry fees |
| Debt-only benchmark alpha | Positive abnormal return when evaluated against debt indices alone |
| Debt-plus-equity benchmark alpha | Net-of-fee alpha is statistically indistinguishable from zero |

**Where the claims go beyond the evidence.**

- **Pre-2016 vintage cutoff.** The main sample ends with 2015 vintages to allow full cash-flow realization. It excludes the post-2018 direct-lending expansion and the 2022–2026 high-SOFR regime.
- **Closed-end LPs vs public BDCs.** Burgiss tracks private closed-end LP funds. Public BDCs like `ARCC` trade daily at premiums or discounts to NAV with statutory leverage limits and equity volatility.
- **Model dependence of replicating portfolios.** Cash-flow replication depends on the chosen factor set and linear factor pricing. Illiquidity premia and covenant recovery value can also vary across credit cycles.
- **Summary-only reading.** Exact $t$-statistics, fund counts per sub-sample, and standard errors are not verified from verbatim tables here.

**Use in this repo.**

- **Benchmark discipline for `ARCC`.** The paper warns against comparing a BDC only to Treasuries or investment-grade bonds. Because private debt embeds equity-like downside risk, `ARCC` strategies must clear both equity (`SPY`) and credit (`HYG`, `BKLN`) comparisons.
- **Fee-drag context.** Externally managed BDCs charge base management fees plus incentive fees structurally similar to private-debt funds. Any persistent edge in `ARCC` must therefore come from cycle timing, cross-asset allocation, or relative-value rotation.
- **Motivates multi-asset pairings.** Pairing `ARCC` with duration (`TLT`, `IEF`), gold (`GLD`), or liquid credit (`HYG`, `BKLN`) tests whether systematic allocation can extract the floating-rate credit carry without absorbing the full equity-like crash.
