## In brief

- **Claim:** Switching monthly between electronic broker `IBKR` and bulge-bracket bank `GS` captures leadership shifts between automated brokerage and Wall Street capital markets (Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `IBKR` or `GS` by 126-day return when its 200-day return is positive, scaled to 20% target vol; else bills.
- **Result:** +7.39%/yr, Sharpe +0.392, DD -61.70%, DSR 0.979 over 6,745 days; candidate.

## Thesis

`IBKR` runs a software-automated execution and margin franchise at a 78% pre-tax margin, while `GS` relies on institutional advisory, trading, and prime brokerage. Monthly dual momentum tests whether rotating between the two models improves on equal-weight ownership across financial cycles.

## Result

From `2000-03-02` to `2026-12-24` (6,745 trading days), `ibkr-gs-electronic-vs-bulge-bracket` returned +7.39%/yr at 18.77% volatility (Sharpe +0.392, Sortino +0.553, max drawdown −61.70%, DSR 0.979), earning a `candidate` verdict. Across 20 trades (70.7% time in market), it shaved 7.1 percentage points off `1/N`'s −68.79% drawdown, but trailed `1/N` Sharpe (+0.392 vs +0.483; post-2013 OOS +0.613 vs +0.832).

## Caveats

- Pre-2007 returns reflect `GS` alone before `IBKR` listed.
- Fails StepM, `excess after costs and tax`, and exposure null (`p = 0.734`).
