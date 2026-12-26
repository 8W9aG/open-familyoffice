# Technological Revolutions and Stock Prices

**Citation.** Ľuboš Pástor (University of Chicago Booth School of Business) and Pietro Veronesi (University of Chicago Booth School of Business). "Technological Revolutions and Stock Prices." *American Economic Review*, Vol. 99, No. 4, September 2009, pp. 1451–1483. DOI: `https://doi.org/10.1257/aer.99.4.1451`. NBER Working Paper No. 11876 (`https://www.nber.org/papers/w11876`). The journal page links no public code archive.

**Status.** **used** — Explains why technology sector valuations surge and then reverse as adoption uncertainty shifts from idiosyncratic to systematic risk. It motivates `docs/tickers/VGT.md`, `vgt-vix-vol-managed-trend`, and `vgt-credit-spread-regime`.

**Read.** Read on 2026-12-27 through the published journal abstract, NBER working-paper summary, and indexed academic summaries. The model mechanism, calibration periods, and qualitative risk-shift results come from those sources. Full simulation tables and proof appendices were not read verbatim.

## Summary

- **Claim.** Stock price booms and busts during technological revolutions can arise rationally without irrational bubbles. As investors learn that a new technology will reach wide adoption, its risk shifts from idiosyncratic to systematic. Rising market beta lifts discount rates and pulls prices down even when adoption succeeds.
- **Method.** The authors build a general equilibrium model with Bayesian learning about the average productivity of a new technology and an irreversible economy-wide adoption decision. They calibrate the model to two historical episodes: U.S. railroads from 1830 to 1861 and the U.S. Internet boom on Nasdaq from 1992 to 2005.
- **Findings, as the source reports them.**

| Metric | Setting | Reported finding |
| --- | --- | --- |
| Early-stage risk | Low adoption probability | Uncertainty stays mostly idiosyncratic, supporting high valuations |
| Late-stage risk | Rising adoption probability | Market beta rises as the new technology affects aggregate wealth |
| Price path | Fast adoption with high initial uncertainty | Hump-shaped price path with peak volatility and beta near the turning point |
| Calibration windows | Railroads (1830–1861) and Nasdaq (1992–2005) | Matches hump-shaped prices and rising cross-sectional volatility |

## Where the claims go beyond the evidence

- **Two historical episodes.** The calibration matches two well-known revolutions, railroads and the 1990s Internet boom. A general equilibrium model tuned to two episodes can fit ex post without proving out-of-sample timing power.
- **No trading rule or out-of-sample test.** The paper explains why beta and volatility peak near turning points. It does not specify an observable real-time threshold for when systematic risk overtakes cash-flow news.
- **No cost or tax analysis.** The model operates in a frictionless equilibrium without bid-ask spreads, taxes, or fund-level concentration caps.

## Use in this repo

- **Explains `VGT`'s regime shifts.** In `docs/tickers/VGT.md`, the U.S. information technology sector combines high long-run returns with sharp multi-year drawdowns whenever discount rates or systematic volatility jump. The shift from idiosyncratic growth narrative to systematic market risk matches `VGT`'s elevated `SPY` beta.
- **Motivates volatility and credit filters.** `vgt-vix-vol-managed-trend` and `vgt-credit-spread-regime` test whether cutting exposure when aggregate market stress rises protects `VGT` without forfeiting its secular compounding.
