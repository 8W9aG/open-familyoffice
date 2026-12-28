# Market Segmentation and Cross-Predictability of Returns

**Citation.** Lior Menzly (University of Chicago) and Oguzhan Ozbas (University of Southern California), "Market Segmentation and Cross-Predictability of Returns," *Journal of Finance*, Vol. 65, No. 4, August 2010, pp. 1555–1580. Published at <https://doi.org/10.1111/j.1540-6261.2010.01585.x>.

**Status.** **used**. The paper shows that returns in linked supplier and customer industries predict each other when investors specialize by sector. It informs [RTX.md](../tickers/RTX.md) and the `rtx-*` cross-asset and peer-rotation strategies.

**Read.** Read on 2026-12-28 via web search summaries of the *Journal of Finance* record and empirical replication abstracts. I did not read the full PDF or inspect every robustness table verbatim. Only the headline sample and return figure reported in the summaries appear below.

**Summary.**

- **Claim**: Because investors specialize by sector, value-relevant news travels slowly between economically connected customer and supplier industries. Past returns of upstream and downstream industries therefore predict a sector's future returns.
- **Method**: U.S. equity sample from 1963 to 2005 mapped across supplier and customer industries using Bureau of Economic Analysis input-output tables. Portfolios sort industries on lagged returns of economically linked customer and supplier sectors and test attenuation across analyst coverage and institutional ownership.
- **Findings, as the source reports them**:

| Metric | Setting | Reported value |
| --- | --- | --- |
| Long-short supply-chain strategy | U.S. equities, 1963–2005 | 8.70% annualized abnormal return |
| Attenuation driver | Analyst coverage and institutional ownership | Cross-predictability declines sharply where informed capital is dense |

**Where the claims go beyond the evidence.**

- **Large-cap mega-primers have dense coverage.** The paper itself shows that cross-predictability weakens when analyst coverage and institutional ownership are high. A mega-cap S&P 100 prime like `RTX` sits at the top of institutional attention, where information diffusion is fastest.
- **Pre-2006 sample window.** The 1963–2005 sample predates modern algorithmic cross-asset trading and quantitative supply-chain funds that target customer-supplier lags.
- **Industry-level aggregation.** BEA input-output tables are coarse and updated infrequently, so industry-level links blur firm-specific exposure such as RTX's split between commercial engines and defense missiles.

**Use in this repo.**

- **Complement to firm-level links.** [economic-links-predictable-returns.md](economic-links-predictable-returns.md) documents firm-level customer-supplier momentum. Menzly and Ozbas generalize that mechanism to industry-level upstream and downstream flows.
- **Direct test on `RTX`.** RTX supplies commercial propulsion and avionics to OEMs (`BA`) and competes alongside defense primes (`LMT`, `GD`) and engine peer (`GE`). We test whether cross-sectional momentum and relative-strength rotation across `RTX` and its aerospace-defense ecosystem survive costs and multiple-testing gates.
- **No dataset change.** The repo does not store BEA input-output matrices. We test the economic link through registered peer and sector ETFs (`LMT`, `GD`, `BA`, `GE`, `XLI`, `SPY`).
