# The "Actual Retail Price" of Equity Trades

**Citation.** Christopher G. Schwarz (University of California, Irvine), Brad M. Barber (University of California, Davis), Xing Huang (Washington University in St. Louis), Philippe Jorion (University of California, Irvine), and Terrance Odean (University of California, Berkeley). "The 'Actual Retail Price' of Equity Trades," *The Journal of Finance*, vol. 80, no. 5 (2025), pp. 2507–2541, DOI `10.1111/jofi.13467` ([DOI](https://doi.org/10.1111/jofi.13467)).

**Status.** **used** — informs `docs/tickers/IBKR.md` and the `IBKR` execution-model analysis by comparing direct-routed (`IBKR Pro`) and payment-for-order-flow (`IBKR Lite`) execution quality across U.S. retail brokers.

**Read.** Read on 2026-12-26 from the published *Journal of Finance* bibliographic record, abstract, and research summaries of the 2025 article and its working-paper drafts. Full regression tables and appendix robustness checks were not read verbatim.

## Summary

**Claim.** Retail equity execution costs vary widely across U.S. brokerage accounts on identical simultaneous market orders. Off-exchange wholesalers drive this gap by giving different brokers systematically different prices, and payment for order flow (PFOF) differences do not explain the dispersion.

**Method.** The authors place 85,000 simultaneous market orders across six brokerage accounts at five U.S. brokers, including both commission-based direct-routing (`IBKR Pro`) and zero-commission PFOF (`IBKR Lite`) accounts. They compare realized fill prices against the National Best Bid and Offer (NBBO) and compute round-trip execution costs excluding explicit commissions.

**Findings, as the source reports them.**

| Metric | Setting | Reported value |
|---|---|---|
| Simultaneous market orders | Six accounts across five U.S. brokers | 85,000 orders |
| Mean account-level round-trip cost | Across the six retail accounts | 0.07% to 0.46% (7 to 46 bps) |
| Primary driver of dispersion | Identical trades routed off-exchange | Wholesaler price-improvement differences |
| Role of PFOF variation | Cross-broker comparison | Does not explain the execution gap |

## Where the claims go beyond the evidence

- **Small market orders only.** The experiment tests small simultaneous market orders. Institutional block routing, marketable limit orders, and algorithmic VWAP execution face different queue dynamics and venue fees.
- **Single U.S. regulatory regime.** The sample covers U.S. Reg-NMS equities under one disclosure framework (SEC Rule 605 and Rule 606). Results do not transfer directly to non-U.S. exchanges or options markets.
- **Execution cost excludes explicit commissions and financing.** A trader comparing `IBKR Pro` against zero-commission brokers must add per-share commissions, margin interest rates, and stock-lending rebates to compare total account cost.

## Use in this repo

- **Direct test of `IBKR`'s dual-tier business model.** Interactive Brokers operates both `IBKR Pro` (smart-routed, commission-bearing, no PFOF) and `IBKR Lite` (zero-commission, PFOF-routed). The paper shows why execution quality is a measurable product differentiator for active clients rather than marketing copy.
- **Execution-cost assumptions in backtests.** Our registry stores a single ticker-level effective spread (`registry/tickers/*.yaml`) rather than broker-specific fill quality. The 7 to 46 bps spread across retail brokers shows why conservative spread assumptions in `open_familyoffice/backtest/` matter most for high-turnover equity rules.
- **Informs `IBKR` research.** `docs/tickers/IBKR.md` cites this review in section 5. It explains how `IBKR` attracts active retail and institutional flow without relying on PFOF.
