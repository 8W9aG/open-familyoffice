## In brief

- **Claim:** Switching monthly between serial acquirer `PWR` and `SPY` captures infrastructure outperformance while avoiding contractor busts (Fuller, Netter and Stegemoller, 2002).
- **Rule:** Monthly, hold the stronger of `{PWR, SPY}` by 126-day return when 200-day return is positive at 20% target vol; else bills.
- **Result:** +9.98%/yr, Sharpe +0.495, DD −47.30%, DSR 0.998 over 8,321 days; candidate.

## Thesis

Quanta Services scaled into a Fortune 200 platform via private electrical-contractor roll-ups, outperforming `SPY` during grid booms while collapsing 97.07% in 2000–2002. Switching monthly between `PWR` and `SPY` tests whether relative momentum captures the upside while stepping out of contractor busts.

## Result

From `1993-12-02` to `2026-12-23` (8,321 trading days), `pwr-spy-infrastructure-switch` returned +9.98%/yr at 17.87% volatility (Sharpe +0.495, Sortino +0.716, max drawdown −47.30%, DSR 0.998), earning a `candidate` verdict and the highest full-sample Sharpe in the 10-strategy PWR suite. Across just 20 trades (84.0% in market), it cut `1/N`'s −82.73% drawdown by 35.4 percentage points and beat `1/N` post-2000 OOS (+0.575 vs +0.553 over 6,533 days).

## Caveats

- `PWR` enters in 1998, so the first four years hold only `SPY` or Treasury bills.
- Exposure-null (`p = 0.932`) confirms drawdown compression rather than standalone timing alpha drives the result.
