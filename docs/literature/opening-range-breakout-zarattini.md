# A Profitable Day Trading Strategy for the U.S. Equity Market

**Citation.** Carlo Zarattini (Concretum Research), Andrea Barbon (University of St. Gallen) and Andrew Aziz (Bear Bull Traders). "A profitable day trading strategy for the U.S. equity market". Working paper, [SSRN 4729284](https://doi.org/10.2139/ssrn.4729284), 2024. The citation details come from SSRN and Swiss Finance Institute listings. The authors test U.S. equities from 2016 to 2023 using intraday minute data. The paper links no public code repository.

**Status.** **Used.** Our opening range breakout paper (`papers/opening-range-breakout/README.md`) tests this directional rule and ATR stop on `SPY` and `QQQ` from 2000 to 2026. It uses 2024 to 2026 as a post-publication split.

**Read.** Read on 2026-12-23 from public abstracts, Concretum Research summaries, and replication notes via web search. I did not download the full SSRN PDF. Headline numbers below come from public summaries of the 2016 to 2023 "Stocks in Play" portfolio. I omit intermediate table cells that lack verbatim verification.

## Summary

**Claim.** A 5-minute opening range breakout (ORB) rule on the top 20 high-relative-volume U.S. stocks ("Stocks in Play") earns strong low-beta net returns (2016 to 2023). Applying plain ORB blindly across all stocks or unlevered broad indices yields far weaker results.

**Method.**

- **The universe.** Over 7,000 U.S. stocks from 2016 to 2023, filtered by price above \$5, daily volume above 1 million shares, and minimum ATR. Related work by the authors also examines `QQQ` and 3x leveraged `TQQQ`.
- **Selection.** Rank eligible stocks each morning by relative volume in the first 5 minutes against a 14-day trailing average. Keep the top 20 names.
- **The rule.** If the first 5-minute bar closes above its open, place a buy-stop at its high. If it closes below, place a sell-stop at its low. Place a stop-loss at 10% of 14-day ATR, risk 1% of capital up to 4x leverage, and exit at 16:00.

**Findings, as the source reports them.** Top-20 "Stocks in Play" 5-minute ORB portfolio, 2016 to 2023, net of commissions. Values come from public summaries and remain unverified against full PDF tables.

| Setting | Number | Value |
| --- | --- | --- |
| Top-20 "Stocks in Play" (2016–2023) | Sharpe ratio | 2.81 |
| Top-20 "Stocks in Play" (2016–2023) | annualised alpha | ~36% |
| Top-20 "Stocks in Play" (2016–2023) | cumulative net return | >1,600% |

## Where the claims go beyond the evidence

**Short sample without multiple-testing correction.** The main test spans eight years (2016 to 2023) and explores opening windows (5, 15, 30 and 60 minutes), leverage caps, and volume filters. It applies no Deflated Sharpe Ratio or Romano–Wolf StepM correction.

**Execution assumptions on fast catalyst stocks.** Stop orders at breakout levels on news-driven stocks during the opening five minutes face heavy slippage and queue risk. Fixed commission models miss that cost.

**Index ORB differs from single-stock catalyst ORB.** Broad indices such as `ES`, `NQ`, `SPY` and `QQQ` lack single-stock earnings catalysts and face tight institutional arbitrage. Single-stock "Stocks in Play" results do not transfer directly to index futures.

**Credit.** The authors show that unfiltered ORB across generic stocks underperforms. They isolate relative opening volume and tight stop-losses as the main drivers of their backtest.

## Use in this repo

**Direct test of the directional 5-minute ORB rule.** Our opening range breakout paper (`papers/opening-range-breakout/README.md`) tests symmetric ORB and Zarattini et al.'s (2024) directional-candle and ATR-stop rules on `SPY` and `QQQ` from 2000 to 2026. It treats 2024 to 2026 as a strict post-publication out-of-sample window.

**Cost sensitivity and multiple testing.** We test realistic CME E-mini futures costs (1 to 2 basis points round trip) and stress slippage up to 10 basis points. We also apply DSR, StepM, and CSCV PBO across the full parameter grid.
