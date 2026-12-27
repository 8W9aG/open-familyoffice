# Was There a Nasdaq Bubble in the Late 1990s?

**Citation.** Ľuboš Pástor (University of Chicago) and Pietro Veronesi (University of Chicago). "Was There a Nasdaq Bubble in the Late 1990s?" *Journal of Financial Economics*, 81(1), 61–100, July 2006. DOI: `10.1016/j.jfineco.2005.05.009`.

**Status.** **used** — motivates `docs/tickers/IYW.md` and explains the valuation and volatility regime at `IYW`'s May 2000 launch and subsequent 2000–2002 drawdown.

**Read.** Read via NBER working paper summaries and journal abstracts on 2026-12-27. We did not read the full PDF or inspect its calibration tables verbatim, so this page reports only verified headline numbers and qualitative mechanisms.

## Summary

- **Claim.** Extreme late-1990s technology valuations do not require irrational bubble psychology. In a rational valuation model, high uncertainty about average future profitability raises a firm's fundamental market-to-book ratio and return volatility. This effect is strongest when the equity premium is low.
- **Method.** The authors calibrate a continuous-time valuation model with Bayesian learning about average firm profitability to the Nasdaq Composite at its March 10, 2000 peak. They solve for the profitability uncertainty required to match the observed Nasdaq market-to-book ratio and compare model-implied return volatility against realized Nasdaq volatility.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Peak calibration date | March 10, 2000 (Nasdaq Composite peak) |
| Observed Nasdaq market-to-book | 8.55 (market equity on March 10, 2000 over 1999 year-end book equity) |
| Uncertainty mechanism | Higher uncertainty about average profitability raises equity value convexly |
| Equity-premium interaction | The valuation boost from uncertainty is largest when the equity premium is low |
| Volatility match | Uncertainty needed to match peak M/B also explains high realized Nasdaq volatility |
| Post-2000 crash | Sharp 2000–2001 profitability disappointments rationally drove the collapse |

## Where the claims go beyond the evidence

- **Model calibration is not proof of rationality.** Showing that a plausible parameter value can match an 8.55 market-to-book ratio does not rule out sentiment or limits to arbitrage.
- **Sensitivity to discount rates.** Convex valuation formulas explode as the discount rate approaches the expected growth rate, making peak calibrations fragile to small equity-premium assumptions.
- **Index-level aggregation.** Treating the Nasdaq Composite as a representative firm hides cross-sectional dispersion between profitable hardware incumbents and unprofitable internet startups.

## Use in this repo

- **Frames `IYW`'s full 26-year record.** `IYW` launched on May 15, 2000, two months after the March 10, 2000 Nasdaq peak. Its early drawdown and subsequent volatility spikes reflect the same uncertainty-valuation link that Pástor and Veronesi model.
- **Connects to existing literature.** Complements `docs/literature/technological-revolutions-stock-prices.md` (Pástor and Veronesi, 2009) and `docs/literature/implied-equity-duration.md`.
- **Motivates volatility and rate-regime filters.** Technology multiples expand when discount rates are low and collapse when profitability or rate uncertainty spikes. Trend and rate-regime rules on `IYW` test whether exiting high-uncertainty regimes limits drawdowns.
