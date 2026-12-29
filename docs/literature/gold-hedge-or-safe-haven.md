# Is Gold a Hedge or a Safe Haven?

**Citation.** Dirk G. Baur (Dublin City University) and Brian M. Lucey (Trinity College Dublin). "Is Gold a Hedge or a Safe Haven? An Analysis of Stocks, Bonds and Gold." *The Financial Review* 45(2), 217–229, May 2010. [DOI 10.1111/j.1540-6288.2010.00244.x](https://doi.org/10.1111/j.1540-6288.2010.00244.x). No public code release. Daily market indices come from Datastream.

**Status.** **Used.** The repo's equity-gold barbell strategies and `docs/tickers/AAAU.md` use the hedge-versus-safe-haven distinction to separate average diversification from crisis protection.

**Read.** Read on 2026-12-30 through web-search summaries of the published *Financial Review* article and author working-paper summaries. I did not obtain the full Wiley PDF behind the paywall, so the table includes only headline design details and results confirmed across summaries.

## Summary

**Claim.** Gold acts as an equity hedge on average in the US, the UK, and Germany. It also acts as a safe haven during extreme drops, but that benefit fades after roughly 15 trading days.

**Method.**

- **Sample and markets.** Daily returns for stocks, government bonds, and gold in the United States, the United Kingdom, and Germany from 30 November 1995 to 30 November 2005.
- **Definitions.** A **hedge** is an asset uncorrelated or negatively correlated with another asset on average. A **safe haven** is an asset uncorrelated or negatively correlated with another asset during extreme market stress.
- **Econometric model.** Asymmetric GARCH regressions of gold returns on stock and bond returns, with dummy terms for extreme negative quantiles at the 1%, 2.5%, and 5% tails. Dynamic portfolio tests track cumulative returns after extreme equity shocks.

**Findings, as the source reports them.**

| Setting | Metric | Reported value |
| --- | --- | --- |
| US, UK, Germany (1995–2005) | Average relation with stocks | Hedge (zero or negative average link) |
| Lower 1%, 2.5%, and 5% stock quantiles | Relation during extreme equity drops | Safe haven (zero or negative link) |
| Post-crash portfolio window | Duration of safe-haven gain | About 15 trading days |
| Government bonds (1995–2005) | Average and extreme link with gold | Not a reliable safe haven for bonds |

## Where the claims go beyond the evidence

- **Ten-year sample omits major modern crashes.** The 1995–2005 window stops before the 2008 financial crisis, the 2020 pandemic liquidity dash, and the 2022–2026 rate-hike cycle.
- **Liquidity crashes break short-term safety.** During forced deleveraging such as March 2020, gold fell alongside equities for days before rebounding, showing that a 15-day rule can fail during margin-call cascades.
- **Local-currency effects.** UK and German results mix dollar gold returns with exchange-rate moves against the pound and euro, which can inflate apparent equity diversification outside the US.

## Use in this repo

- **Supports static and volatility-weighted equity-gold barbells.** Across dozens of equity tickers in this repo, inverse-volatility barbells pairing an equity with `GLD` consistently cut maximum drawdown without requiring crisis timing.
- **Warns against chasing gold after an equity crash.** Because the safe-haven impulse fades after roughly 15 trading days, buying `AAAU` only after volatility spikes is risky. Late entries often buy the peak and give back gains.
- **Direct test for `AAAU`.** Our `AAAU` suite tests both permanent equity-gold pairing (`aaau-spy-gold-barbell`) and a volatility-spike entry (`aaau-vix-crisis-haven`). Together they test whether the 15-day safe-haven effect survives costs from 2018 to 2026.
