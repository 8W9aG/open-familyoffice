# A Study of Low-Volatility Portfolio Construction Methods

**Citation.** Tzee-man Chow (Research Affiliates), Jason C. Hsu (Research Affiliates and UCLA Anderson), Li-lan Kuo (Research Affiliates), and Feifei Li (Research Affiliates). "A Study of Low-Volatility Portfolio Construction Methods." *The Journal of Portfolio Management* 40(4), Summer 2014, pp. 89–105. DOI: <https://doi.org/10.3905/jpm.2014.40.4.089>. No code or data archive accompanies the article. The authors work at an asset manager that designs smart-beta indexes.

**Status.** **used** — `docs/tickers/SPLV.md` and the `splv-*` strategy family use this study to evaluate inverse-volatility ranking, turnover, sector concentration, and interest-rate duration risk.

**Read.** Read on 2026-12-28 from the published abstract, ResearchGate metadata, and secondary institutional summaries of the 2012 working draft and 2014 journal version. The publisher gates the full journal PDF, so exact exhibit tables and t-statistics were not inspected verbatim.

## Summary

- **Claim.** Low-volatility equity portfolios deliver higher Sharpe ratios than cap-weighted market benchmarks, regardless of whether they use optimization or simple volatility ranking. Value, betting-against-beta, and interest-rate duration exposures explain most of that excess return.
- **Method.** The authors construct heuristic (inverse-volatility and inverse-beta ranked) and optimization-based (minimum-variance) low-risk portfolios across U.S., global developed, and emerging equity universes. They evaluate excess returns, volatility, Sharpe ratios, turnover, concentration, and factor regressions that add an equity duration factor alongside standard equity factors.
- **Findings, as the source reports them.**

| Setting | Result |
| --- | --- |
| Heuristic vs. optimized low-volatility portfolios | Both families outperform cap-weighted market benchmarks on a risk-adjusted basis across U.S. and global markets. |
| Factor attribution | Value, betting-against-beta, and interest-rate duration explain the bulk of excess returns across construction methods. |
| Implementation frictions | Naive low-volatility methods incur high turnover, liquidity strain, and concentrated sector or country bets. |
| Valuation sensitivity | Low-volatility tilts can become expensive after prolonged inflows, creating valuation risk at entry. |

*Note: Exact annualized return spreads, turnover percentages, and regression t-statistics sit behind the publisher gate, so we omit them here.*

## Where the claims go beyond the evidence

- **Gross backtests before real-world market impact.** Institutional backtests rarely capture full ETF reconstitution impact when tens of billions of dollars trade the same quarterly rebalance window.
- **Pre-ETF-crowding sample.** Most of the historical window predates the rapid growth of passive low-volatility ETFs such as `SPLV` and `USMV` after 2011.
- **Duration stability.** Equity duration changes over time as the low-volatility screen rotates between utilities, staples, REITs, financials, and health care.

## Use in this repo

- **Explains `SPLV` construction.** `SPLV` uses the exact heuristic method this paper studies: select the 100 lowest-volatility S&P 500 stocks and weight them by inverse trailing volatility without sector caps.
- **Motivates interest-rate and cross-asset tests.** Because Chow et al. identify duration as a core low-volatility driver, our `splv-*` suite tests rate-regime filters, bond-barbell pairings (`TLT`), and real-asset pairings (`GLD`).
- **Guides factor-model attribution.** Our backtest harness reports `FF5+Mom` alphas so we can verify whether any `SPLV` strategy adds net alpha beyond standard value, size, profitability, investment, and momentum factors.
