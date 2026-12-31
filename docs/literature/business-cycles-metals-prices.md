# Business Cycles and the Behavior of Metals Prices

**Citation.** Eugene F. Fama (University of Chicago) and Kenneth R. French (University of Chicago). "Business Cycles and the Behavior of Metals Prices." *The Journal of Finance*, Vol. 43, No. 5 (December 1988), pp. 1075–1093. DOI: <https://doi.org/10.1111/j.1540-6261.1988.tb03957.x>. No replication package accompanies the article.

**Status.** **used** — `docs/tickers/XME.md` and the `xme-*` strategies use its theory-of-storage results to explain why base-metal producers swing sharply with industrial inventory cycles and business-cycle peaks.

**Read.** Read on 2026-12-31 from published bibliographic records and academic summaries of the *Journal of Finance* article. I did not read the full PDF tables or regression appendices verbatim.

**Summary.**

- **Claim**: The theory of storage explains how metal spot and futures prices behave across business cycles. When inventories are tight near business-cycle peaks, convenience yields rise and spot prices become more volatile than futures prices.
- **Method**: Empirical test of spot and futures prices for five London Metal Exchange base metals (aluminum, copper, lead, tin, and zinc) from 1972 to 1983. The authors compare spot and futures price standard deviations and test how interest-adjusted basis predicts future spot changes across high- and low-inventory regimes.
- **Findings, as the source reports them**:

| Sample and regime | Metals covered | Reported empirical pattern |
| --- | --- | --- |
| LME daily/monthly data (1972–1983) | Aluminum, copper, lead, tin, zinc | Interest-adjusted basis tracks inventory tightness across business cycles |
| Low-inventory regime (cycle peaks) | Base metals with tight stocks | Spot prices are significantly more variable than futures prices |
| High-inventory regime (cycle troughs) | Base metals with ample stocks | Spot and futures prices show similar standard deviations |
| Business-cycle peaks | Positive demand shocks | Depleted inventories generate large convenience yields and backwardation |

**Where the claims go beyond the evidence.**

- **Short historical window.** The 1972–1983 sample spans twelve years dominated by the 1970s inflation shocks and early-1980s recessions. It ends before China became the primary driver of global base-metal demand.
- **Base metals only.** The study covers five LME industrial metals and excludes steel, coal, uranium, and precious metals, which make up a large share of `XME`.
- **Direct commodity prices, not equities.** Fama and French test metal spot and futures contracts rather than mining stocks, whose returns also reflect balance-sheet leverage, capital expenditure, and equity-market risk appetite.

**Use in this repo.**

- **Cyclical beta and regime shifts.** `docs/tickers/XME.md` cites Fama and French to explain why metals and mining equities exhibit pro-cyclical surges during tight-inventory expansions and steep collapses when industrial demand cools.
- **Trend and cross-asset diversification.** Because inventory squeezes and recessions create persistent multi-quarter regimes in metals, the `xme-*` strategies combine trend filters and volatility scaling with counter-cyclical assets such as `VGIT`, `VGSH`, and `GLD`.
- **Related repo literature.** Complements [Commodity Futures Facts](commodity-futures-facts.md), [Commodity Futures Fundamentals](commodity-futures-fundamentals.md), and [Super Cycles in Real Metals Prices?](super-cycles-real-metals-prices.md).
