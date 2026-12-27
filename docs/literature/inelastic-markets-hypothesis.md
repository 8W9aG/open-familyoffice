# In Search of the Origins of Financial Fluctuations: The Inelastic Markets Hypothesis

**Citation.** Xavier Gabaix (Harvard University) and Ralph S. J. Koijen (University of Chicago Booth School of Business). "In Search of the Origins of Financial Fluctuations: The Inelastic Markets Hypothesis." NBER Working Paper No. 28967, June 2021 (revised 2022). DOI: `https://doi.org/10.3386/w28967`. Working paper at `https://www.nber.org/papers/w28967`.

**Status.** **used** — Estimates that aggregate equity markets are highly inelastic, with a price multiplier near 5 per dollar of net flow. It motivates `docs/tickers/VGT.md`, `vgt-qqq-pure-tech-vs-nasdaq-duel`, and `vgt-smh-broad-tech-vs-semis-duel`.

**Read.** Read on 2026-12-27 through the NBER abstract, RePEc summary, and indexed academic summaries. The granular instrumental variables framework and headline multiplier estimate come from those sources. Full econometric appendices and robustness tables were not read verbatim.

## Summary

- **Claim.** Aggregate equity markets are much less elastic than standard frictionless models assume because institutional mandates hold rigid equity weights. Small capital flows into or out of equities therefore generate large, persistent price movements.
- **Method.** The authors model institutional investors with rigid mandates and introduce Granular Instrumental Variables (GIV). They use GIV to isolate idiosyncratic institutional demand shocks in U.S. flow-of-funds and holdings data. They estimate the aggregate price elasticity of demand and its inverse, the flow multiplier.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Aggregate flow multiplier | U.S. aggregate equity market (GIV) | About 5 dollars of market value per 1 dollar of net inflow |
| Implied demand elasticity | Aggregate equity market | About 0.2, far below frictionless arbitrage benchmarks |
| Economic driver | Institutional mandate rigidity | Passive and fixed-allocation funds amplify flow-driven volatility |

## Where the claims go beyond the evidence

- **Identification relies on GIV assumptions.** Extracting exogenous demand shocks from institutional portfolios requires that idiosyncratic fund shocks do not correlate with unobserved macro news.
- **Aggregate market vs. single sector ETF.** The multiplier of 5 applies to the aggregate U.S. equity market. Individual sectors and ETFs like `VGT` have closer substitutes (such as `QQQ` or `SMH`), so cross-sector elasticity can be higher than aggregate market elasticity.
- **No direct trading rule.** The paper explains why passive flows move prices persistently. It does not supply a live flow feed or a rule for timing reversals.

## Use in this repo

- **Explains mega-cap concentration in `VGT`.** `VGT` tracks a cap-weighted index with roughly 45% in three issuers (`AAPL`, `NVDA`, `MSFT`) and over 60% in its top 10 holdings. Passive inflows into broad and sector ETFs therefore channel disproportionate marginal demand into the same mega-cap names.
- **Motivates relative-strength duels.** `vgt-qqq-pure-tech-vs-nasdaq-duel`, `vgt-smh-broad-tech-vs-semis-duel`, and `vgt-aapl-msft-nvda-core-rotation` test whether rotating between broad IT, Nasdaq-100, semiconductors, and mega-cap leaders captures flow persistence after costs and tax.
