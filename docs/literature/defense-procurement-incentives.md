# Economic Incentives and the Defense Procurement Process

**Citation.** William P. Rogerson (Northwestern University), "Economic Incentives and the Defense Procurement Process," *Journal of Economic Perspectives*, Vol. 8, No. 4, Fall 1994, pp. 65–90. Published at <https://doi.org/10.1257/jep.8.4.65>.

**Status.** **used**. The paper explains why defense contractors accept tight development margins to capture long-duration production and aftermarket spares rents. It informs [RTX.md](../tickers/RTX.md) and the `rtx-*` strategy suite.

**Read.** Read on 2026-12-28 via web search summaries of the AEA publication record and abstract. I did not read the full PDF or inspect original tables verbatim. Quantitative citations below cover only structural claims verified in the published summary.

**Summary.**

- **Claim**: Layered principal-agent problems between Congress, the Pentagon, and prime contractors govern defense acquisition. Contract design trades off cost control against asymmetric information and long-horizon R&D incentives.
- **Method**: Institutional economic analysis combining principal-agent theory, mechanism design, and U.S. Department of Defense acquisition case evidence across development, production, and spares contracts.
- **Findings, as the source reports them**:

| Mechanism | Institutional feature | Economic implication |
| --- | --- | --- |
| Contract form | Cost-plus vs. fixed-price contracts | Fixed-price shifts cost-overrun risk to contractor equity. Cost-plus shifts risk to the buyer |
| Development vs. production | Competitive R&D followed by sole-source production | Contractors bid aggressively on development to win multi-decade production prizes |
| Bureaucratic incentives | Services, OSD, and Congress hold split authority | Oversight and budget cycles create predictable procurement waves and program inertia |

**Where the claims go beyond the evidence.**

- **Conceptual survey, not an asset-pricing test.** Rogerson models acquisition incentives and policy reform rather than equity returns. Translating contract-mix shifts into tradable equity signals requires empirical validation.
- **Pre-consolidation industry structure.** Published in 1994 during post-Cold War defense consolidation, the paper predates hybrid primes like RTX. Modern primes pair commercial jet engines with defense missiles.
- **No out-of-sample return metrics.** The article reports no factor regressions, Sharpe ratios, or portfolio backtests.

**Use in this repo.**

- **Context for hybrid defense primes.** [RTX.md](../tickers/RTX.md) notes that RTX combines Raytheon defense procurement with Pratt & Whitney and Collins commercial aerospace. Fixed-price development risk and multi-decade aftermarket spares cash flows explain why RTX's earnings profile blends defense backlog stability with manufacturing execution risk.
- **Complement to existing defense reviews.** [government-spending-political-cycles.md](government-spending-political-cycles.md) and [identifying-government-spending-shocks.md](identifying-government-spending-shocks.md) measure macro defense spending shocks. Rogerson supplies the microeconomic contract mechanism behind prime-contractor margins.
- **No direct rule change.** Our store lacks contract-level fixed-price versus cost-plus splits for `RTX`. We test the price-level consequences through regime, peer-rotation, and trend strategies rather than contract-mix factors.
