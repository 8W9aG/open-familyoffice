# Deviations from Put-Call Parity and Stock Return Predictability

**Citation.** Martijn Cremers (Yale School of Management) and David Weinbaum (Cornell University). "Deviations from Put-Call Parity and Stock Return Predictability". *Journal of Financial and Quantitative Analysis* 45(2), April 2010, pp. 335–367. [doi.org/10.1017/S002210901000013X](https://doi.org/10.1017/S002210901000013X).

**Status.** **Used.** Backs `mu-sndk-options-iv-regime` (`candidate`) and `mu-options-put-call-spread`, both reading matched-strike `iv_spread` from `alpha-vantage-options`.

**Read.** Read on 2026-12-23 from the published abstract and working-paper summaries. The publisher gates the final journal PDF, so exact robustness tables were not inspected verbatim.

## Summary

**Claim.** The implied-volatility spread between matched-strike calls and puts predicts future stock returns. Stocks with relatively expensive calls outperform stocks with relatively expensive puts.

**Method.**

- **Sample.** U.S. optionable equities in OptionMetrics matched to CRSP, 1996 to 2005.
- **Signal.** Open-interest-weighted difference between call and put implied volatilities across matched strike-and-maturity pairs (`iv_spread`).
- **Portfolio rule.** Sort stocks weekly into quintiles by `iv_spread` and hold long-short portfolios over subsequent weeks.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| High minus low `iv_spread` quintile | ~50 bps per week | Unverified from gated PDF. Both long and short legs contribute |
| Information-risk interaction | Stronger when option liquidity is high | Predictability declined toward the end of the 1996–2005 sample |

## Where the claims go beyond the evidence

- **Single-name vs. cross-section:** The paper tests a broad cross-section of optionable stocks. Applying `iv_spread` as a time-series gate on one ticker (`MU`) faces far fewer independent regimes.
- **Decay over time:** The authors themselves note that mispricing narrowed over 1996–2005 as electronic options market-making matured.
- **Weekly snapshot noise:** Our `alpha-vantage-options` series records weekly snapshots from 2021 to 2026, not daily OptionMetrics surfaces.

## Use in this repo

- **Memory signal:** `mu-sndk-options-iv-regime` uses `MU`'s `iv_spread` to time `MU` and `SNDK`. It is a `candidate`, but its net Sharpe of +1.42 is below the +1.54 of 1/N.
- **One pair is too noisy:** Our `iv_spread` reads one matched pair a week. On 96% of `MU`'s bars, it is within the error that the bid-ask spread gives (#4127). The paper averages over all pairs, weighted by open interest.
- **Standalone MU test:** `mu-options-put-call-spread` tests `iv_spread` and call-put volume ratio on `MU` alone across the full 2021–2026 options history.
