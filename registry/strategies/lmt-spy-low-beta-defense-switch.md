## In brief

- **Claim:** Rotating monthly between low-beta `LMT` and `SPY` with an absolute trend gate cuts crisis drawdowns while preserving equity compounding (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `LMT` or `SPY` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.34 against +0.29 for 1/N from 1962 to 2026, with a drawdown of 35% against 95%; candidate.

## Thesis

`LMT` carries a 0.54 Newey-West beta to `SPY` and maintains positive mean daily returns even in turbulent market conditions. Monthly dual momentum tests whether switching between sovereign defense and the broad market harvests regime leadership while avoiding the 1967–1973 and 1998–2000 defense troughs.

## Result

From `1962-11-02` to `2026-12-24` (16,141 trading days), `lmt-spy-low-beta-defense-switch` returned +8.52%/yr at 13.85% volatility (Sharpe +0.339, max drawdown −35.20%, DSR 0.997), earning a `candidate` verdict and passing StepM. It beat `1/N` on full-sample Sharpe (+0.339 vs +0.294) and slashed maximum drawdown by 60.1 percentage points (−35.20% vs −95.31%), though post-2013 OOS trailed `1/N` (+0.541 vs +0.920) during the long S&P 500 bull market.

## Caveats

- Pre-1993 returns reflect standalone pre-merger Lockheed Corporation trend filtering before `SPY` listed.
- Fails `after the source` and `excess after costs and tax` after 2013 because volatility scaling capped bull-market upside.
