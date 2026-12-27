# Distribution of Incomes of Corporations Among Dividends, Retained Earnings, and Taxes

**Citation.** John Lintner (Harvard Business School). "Distribution of Incomes of Corporations Among Dividends, Retained Earnings, and Taxes." *The American Economic Review*, 46(2), 97–113, May 1956. JSTOR: `https://www.jstor.org/stable/1910664`.

**Status.** **used** — motivates `docs/tickers/VIG.md` and `VIG` strategies by explaining why corporate managers smooth dividends and raise them only after durable earnings gains.

**Read.** Read via journal abstract, JSTOR record, and corporate-finance summaries on 2026-12-27. We did not inspect the full 1956 PDF tables verbatim, so this page reports only verified metadata and headline structural results.

## Summary

- **Claim.** Managers set dividends by adjusting gradually toward a long-run target payout ratio rather than matching annual earnings swings. Boards avoid cutting dividends and raise them only when they expect higher earnings to persist.
- **Method.** Lintner interviewed executives at 28 U.S. industrial corporations selected from more than 600 listed firms to span size, industry, and payout patterns. He then translated those decision rules into a partial-adjustment equation linking each year's dividend change to current earnings and the prior year's dividend. He tested the equation on aggregate U.S. corporate payout data from 1918 through 1951.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Managerial anchor | Existing dividend rate serves as the primary benchmark for each board decision |
| Partial adjustment | Firms close only part of the gap between prior dividends and target payout each year |
| Asymmetry | Managers resist dividend cuts and raise payouts only when permanent earnings rise |
| Aggregate fit | The partial-adjustment model tracks aggregate U.S. corporate dividends over 1918–1951 |

## Where the claims go beyond the evidence

- **Small interview sample.** The qualitative rules come from 28 U.S. industrial firms in the mid-1950s. Modern capital markets include buybacks and technology firms that rarely pay dividends.
- **Pre-repurchase era.** Share repurchases became a major payout channel after SEC Rule 10b-18 in 1982. Total payout policy today splits cash between dividends and buybacks.
- **No return backtest.** The paper models corporate payout behavior rather than equity returns or tradable index strategies.

## Use in this repo

- **Explains `VIG`'s 10-year screen.** `VIG` tracks the S&P U.S. Dividend Growers Index, which requires ten consecutive years of rising regular dividends. Under Lintner's model, a decade of uninterrupted increases filters for firms whose boards expect durable earnings growth.
- **Connects to existing literature.** Complements `docs/literature/dividend-changes-future-profitability.md`, `docs/literature/determinants-of-dividend-smoothing.md`, and `docs/literature/dividend-initiations-omissions.md`.
- **Motivates dividend-growth strategies.** Testing `VIG` against broad equity (`SPY`), high-yield (`SPYD`, `SCHD`), and growth (`QQQ`) benchmarks measures whether Lintner-selected dividend growers earn better risk-adjusted returns or lower drawdowns.
