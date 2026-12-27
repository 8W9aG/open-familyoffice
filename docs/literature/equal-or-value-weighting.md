# Equal or Value Weighting? Implications for Asset-Pricing Tests

**Citation.** Yuliya Plyakha (Goethe University Frankfurt), Raman Uppal (EDHEC Business School and CEPR), and Grigory Vilkov (Frankfurt School of Finance & Management). "Equal or Value Weighting? Implications for Asset-Pricing Tests." In *Financial Risk Management and Modeling*, Springer International Publishing, 2021, pp. 295–347. DOI: [10.1007/978-3-030-66691-0_9](https://doi.org/10.1007/978-3-030-66691-0_9). Originally circulated as "Why Does an Equal-Weighted Portfolio Outperform Value- and Price-Weighted Portfolios?" (2012).

**Status.** **used** — explains the equal-weight rebalancing mechanics and size-value factor tilts of `SPYD` in [docs/tickers/SPYD.md](../tickers/SPYD.md) and motivates `SPYD` versus cap-weighted rotation strategies.

**Read.** Read on 2026-12-27 via web search of the published chapter abstract, EDHEC working-paper summary, and S&P Dow Jones Indices institutional citations. The full chapter PDF and empirical tables remain unread. Numbers below come from the published abstract and secondary summaries and carry that caveat.

## Summary

- **Claim.** An equal-weighted equity portfolio outperforms value-weighted and price-weighted portfolios in mean return, Sharpe ratio, and four-factor alpha. Roughly half of the excess return comes from higher exposure to size and value factors. The alpha comes from the contrarian discipline of periodic rebalancing.
- **Method.** The authors compare equal-weighted, value-weighted, and price-weighted portfolios constructed from major US equity indices over four decades. They split excess returns into systematic factor exposures (market, size, value, and momentum) and a rebalancing return. That rebalancing return comes from selling recent winners and buying recent losers back to target weights.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Total performance comparison | US index constituents, four decades | Monthly-rebalanced equal-weighted portfolios beat value- and price-weighted portfolios in mean return, Sharpe ratio, and 4-factor alpha | Published abstract |
| Systematic risk share | Factor decomposition of excess return | Roughly 58% of excess return comes from higher exposure to size and value factors | Secondary summary |
| Rebalancing alpha share | Decomposition of unexplained alpha | Roughly 42% of excess return and virtually all 4-factor alpha stem from periodic contrarian rebalancing | Secondary summary |
| Weighting versus rebalancing | Fixed-weight versus drifting portfolios | Rebalancing back to fixed weights, rather than equal initial weights alone, drives the contrarian alpha | Secondary summary |

## Where the claims go beyond the evidence

- **Gross of turnover costs.** Monthly rebalancing across hundreds of stocks generates higher turnover and trading costs than buy-and-hold cap weighting, especially during high-volatility regimes.
- **Rebalancing frequency mismatch.** The study emphasizes monthly rebalancing, whereas `SPYD` rebalances semi-annually in January and July, which captures less short-term reversal and lets losers drift further before reset.
- **Mega-cap concentration regimes.** In decades dominated by mega-cap growth leaders (2015–2025), equal weighting lags cap-weighted benchmarks like `SPY` and `VGT` for extended stretches despite its historical long-run premium.
- **Unverified table precision.** Without the full chapter PDF, exact annualized alpha percentages and post-2012 out-of-sample figures remain unchecked.

## Use in this repo

- **Explains `SPYD`'s dual mechanics.** `SPYD` combines an unscreened top-80 dividend-yield selection with semi-annual equal weighting. That gives it a structural mid-cap and value tilt relative to `SPY` and `SCHD`, plus a semi-annual contrarian reset in January and July.
- **Links to existing diversification literature.** Complements [optimal-versus-naive-diversification.md](optimal-versus-naive-diversification.md) and [fallacy-of-1-over-n.md](fallacy-of-1-over-n.md) by isolating why equal weighting creates distinct factor risk and rebalancing returns inside an equity index ETF.
- **Motivates rotation against cap-weighted benchmarks.** Tests whether rotating between equal-weighted `SPYD` and cap-weighted `SPY`, `VGT`, or `SCHD` captures regime shifts between mega-cap leadership and broad value rebounds.
