# Dividend Changes and Future Profitability

**Citation.** Doron Nissim (Columbia Business School) and Amir Ziv (Columbia Business School). "Dividend Changes and Future Profitability." *The Journal of Finance*, 56(6), 2111–2133, December 2001. DOI: `10.1111/0022-1082.00400`.

**Status.** **used** — motivates `docs/tickers/VIG.md` and `VIG` strategies by testing whether corporate dividend increases predict future earnings growth and profitability.

**Read.** Read via journal abstract and empirical summaries on 2026-12-27. We did not read the full PDF or inspect every regression table verbatim, so this page reports only verified metadata and headline qualitative results.

## Summary

- **Claim.** Dividend changes convey incremental information about future profitability once regressions control for the non-linear mean reversion in earnings. Specifically, dividend increases predict higher future earnings in the next two years.
- **Method.** The authors combine CRSP stock data and Compustat accounting records from 1963 through 1998. The sample covers non-financial, non-utility firms with at least two consecutive years of quarterly cash dividends. They exclude initiations and omissions to focus on ongoing regular payout changes. They regress future earnings changes and abnormal earnings on annual dividend changes while controlling for current profitability, past earnings, accruals, and market returns.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Sample span | U.S. non-financial, non-utility dividend payers over 1963–1998 |
| Dividend increases | Positively and significantly related to earnings changes in the next two years |
| Incremental power | Predictive signal persists after controlling for past earnings, accruals, and market data |
| Dividend decreases | No symmetric negative linear relation with future earnings in baseline regressions |

## Where the claims go beyond the evidence

- **Functional-form sensitivity.** Later studies showed that earnings predictability depends on how regressions model mean reversion in return on equity. Alternative non-linear controls weaken the link.
- **No trading-cost backtest.** The paper tests accounting profitability rather than net-of-cost equity portfolio returns.
- **Pre-2000 sample.** The dataset ends in 1998, before mega-cap technology firms and ETF dividend-growth indexing reshaped U.S. payouts.

## Use in this repo

- **Tests the premise behind `VIG`.** `VIG` holds firms with ten straight years of rising dividends and excludes the highest-yielding quartile. Nissim and Ziv explain why ongoing dividend increases can proxy for quality and profitability without explicit accounting screens.
- **Connects to existing literature.** Complements `docs/literature/gross-profitability-premium.md`, `docs/literature/quality-minus-junk.md`, and `docs/literature/dividend-partial-adjustment-lintner.md`.
- **Motivates relative-strength duels.** Comparing `VIG` against high-yield ETFs (`SCHD`, `SPYD`) and broad equities (`SPY`) tests whether dividend growth outperforms static yield after costs.
