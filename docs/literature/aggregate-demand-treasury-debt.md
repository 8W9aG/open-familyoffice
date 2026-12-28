# The Aggregate Demand for Treasury Debt

## Citation

Arvind Krishnamurthy (Northwestern University and NBER) and Annette Vissing-Jorgensen (Northwestern University, NBER, and CEPR). "The Aggregate Demand for Treasury Debt." *Journal of Political Economy*, Vol. 120, No. 2, pp. 233-267, April 2012. DOI: <https://doi.org/10.1086/666526>. No public replication code accompanies the article.

## Status

**used** — Quantifies the safety and liquidity convenience yield on U.S. Treasuries, explaining why `VGSH` earns low excess return over `DTB3` yet serves as a crisis parking asset (`docs/tickers/VGSH.md`).

## Read

Read on 2026-12-28 from published bibliographic records and academic summaries of the *Journal of Political Economy* article. We did not read the full PDF tables or proofs verbatim.

## Summary

- **Claim:** Investors value the safety and liquidity of U.S. Treasuries like money, lowering average Treasury yields by roughly 73 basis points per year.
- **Method:** Empirical time-series study of U.S. Treasury debt-to-GDP ratios and corporate-versus-Treasury yield spreads from 1926 to 2008. The authors separate liquidity and safety components by comparing Aaa-Treasury, Baa-Aaa, and commercial-paper spreads against debt supply.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Total Treasury convenience yield (1926-2008) | Roughly 73 basis points per year lower yield on Treasuries |
| Liquidity component | Roughly 46 basis points per year of the yield reduction |
| Safety component | Roughly 26 basis points per year of the yield reduction |
| Debt-supply elasticity | Higher Treasury debt-to-GDP ratios compress corporate-Treasury spreads by reducing marginal convenience value |

## Where the claims go beyond the evidence

- **Pre-QE historical sample.** The main 1926 to 2008 sample predates quantitative easing, reverse-repo facilities, and post-2020 fiscal deficits.
- **Aggregate debt-to-GDP proxy.** The ratio bundles bills, notes, and long bonds together even though short maturities carry stronger money-like liquidity demand.
- **Macro correlation, not a trading rule.** Slow annual debt-supply shifts do not generate a high-frequency timing signal.

## Use in this repo

- **Explains `VGSH`'s low standalone risk premium.** Because short-term Treasuries carry the highest money-like convenience yield, `VGSH` offers tight spreads (2 bps) and capital stability rather than high standalone Sharpe over `DTB3` (`docs/tickers/VGSH.md`).
- **Frames defensive barbell construction.** Confirms why pairing `VGSH` with volatile risk assets (`SPY`, `QQQ`, `GLD`, `TLT`, `NVDA`) tests whether a liquid safe harbor improves drawdown control.
- **Complements Treasury-basis literature.** Connects directly to [The TIPS-Treasury Bond Puzzle](tips-treasury-bond-puzzle.md) and [Zero Lower Bound Yields](zero-lower-bound-yields.md).
