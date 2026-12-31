# XME volatility-managed trend following

## In brief

- **Claim:** Applying a 200-day trend filter and 15% volatility targeting to `XME` alone aims to rescue its super-cycle drawdown and Sharpe.
- **Rule:** Monthly hold `XME` when its 200-day return is positive, scaled by 63-day realized volatility to a 15% target.
- **Result:** 2007-05-02 to 2026-12-30: +1.04%/yr, 11.88% vol, Sharpe +0.02, max drawdown -38.86%; rejected.

## Thesis

Grounded in Brennan and Schwartz (1985), Cuddington and Jerrett (2008), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Given `XME`'s `38.23%` volatility, strong volatility clustering (lag-5 absolute-return autocorrelation `0.271`), and `-85.94%` historical crash, single-asset trend and volatility scaling should sharply reduce tail losses.

## Evidence

Over 4,948 bars (`2007-05-02` to `2026-12-30`), the rule cut max drawdown by more than half (`-38.86%` vs `-86.16%` buy-and-hold) and lowered market beta to `+0.238 ± 0.024` (mean gross exposure `0.29`, `57.8%` in market). Yet violent whipsaws across `XME`'s decade-long bear market crushed net return to `+1.04%/yr` (`11.88%` volatility, Sharpe `+0.02` vs `+0.23` buy-and-hold, alpha `-2.31% ± 2.39%`). Both DSR (`0.527` vs `0.95`) and StepM failed decisively.

## Next

Keep `xme-vol-managed-trend` rejected: volatility-managed trend alone cannot rescue a single cyclical asset with a 9.5-year bear market and near-zero raw return autocorrelation.
