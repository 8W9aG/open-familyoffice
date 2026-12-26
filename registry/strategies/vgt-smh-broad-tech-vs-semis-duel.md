## In brief

- **Claim:** Switching monthly between broad IT (`VGT`) and pure-play semiconductors (`SMH`, 0.881 daily correlation) harvests cyclical leadership between chipmakers and software-hardware platforms (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `SMH` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** Sharpe +0.45 against +0.52 for 1/N from 2001 to 2026, with a drawdown of 39% against 68%; candidate.

## Thesis

Semiconductors account for roughly 38% of `VGT`, and both `VGT` and `SMH` hold HMRC approved offshore reporting-fund status. Monthly dual momentum tests whether rotating between the diversified IT basket and its highest-beta hardware engine improves net risk-adjusted returns after spreads and UK tax.

## Result

From `2001-04-03` to `2026-12-24` (6,471 trading days), `vgt-smh-broad-tech-vs-semis-duel` returned +7.85%/yr at 17.46% volatility (Sharpe +0.450, max drawdown −39.15%, DSR 0.989), earning a `candidate` verdict without passing StepM. It cut maximum drawdown by 28.4 percentage points (−39.15% vs −67.52%), yet lagged `1/N` on annual return (+7.85% vs +12.92%) and Sharpe both pre-2013 (+0.152 vs +0.269) and post-2013 OOS (+0.877 vs +1.034; exposure null `p = 0.870`).

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax`.
- High daily correlation (0.881) causes monthly rotation to chase semiconductor spikes just before cyclical drawdowns.
