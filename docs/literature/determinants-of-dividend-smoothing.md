# Determinants of Dividend Smoothing: Empirical Evidence

**Citation.** Mark T. Leary (Washington University in St. Louis) and Roni Michaely (Cornell University). "Determinants of Dividend Smoothing: Empirical Evidence." *The Review of Financial Studies*, 24(10), 3197–3249, October 2011. DOI: `10.1093/rfs/hhr072`.

**Status.** **used** — motivates `docs/tickers/VIG.md` and `VIG` strategies by identifying which firms maintain smooth, uninterrupted dividend paths and why smoothing rose over time.

**Read.** Read via journal abstract and empirical summaries on 2026-12-27. We did not inspect the full PDF or regression tables verbatim, so this page reports only verified metadata and headline qualitative results.

## Summary

- **Claim.** Dividend smoothing varies widely across firms and aligns more closely with agency-cost explanations than with asymmetric-information or financing-constraint theories. Mature, cash-rich, unconstrained firms smooth dividends most, and aggregate smoothing increased steadily over an 80-year span.
- **Method.** The authors measure firm-level dividend smoothing using the speed of adjustment from Lintner's partial-adjustment model and a complementary relative-volatility ratio. They analyze U.S. dividend-paying firms across an 80-year historical span through the 2000s. They test how smoothing relates to firm size, age, earnings volatility, analyst dispersion, institutional ownership, financial constraints, and governance.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Mature cash-rich firms | Lower speed of adjustment and stickier dividends than young or small payers |
| Financial constraints | Unconstrained firms smooth more. Constrained firms adjust payouts more erratically |
| Information asymmetry | Firms with high return volatility and dispersed forecasts smooth less |
| Secular trend | Dividend smoothing increased steadily over 80 years, starting before 1980s buybacks |

## Where the claims go beyond the evidence

- **Agency proxies.** Institutional ownership and governance indices are imperfect proxies for agency conflicts. Unobserved managerial preferences may also drive payout stickiness.
- **Survivorship in long payers.** Measuring firm-level speed of adjustment requires long unbroken dividend histories, which naturally selects surviving mature firms.
- **No portfolio return test.** The paper explains corporate payout mechanics rather than whether smooth-dividend portfolios beat market benchmarks net of costs.

## Use in this repo

- **Explains `VIG`'s low-beta quality tilt.** `VIG`'s ten-year growth rule selects unconstrained, mature, low-volatility firms, while its top-25% yield exclusion removes distressed payers. That explains `VIG`'s `0.84` beta to `SPY` and smaller drawdowns.
- **Connects to existing literature.** Extends `docs/literature/dividend-partial-adjustment-lintner.md` and complements `docs/literature/quality-minus-junk.md` and `docs/literature/reaching-for-dividends.md`.
- **Motivates defensive and volatility-regime strategies.** Because smooth dividend growers cluster in lower-volatility, cash-rich equities, regime switches between `VIG` and `SPY`, `QQQ`, `TLT`, or `GLD` test when defensive quality pays.
