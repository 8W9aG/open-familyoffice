# Collapse of Silicon Valley Bank and USDC Depegging

**Citation.** Papa Ousseynou Diop, Julien Chevallier, and Bilel Sanhaji (Economics Department, Université Paris 8). "Collapse of Silicon Valley Bank and USDC Depegging: A Machine Learning Experiment". *FinTech* 3(4), 569–590, December 2024. [doi.org/10.3390/fintech3040030](https://doi.org/10.3390/fintech3040030). This is an open-access MDPI article. No standalone code repository link appears in the indexed metadata.

**Status.** **used**. The study analyzes Circle's March 2023 Silicon Valley Bank reserve shock and the resulting `USDC` depeg across crypto markets. Its findings anchor the banking-counterparty and tail-risk analysis in `docs/tickers/CRCL.md`.

**Read.** Read on 1 January 2027 via web search of the MDPI open-access abstract, RePEc listing, and ResearchGate publication record. Full feature-importance tables and confusion matrices were not read verbatim. Numbers below come only from the published abstract and verified summaries.

**Summary.**

- **Claim.** Circle's \$3.3 billion Silicon Valley Bank exposure triggered acute `USDC` depegging and contagion into `DAI`, `FRAX`, and `USDD`. The shock exposed fiat-backed stablecoin banking-rail fragility.
- **Method.** Daily market data from October 2022 to November 2023 across major stablecoins (`USDC`, `USDT`, `DAI`, `FRAX`, `USDD`) and Bitcoin. The authors apply machine learning classifiers and regressors—including random forests and gradient boosting—to model contagion and depeg dynamics around the 11 March 2023 SVB failure.
- **Findings, as the source reports them.**

| Measure | Setting | Reported value |
| :--- | :--- | ---: |
| Circle reserve exposure at SVB | March 2023 bank failure | \$3.3 billion |
| Sample window | Daily stablecoin and BTC data | Oct 2022 – Nov 2023 |
| Contagion transmission | `USDC` to `DAI`, `FRAX`, `USDD` | Immediate cross-token spillover |
| Flight-to-safety rotation | Outflow from `USDC` during depeg | Rotation into `USDT` and fiat |

**Where the claims go beyond the evidence.**

- **Single crisis event.** One weekend bank failure dominates the depeg regime in a 14-month daily sample. Tree-based machine learning models trained on one shock risk overfitting idiosyncratic event features.
- **Post-crisis reserve overhaul.** After March 2023, Circle moved most `USDC` reserves into the BlackRock Circle Reserve Fund (`USDXX`) and systemically important banks. This changed counterparty risk before the 2025 IPO.
- **No trading-cost or equity test.** The study models token-level contagion rather than tradable equity returns or out-of-sample risk-adjusted portfolio strategies.
- **Full metrics unread.** Exact out-of-sample RMSE, accuracy, and SHAP feature-importance rankings were not verified from the full PDF.

**Use in this repo.**

- **Documents `CRCL`'s tail-risk channel.** Even when `USDC` maintains its peg, `CRCL` equity prices residual banking-rail, regulatory, and reserve-custody risk during financial-stress episodes.
- **Supports crisis-filter and hard-asset hedges.** Pairing `CRCL` with gold (`GLD`), short Treasuries (`VGSH`), or volatility gates (`VIX`) tests whether defensive sleeves protect capital during banking or crypto shocks.
- **No ML contagion model imported.** We do not fit random-forest contagion classifiers on daily `CRCL` bars because the post-IPO sample has only 396 trading days.
