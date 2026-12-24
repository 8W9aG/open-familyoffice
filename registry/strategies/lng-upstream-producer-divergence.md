## In brief

- **Claim:** `LNG` outperforming upstream producer `DVN` signals expanding liquefaction toll margins over commodity beta (Ramberg and Parsons, 2012).
- **Rule:** Weekly, hold `LNG` at 25% target vol when 126-day `LNG` return is positive and beats `DVN`; else bills.
- **Result:** +6.32%/yr, Sharpe +0.288, DD −47.5%, DSR 0.949 over 8,104 days; rejected.

## Thesis

Ramberg and Parsons (2012) show that oil and gas prices decouple sharply across regimes. Upstream producers like Devon Energy (`DVN`) absorb unhedged commodity swings, while Cheniere earns fixed take-or-pay tolls on abundant domestic gas. Holding `LNG` when it trends up and outperforms `DVN` over 126 days tests whether toll-collector leadership persists.

## Result

From `1994-10-11` to `2026-12-22` (8,104 trading days), `lng-upstream-producer-divergence` earned +6.32%/yr at 17.6% volatility (Sharpe +0.288, Sortino +0.44, max drawdown −47.5%, DSR 0.949). Post-2010 out-of-sample Sharpe reached +0.599. However, full-sample DSR missed the 0.950 gate by 0.001, and the rule failed StepM and excess-Sharpe checks against buy-and-hold `LNG` (+11.37%/yr, Sharpe +0.510).

## Caveats

- Comparing against Henry Hub futures (`lng-ng-commodity-divergence`) produced a higher Sharpe (+0.479) and passed DSR (0.992) because `DVN` mixes crude oil beta with equity market noise.
- Mean gross exposure was only 26.3%.
