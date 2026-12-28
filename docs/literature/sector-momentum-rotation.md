# Relative Strength Strategies for Investing (Sector Momentum Rotation)

**Citation.** Mebane T. Faber (Portfolio Manager, Cambria Investment Management, Inc.). "Relative Strength Strategies for Investing". First Draft, April 2010, 22 pages, SSRN Working Paper 1585517 ([doi.org/10.2139/ssrn.1585517](https://doi.org/10.2139/ssrn.1585517), [SSRN 1585517](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1585517), [author PDF](https://mebfaber.com/wp-content/uploads/2018/12/SSRN-id1585517-Relative-Strength-Strategies-for-Investing.pdf)). Summarised as Quantpedia strategy #3, "Sector Momentum - Rotational System" ([Quantpedia](https://quantpedia.com/strategies/sector-momentum-rotational-system)). Faber releases no code or replication scripts. Data come from the Kenneth French Data Library, Global Financial Data, Morgan Stanley, Goldman Sachs, and NAREIT. Every page carries Cambria Investment Management branding, and the paper cites Faber's book *The Ivy Portfolio* and earlier Cambria papers. The draft contains no separate funding or conflict-of-interest statement.

**Status.** **Planned.** No registered strategy tests US sector-ETF rotation, and `registry/tickers/` lacks the nine classic Select Sector SPDR ETFs (`XLB` through `XLY`). Follow-up issue #4714 scopes registering those nine ETFs and running a locked two-trial test with and without the 10-month `SPY` trend filter.

**Read.** Read on 2026-12-28. A subagent downloaded the 22-page open PDF from `mebfaber.com` and read all 22 pages verbatim, including visual inspection of Exhibits 1–12 and Appendix A. I verified Exhibits 4.1–4.6 and Exhibit 7 directly from the PDF page images. The subagent also read the public HTML sections of Quantpedia strategy #3. Quantpedia paywalls its live out-of-sample QuantConnect charts and screener, so we did not inspect them. We did not fetch SSRN pages because of anti-bot challenges. For related literature, the subagent checked Crossref metadata and public abstracts. It covered Moskowitz and Grinblatt (1999), Andreu, Swinkels and Tjong-A-Tjoe (2013), and Nadler and Schmidt (2018). We did not read their full texts verbatim.

## Summary

**Claim.** Monthly cross-sectional relative strength rotation across 10 US equity sectors beats both equal-weighted sectors and the S&P 500 from 1928 to 2009. Combining relative strength with a 10-month simple moving average (SMA) trend filter cuts volatility and maximum drawdown while keeping most of the excess return.

**Method.**

- **US sector universe (1928–2009).** Kenneth French's 10 value-weighted US industry portfolios (Consumer Non-Durables, Consumer Durables, Manufacturing, Energy, Technology, Telecommunications, Shops, Health, Utilities, and Other). Monthly total returns including dividends start in July 1926, with live testing from 1928 to 2009 after a one-year lookback warm-up.
- **Signals and breadth.** At each month-end close, rank the 10 sectors by trailing total return with no one-month skip. Single lookbacks are 1, 3, 6, 9, and 12 months. A combination signal averages all five rolling returns with equal weight. Portfolios hold the Top 1 through Top 9 sectors in equal shares and rebalance monthly.
- **Dynamic trend filter (US sectors).** Applied to the combination portfolios in Exhibit 7. Each portfolio moves 100% into 3-month Treasury bills whenever the S&P 500 closes below its 10-month SMA. Faber notes in parentheses that applying the SMA per sector gives similar results, but he shows no table for it.
- **Global asset-class universe (1973–2009).** Five indices (S&P 500, MSCI EAFE, US 10-Year Government Bonds, GSCI, and NAREIT), tested across the same lookbacks for Top 1 through Top 4. Here, the dynamic hedge (page 18) applies the 10-month SMA per asset class rather than to the S&P 500 alone.
- **Benchmarks and assumptions.** Benchmarks are the S&P 500 and an equal-weighted monthly rebalanced portfolio of all 10 sectors (or all 5 asset classes). Entries and exits occur at the signal-day month-end close. All tables exclude commissions, spreads, fees, and taxes. Sharpe ratios use a constant risk-free rate of 3.81% for 1928–2009 and 5.9% for 1973–2009.

**Findings, as the source reports them.** All figures below come verbatim from Faber (2010) exhibits and are gross of costs and taxes.

| Setting (Exhibit) | CAGR | Volatility | Sharpe | MaxDD | Notes |
| --- | ---: | ---: | ---: | ---: | --- |
| S&P 500 benchmark, 1928–2009 (Ex. 3) | 9.39% | 19.39% | 0.29 | −83.66% | Rf = 3.81% |
| Equal-weight 10 sectors, 1928–2009 (Ex. 3) | 10.28% | 18.38% | 0.35 | −81.67% | Monthly rebalanced |
| 1-month lookback, Top 1 / Top 2 / Top 3 (Ex. 4.1) | 12.63% / 13.74% / 14.43% | 23.00% / 20.46% / 19.79% | 0.38 / 0.49 / 0.54 | −81.69% / −74.21% / −74.65% | Unhedged |
| 3-month lookback, Top 1 / Top 2 / Top 3 (Ex. 4.2) | 13.32% / 13.83% / 13.44% | 20.79% / 19.52% / 18.55% | 0.46 / 0.51 / 0.52 | −64.50% / −70.20% / −73.92% | Unhedged |
| 6-month lookback, Top 1 / Top 2 / Top 3 (Ex. 4.3) | 12.86% / 14.10% / 13.18% | 21.60% / 19.20% / 18.29% | 0.42 / 0.54 / 0.51 | −90.53% / −84.30% / −80.97% | Unhedged |
| 9-month lookback, Top 1 / Top 2 / Top 3 (Ex. 4.4) | 14.80% / 14.17% / 12.60% | 22.21% / 19.70% / 19.00% | 0.50 / 0.53 / 0.46 | −83.52% / −75.94% / −72.53% | Unhedged |
| 12-month lookback, Top 1 / Top 2 / Top 3 (Ex. 4.5) | 16.05% / 14.75% / 13.94% | 21.79% / 19.57% / 18.38% | 0.56 / 0.56 / 0.55 | −76.91% / −76.27% / −71.29% | Unhedged |
| Combination (1/3/6/9/12m), Top 1 / Top 2 / Top 3 (Ex. 4.6) | 16.13% / 14.87% / 13.75% | 21.74% / 19.16% / 18.45% | 0.57 / 0.58 / 0.54 | −77.21% / −77.96% / −72.65% | Turnover 378% / 331% / 281% |
| Combination + S&P 500 10m SMA, Top 1 / Top 2 / Top 3 (Ex. 7) | 14.67% / 14.42% / 13.28% | 17.94% / 15.32% / 14.26% | 0.61 / 0.69 / 0.66 | −54.69% / −51.36% / −49.42% | 100% T-bills when S&P < 10m SMA |
| Equal-weight 10 sectors + S&P 500 10m SMA (Ex. 7) | 10.40% | 12.14% | 0.54 | −42.27% | Hedged benchmark |
| Global 5-asset Combination, Top 3 unhedged (Ex. 10.6) | 14.49% | 11.00% | 0.78 | −39.84% | 1973–2009, Rf = 5.9% |
| Global 5-asset Combination + per-asset 10m SMA, Top 3 (p. 18) | 15.00% | 9.60% | 0.95 | −12.95% | Equal-weight B&H: 10.02%, Sharpe 0.41, MaxDD −46.02% |

In Exhibit 6, unhedged Top 1–3 US sector combination portfolios beat buy-and-hold in every decade from the 1930s through the 2000s. Average decade CAGR spreads are +5.68% (Top 1), +4.48% (Top 2), and +3.24% (Top 3). Across calendar years, combination Top 1–3 outperform buy-and-hold in 67.07% to 73.17% of years (Exhibit 4.6).

## Where the claims go beyond the evidence

**Zero formal statistical inference.** Faber reports 54 unhedged US sector portfolios, 9 hedged sector portfolios, and 28 global asset-class portfolios. He gives no t-statistic, p-value, confidence interval, factor alpha, or multiple-testing correction. He argues parameter stability across lookbacks visually rather than with formal tests.

**High turnover with unmodeled costs and taxes.** Combination US sector turnover runs from 281% (Top 3) to 378% (Top 1) a year. All tables exclude commissions, bid-ask spreads, fund fees, and taxes. Faber estimates qualitatively that higher turnover can add 50–150 bps of tax drag at 70–100% turnover, which understates taxable drag at 281%–378% turnover. He also suggests a buy-top-3 / sell-below-top-5 buffer to cut turnover below 100%, but never backtests it.

**Same-close execution and non-tradable early indices.** Faber computes signals and trades at the exact same month-end close, with no next-bar execution lag. Kenneth French's 10 SIC industry portfolios are academic reconstructions that cannot be traded directly. As Faber notes (page 19), Telecom and Health held fewer than 20 stocks before the 1950s, and sector funds did not exist in the 1920s. Modern GICS Select Sector SPDR ETFs (`XLB`–`XLY`, later adding `XLRE` and `XLC`) split out Financials, Real Estate, and Communication Services differently from French's 10 SIC buckets.

**Massive equity drawdowns remain even after hedging.** Unhedged Top 1–3 sector rotation suffers 64.5% to 90.5% maximum drawdowns. Even with the S&P 500 10-month SMA cash filter, Top 1–3 drawdowns are 49.42% to 54.69%. Faber's own global asset-class table (page 18) shows that cross-asset diversification with per-asset trend filtering cuts MaxDD to 12.95%, far below equity-sector hedging.

**Relation to industry momentum and post-2010 ETF evidence.** Moskowitz and Grinblatt (1999) (`docs/literature/industry-momentum.md`) study a 20-industry long-short book with formal factor controls, not a concentrated long-only Top-`k` rotation over 10 sectors. Later work cited by Quantpedia (Arnott et al., *Factor Momentum*) argues that industry momentum peaks at one month and that factor momentum subsumes it. On tradable ETFs, Andreu, Swinkels and Tjong-A-Tjoe (2013) found positive pre-2013 excess returns above bid-ask spreads. However, Nadler and Schmidt (2018, SSRN 3269475, abstract) tested US ETFs and Select Sector SPDR holdings across 2007–2017 and 2011–2017. They found that statistically significant momentum did not hold uniformly across US sector ETFs post-2010.

**Internal and secondary transcription errors.** Page 18 mislabels the hedged global asset-class table "Exhibit 10.6", duplicating the unhedged table title on page 16. Quantpedia's public summary box misquotes Faber Exhibit 4.5 (12-month Top 3) as Sharpe 0.54 and MaxDD −46.29%. Exhibit 4.5 actually prints Sharpe 0.55 and MaxDD −71.29%.

**Credit.** Faber transparently reports the 71%–91% unhedged drawdowns, prints turnover in Exhibit 4.6, flags thin pre-1950 sector counts and CRSP restatements, and recommends tax-deferred accounts.

## Use in this repo

**No US sector-ETF rotation strategy exists yet.** Searching `registry/strategies/` finds no monthly US sector-ETF rotation unit. `etf-momentum` rotates across five broad ETFs (`SPY`, `QQQ`, `IWM`, `EEM`, `TLT`) and fails the excess-after-costs-and-tax check (`backtests/etf-momentum.json`: Sharpe gap −0.1016, MaxDD 60.4%). `amd-smh-industry-momentum` conditions one stock on one sector ETF rather than rotating across sectors.

**Missing ETF tickers, existing French industry data.** `registry/tickers/` holds `SPY`, `XLRE`, `VGT`, `VHT`, and `SMH`, but lacks the nine classic Select Sector SPDR ETFs (`XLB`, `XLE`, `XLF`, `XLI`, `XLK`, `XLP`, `XLU`, `XLV`, `XLY`). `registry/datasets/french-library.yaml` already provides daily Kenneth French 49-industry returns (`ind49`) back to 1926, though those are non-tradable indices rather than ETFs.

**Connects directly to Faber (2007) trend-filter units.** `crypto-faber-10m` and `commodity-etf-trend-filter` already implement Faber's 10-month SMA rule (tracked for literature review in #1185). Faber (2010) adds the cross-sectional relative-strength layer. It also shows that the 10-month SMA cash filter is essential to bring US sector MaxDD near our 50% drawdown cap. Note that PR #4709 (`docs/literature/asset-class-momentum.md`) and #4707 cover Faber (2010)'s five-asset global rotation separately.

**Follow-up trial locked in #4714.** Rather than searching Faber's 63-cell grid, #4714 registers the nine Select Sector SPDR ETFs (`XLB`–`XLY`) via `add-dataset`. It then runs two locked trials with `sample_end: 2009-12-31`: unhedged monthly 12-month Top-3 rotation, and Top-3 hedged to 3-month T-bills below `SPY`'s 210-day SMA. Our harness's turnover-aware cost and tax model (#9, `docs/literature/quantitative-momentum.md`) will test whether post-2010 net returns survive 250%+ turnover and mega-cap concentration in `SPY`.
