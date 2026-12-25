## In brief

- **Claim:** Holding `ASML` only when it outperforms `MCHI` isolates non-China AI demand from export-control shocks (Caldara and Iacoviello, 2022).
- **Rule:** Weekly, hold `ASML` at 25% target vol when `ASML` 126-day return exceeds `MCHI` 126-day return and stays positive; else bills.
- **Result:** +14.08%/yr, Sharpe +0.715, DD −30.65%, DSR 0.997 over 3,828 days; candidate.

## Thesis

U.S. and Dutch export controls on China repeatedly compress `ASML`'s valuation. Requiring `ASML` to beat `MCHI` over 126 trading days tests whether relative decoupling from Chinese equities filters out geopolitical drawdown regimes while preserving AI-driven uptrends.

## Result

From `2011-10-04` to `2026-12-23` (3,828 trading days), `asml-china-decoupling-regime` returned +14.08%/yr at 20.23% volatility (Sharpe +0.715, Sortino +1.029, max drawdown −30.65%, DSR 0.997), earning a `candidate` verdict and the highest full-sample Sharpe in the 10-strategy ASML suite. Across 31 trades (62.9% in market), it cut buy-and-hold `ASML`'s −56.94% drawdown nearly in half while trailing raw buy-and-hold Sharpe (+0.715 vs +0.864). Post-2019 OOS Sharpe remained strong (+0.741 vs +0.803).

## Caveats

- The `2011–2026` sample begins after the 2000–2002 dot-com bust and 2008 financial crisis because `MCHI` launched in 2011.
- Exposure-null (`p = 0.619`) shows the high Sharpe reflects strong post-2011 EUV trend rather than standalone timing alpha.
