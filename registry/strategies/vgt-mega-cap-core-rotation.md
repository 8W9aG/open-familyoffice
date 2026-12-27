## In brief

- **Claim:** Rotating monthly across the top two performers among `VGT` and its three ~45% core holdings (`AAPL`, `MSFT`, `NVDA`) harvests mega-cap leadership while capping single-stock crashes (Gabaix and Koijen, 2021; Antonacci, 2014).
- **Rule:** Monthly, hold the top two of `VGT`, `AAPL`, `MSFT`, and `NVDA` by 126-day return when their 200-day return is positive, equally weighted and scaled to 20% target vol; else bills.
- **Result:** Sharpe +0.80 against +0.67 for 1/N from 1981 to 2026, with a drawdown of 43% against 77%; candidate.

## Thesis

Apple, Microsoft, and Nvidia together represent roughly 45% of `VGT` under MSCI 25/50 capping rules. Holding the top two qualifying tickers among `VGT` and its three dominant constituents tests whether cross-sectional momentum captures inelastic mega-cap inflows while cutting the severe drawdowns of an unconstrained static basket.

## Result

From `1981-10-02` to `2026-12-24` (11,399 trading days), `vgt-mega-cap-core-rotation` returned +18.99%/yr at 19.93% volatility (Sharpe +0.797, max drawdown −43.18%, DSR 1.000), earning a `candidate` verdict and passing StepM. It beat `1/N` on Sharpe full-sample (+0.797 vs +0.671), pre-2013 (+0.889 vs +0.841), and post-2013 OOS (+1.224 vs +1.151), while cutting maximum drawdown by 33.7 percentage points (−43.18% vs −76.89%).

## Caveats

- Fails `excess after costs and tax` and `after the source` on mean excess return because 20% volatility targeting trims raw return (+18.99%/yr vs +24.33% for `1/N`).
- Pre-2004 history rotates among `AAPL`, `MSFT`, and `NVDA` before `VGT` launched, benefiting from hindsight selection of the 2026 top-three mega-cap survivors.
