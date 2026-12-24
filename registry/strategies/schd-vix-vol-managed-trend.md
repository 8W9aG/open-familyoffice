## In brief

- **Claim:** Volatility-managed trend following on `SCHD` with a VIX ceiling avoids high-volatility tail drawdowns (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `SCHD` at 15% target vol when its 200-day return is positive and `VIXCLS` is below 28, else bills.
- **Result:** +5.64%/yr, Sharpe +0.409, DD −24.73%, DSR 0.939 over 3,612 days; rejected.

## Thesis

`SCHD` displays strong volatility clustering (lag-1 absolute autocorrelation 0.369) and negative daily means during high-VIX regimes. Scaling exposure to 15% target volatility and stepping to bills when `VIXCLS` reaches 28 tests whether volatility timing improves net Sharpe.

## Result

From `2012-08-14` to `2026-12-24` (3,612 trading days), `schd-vix-vol-managed-trend` returned +5.64%/yr at 9.91% volatility (Sharpe +0.409, Sortino +0.557, max drawdown −24.73%, DSR 0.939), earning a `rejected` verdict just shy of the 0.95 DSR bar. It cut max drawdown versus buy-and-hold (−24.73% vs. −33.37%) across 31 trades while invested 73.9% of days, but post-2015 out-of-sample Sharpe dropped to +0.434 vs. +0.912 for buy-and-hold.

## Caveats

- Because `SCHD` recovers quickly from drawdowns (163 trading days after March 2020), stepping out at VIX 28 forfeits sharp rebound gains.
- Realizing gains across 31 exits triggers UK offshore income tax drag on a non-reporting fund.
