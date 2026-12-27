# Asymmetric Volatility in the Gold Market

**Citation.** Dirk G. Baur (University of Technology Sydney). "Asymmetric Volatility in the Gold Market." *The Journal of Alternative Investments* 14(4), Spring 2012, pages 26–38, published 31 March 2012, DOI `10.3905/jai.2012.14.4.026`. Earlier working paper on SSRN (`10.2139/ssrn.1526389`). Crossref lists no retraction or correction.

**Status.** **used**. The `commodity-etf-vol-target-hourly` thesis (`#3342`) and `AU` gold-mining strategies rely on gold's inverted volatility asymmetry.

**Read.** Read on 27 December 2026 from Crossref metadata and published bibliographic abstracts of the *Journal of Alternative Investments* paper. The journal paywall blocked direct PDF access. Reported numbers below come from verified metadata and published summaries. Exact GJR-GARCH parameter tables and intraday sub-tables remain unverified from the full text.

## Summary

**Claim.** Positive gold return shocks raise subsequent gold volatility more than negative shocks of the same size. This inverted asymmetry is the opposite of the equity leverage effect and reflects gold's safe-haven demand during market stress.

**Method.** The paper estimates asymmetric GJR-GARCH(1,1) conditional-variance models (`sigma_t^2 = omega + alpha * e_{t-1}^2 + gamma * e_{t-1}^2 * I(e_{t-1} < 0) + beta * sigma_{t-1}^2`) on gold returns from 1979 to 2011. Robustness checks vary the gold series (bullion and coins), currency denomination, return frequency, distributional assumptions, and sub-periods across 1979–2011.

**Findings, as the source reports them.**

| Finding | Setting | Reported result |
| --- | --- | --- |
| Volatility asymmetry in gold | GJR-GARCH(1,1), gold returns, 1979–2011 | Negative `gamma`: positive return shocks raise conditional volatility more than negative shocks of equal size |
| Comparison with equities | Standard equity leverage effect | Opposite sign to equities, where negative shocks raise volatility more than positive shocks |
| Robustness across series and currencies | Bullion, gold coins, multiple currencies, 1979–2011 | Inverted asymmetry holds across specifications and sub-periods (exact coefficient tables unverified) |
| Portfolio risk implication | Gold combined with equities under stress | Inverted volatility response can reduce aggregate portfolio variance during equity sell-offs |

## Where the claims go beyond the evidence

- **Paywalled tables limit coefficient checks.** We verified the sample span (1979–2011), model class (GJR-GARCH), and direction of `gamma`. We could not read the exact parameter magnitudes or the intraday and silver-versus-oil tables.
- **No out-of-sample trading test.** The paper estimates in-sample GARCH parameters and discusses portfolio variance. It does not test whether a live volatility-targeting or trend rule improves net risk-adjusted returns after costs.
- **Gold bullion is not a gold miner.** Bullion has no balance-sheet debt or operating costs. A gold mining equity such as `AU` mixes gold's safe-haven demand with corporate equity leverage, so its volatility asymmetry can differ from spot gold.
- **Sample ends in 2011.** The sample closes near the 2011 gold peak and misses the 2013–2015 bear market, the 2020 shock, and the 2024–2026 rally.

## Use in this repo

- **Explains why volatility targeting can underperform on gold.** In `#3342`, `commodity-etf-vol-target-hourly` scaled `GLD`, `SLV`, and `USO` to a 12% volatility target. The harness rejected it because it lagged buy and hold before 2018. When positive gold shocks raise volatility, a volatility target cuts exposure during rallies.
- **Directly informs `AU` strategies.** Gold miners carry roughly 2x exposure to gold (`gold-mining-stock-price-exposure.md`) plus equity crash beta. Testing `AU` volatility-managed trend against `GLD` and `SPY` checks whether equity-side crash volatility outweighs gold's inverted upside volatility.
- **Pairs with crypto volatility asymmetry.** Compare with `asymmetric-volatility-cryptocurrencies.md`, which tests the same inverted asymmetry in digital assets.
- **No protocol change needed.** This review informs strategy design and ticker reports (`docs/tickers/AU.md`) without changing `docs/PROTOCOL.md`.
