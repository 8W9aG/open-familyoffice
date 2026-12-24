## In brief

- **Claim:** Structural divergence between `KO`'s concentrate model and `PEP`'s snack-and-bottling model trends over medium horizons (Jegadeesh and Titman, 1993).
- **Rule:** Weekly, hold `KO` at 20% target vol when 126-day `KO` return beats `PEP` and is positive; else bills.
- **Result:** +5.02%/yr, Sharpe +0.095, DD −37.0%, DSR 0.758 over 13,626 days; rejected.

## Thesis

Although `KO` and `PEP` share a +0.533 daily correlation over 54 years, their business models diverge between pure-play beverage concentrates and integrated snacks-and-bottling. Holding `KO` when it leads `PEP` over 126 trading days tests whether Cola Wars relative leadership persists.

## Result

From `1972-12-05` to `2026-12-23` (13,626 trading days), `ko-pep-relative-momentum` returned +5.02%/yr at 11.0% volatility (Sharpe +0.095, max drawdown −37.0%, DSR 0.758), trailing buy-and-hold `KO` (+10.62%/yr, Sharpe +0.352, max drawdown −68.4%). Out of sample after 1989, Sharpe reached +0.510. It stayed invested 36.6% of days and outperformed its mean-reversion twin (`ko-pep-cola-pairs-reversion`, Sharpe −0.031) by +0.126 Sharpe, yet failed DSR, StepM, and excess-return checks.

## Caveats

- Conditioning on `KO` beating `PEP` sits in bills during stretches when both beverage giants rally together while `PEP` leads slightly.
- Single-name relative strength cuts drawdown roughly in half (−37.0% vs −68.4%) but loses too much absolute compounding to justify timing costs.
