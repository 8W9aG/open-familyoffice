## In brief

- **Claim:** Monthly dual-momentum rotation between equal-weight high-dividend `SPYD` and cap-weight `SPY` captures style shifts between mega-cap growth and dividend value (Plyakha, Uppal, and Vilkov, 2021).
- **Rule:** Monthly, hold the stronger of `SPYD` or `SPY` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +6.65%/yr, Sharpe +0.405, DD −35.59%, DSR 0.990 over 8,322 days; candidate.

## Thesis

Equal-weighting 80 high-yielding S&P 500 stocks tilts `SPYD` toward value and smaller index constituents (+0.758 correlation with `SPY`). Switching monthly into the 126-day leader under a 200-day trend filter tests whether momentum captures multi-year swings like 2016, 2022, and 2026 without surrendering market returns.

## Result

From `1993-12-02` to `2026-12-24` (8,322 trading days), `spyd-spy-equal-weight-dividend-switch` returned +6.65%/yr at 12.73% volatility (Sharpe +0.405, Sortino +0.554, max drawdown −35.59%, DSR 0.990), earning a `candidate` verdict. Across 21 trades (79.0% time in market), it cut max drawdown by nearly 20 percentage points versus 1/N (−35.59% vs. −55.40%), but lagged 1/N on return (+6.65% vs. +9.53%/yr) and post-2012 out-of-sample Sharpe (+0.534 vs. +0.853).

## Caveats

- Because `SPYD` launched in October 2015, the first 22 years of the backtest evaluate `SPY` trend-following alone before `SPYD` joins the pair.
- Post-2012 out-of-sample Sharpe (+0.534) trailed static 1/N (+0.853) as volatility scaling and cash exits missed V-shaped rebounds.
