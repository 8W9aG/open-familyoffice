# Oil Price Shocks and Stock Market Activity

**Citation.** Perry Sadorsky (York University). "Oil price shocks and stock market activity". *Energy Economics* 21(5), October 1999, pp. 449–469. [doi.org/10.1016/S0140-9883(99)00020-1](https://doi.org/10.1016/S0140-9883(99)00020-1).

**Status.** **Used.** Motivates volatility-managed and regime-filtered equity exposure on `XOM` in `docs/tickers/XOM.md` and `xom-vix-trend-vol-target`.

**Read.** Read on 2026-12-24 from the published abstract and RePEc summary. The publisher gates the full journal PDF, so individual VAR impulse-response tables were not inspected verbatim.

## Summary

**Claim.** Oil prices and oil price volatility both play major roles in affecting U.S. real stock returns. After 1986, oil price movements explain more forecast-error variance in real stock returns than short-term interest rates.

**Method.**

- **Unrestricted VAR.** Estimates a monthly Vector Autoregression over January 1947 to April 1996 using industrial production, interest rates, real oil prices, and real stock returns.
- **GARCH oil volatility.** Extracts conditional oil price volatility to test whether energy volatility shocks independently depress equity returns.
- **Subsample and asymmetry tests.** Splits the sample at 1986 and compares positive versus negative oil price shocks.

**Findings, as the source reports them.**

| Metric | Reported figure | Notes |
| --- | --- | --- |
| Sample period | Jan 1947 to Apr 1996 | Monthly U.S. macroeconomic and equity series |
| Oil volatility shocks | Negative equity effect | Higher energy volatility depresses real stock returns |
| Post-1986 variance share | Exceeds interest rates | Oil explains more return variance than short rates |
| Shock symmetry | Asymmetric | Positive and negative oil shocks elicit different responses |

## Where the claims go beyond the evidence

- **No structural shock separation:** Unlike Kilian and Park (2009), an unrestricted VAR does not separate demand-driven oil rallies from supply-driven spikes.
- **Aggregate market series:** The paper tests broad U.S. stock returns rather than individual energy equities. For oil producers, higher crude prices lift earnings while higher volatility hurts risk appetite.
- **In-sample break date:** Splitting at 1986 follows the known collapse of OPEC pricing power rather than an out-of-sample breakpoint test.

## Use in this repo

- **Volatility-regime risk control:** `XOM` exhibits strong volatility clustering (lag-1 absolute autocorrelation 0.254) and suffers its worst drawdowns during volatility spikes. Sadorsky's oil-volatility channel motivates `xom-vix-trend-vol-target`.
- **Interest-rate contrast:** Supports testing whether macro rate and volatility regimes dominate raw oil levels for `XOM` in `xom-inflation-rate-regime` and `docs/tickers/XOM.md`.
