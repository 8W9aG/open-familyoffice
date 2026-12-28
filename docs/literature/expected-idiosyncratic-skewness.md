# Expected Idiosyncratic Skewness

## Citation

Brian Boyer (Brigham Young University), Todd Mitton (Brigham Young University), and Keith Vorkink (Brigham Young University). "Expected Idiosyncratic Skewness." *The Review of Financial Studies*, Vol. 23, No. 1, pp. 169-202, January 2010. DOI: <https://doi.org/10.1093/rfs/hhp041>. No public replication code accompanies the article.

## Status

**used** — Directly informs how this repo interprets extreme positive daily skewness and heavy right tails in `NVDA` (`docs/tickers/NVDA.md`) and why volatility-scaled sizing matters.

## Read

Read on 2026-12-28 from published bibliographic records and web summaries of the *Review of Financial Studies* article. We did not read the full PDF tables or robustness appendices verbatim.

## Summary

- **Claim:** Stocks with high expected idiosyncratic skewness earn significantly lower risk-adjusted returns because investors pay a premium for lottery-like right-tail payoffs.
- **Method:** Cross-sectional empirical study of U.S. equities using CRSP daily and monthly return data. The authors build a predictive regression for ex-ante idiosyncratic skewness from lagged skewness, idiosyncratic volatility, turnover, momentum, size, and industry controls. They then sort stocks into quintile portfolios and run Fama-MacBeth regressions.
- **Findings, as the source reports them:**

| Setting | Result |
| --- | --- |
| Quintile 1 (low) minus Quintile 5 (high) expected skewness | Fama-French alpha spread of 1.00% per month (t = 3.78) |
| Lagged realized skewness alone | Noisy predictor of future skewness that understates the return penalty |
| Fama-MacBeth cross-sectional regressions | Negative and statistically significant slope on expected idiosyncratic skewness after standard controls |
| Interaction with idiosyncratic volatility | Expected skewness explains a large share of the low-return anomaly in high idiosyncratic volatility stocks |

## Where the claims go beyond the evidence

- **Cross-sectional average, not single-name certainty.** A negative average return for high-skewness quintiles does not stop individual right-tail winners from compounding for decades.
- **Model-dependent expectation.** Expected skewness is unobservable and relies on a linear cross-sectional forecasting model whose weights may drift across market regimes.
- **U.S. sample and trading costs.** The quintile spread reflects gross U.S. equity returns and does not model short-sale fees or capacity limits on small lottery stocks.

## Use in this repo

- **Frames `NVDA`'s unusual return shape.** `NVDA` shows `+0.66` daily skewness and a heavier right tail (upper Hill alpha `2.45` versus lower `2.82`) over 27.9 years (`docs/tickers/NVDA.md`), the opposite of most large-cap indices.
- **Connects to positive-skewness survival.** Paired with [Do Stocks Outperform Treasury Bills?](do-stocks-outperform-treasury-bills.md), this paper explains why `NVDA` is an outlier that realized the right tail while the average high-skewness stock underperforms.
- **Motivates volatility-managed sizing.** Because high expected skewness and high idiosyncratic volatility co-move, volatility scaling tests whether cutting exposure during volatility spikes improves risk-adjusted returns on `NVDA`.
