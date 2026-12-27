# The Volatility Effect

**Citation.** David C. Blitz (Robeco) and Pim van Vliet (Robeco). "The Volatility Effect: Lower Risk Without Lower Return". *The Journal of Portfolio Management* 34(1), Fall 2007, pp. 102–113. DOI: [10.3905/jpm.2007.698039](https://doi.org/10.3905/jpm.2007.698039).

**Status.** **used** — motivates the low-volatility screen analysis for `DIV` in `docs/tickers/DIV.md` and guides our low-volatility versus high-yield ETF comparisons (`DIV` vs `SCHD`, `VIG`, `SPYD`, and `SPY`).

**Read.** Read on 2026-12-27 from the published abstract, RePEc entry, and academic summaries. The publisher gates the full journal PDF, so exact decile t-statistics and turnover tables remain unread. Every figure below comes from the published abstract and secondary summaries and carries that caveat.

## Summary

- **Claim.** Stocks with low historical return volatility earn higher risk-adjusted returns than high-volatility stocks across global equity markets, contradicting standard CAPM predictions.
- **Method.** The authors sort global developed-market equities (plus U.S., European, and Japanese regional universes) into decile portfolios by trailing three-year return volatility from 1986 through 2006. They evaluate Sharpe ratios, CAPM alphas, and three-factor (size, value, momentum) alphas.
- **Findings, as the source reports them.**

| Finding | Sample / Setting | Reported Result | Source status |
| --- | --- | --- | --- |
| Global alpha spread | Low-vol minus high-vol deciles, 1986–2006 | Approximately 12 percentage points annualized alpha spread | Secondary summary |
| Regional consistency | U.S., Europe, and Japan separately | Low-volatility outperformance appears independently in each major region | Published abstract |
| Factor independence | Controlling for size, value, and momentum | Known equity factors do not explain the volatility effect | Published abstract |
| Economic drivers | Institutional and behavioral frictions | Leverage limits, benchmark constraints, and lottery-seeking retail demand | Published abstract |

## Where the claims go beyond the evidence

- **Pre-2007 sample before ETF crowding.** The 1986–2006 sample predates the launch of tens of billions of dollars in low-volatility ETFs, which pushed low-volatility valuations higher in the 2010s.
- **Interest-rate sensitivity.** Low-volatility deciles tilt heavily toward utilities, REITs, and consumer staples, creating indirect duration exposure when bond yields jump.
- **Interaction with raw dividend yield.** Combining a low-beta screen with a raw highest-yield screen (as `DIV` does) can select slow-bleeding value traps rather than pure low-volatility compounders.

## Use in this repo

- **Tests the `DIV` premise.** `DIV` markets itself as a low-volatility high-dividend ETF (beta ≤ 0.85). Yet our 2013–2026 profile shows a 0.24 Sharpe ratio, −52.75% crash drawdown, and −2.86 skew. Raw yield selection overwhelmed the volatility effect.
- **Motivates comparative strategy tests.** Pairing `DIV` against quality dividend ETFs (`SCHD`, `VIG`), broad equities (`SPY`), and volatility-managed trend rules tests whether tactical risk controls can repair `DIV`'s crash tail.
