## In brief

- **Claim:** Applying a weekly volatility-managed trend filter (`VIXCLS < 25`, 18% target vol) to standalone `LMT` cuts crisis drawdowns and volatility (Moreira and Muir, 2017).
- **Rule:** Weekly, hold `LMT` scaled to 18% target vol when its 126-day return is positive and `VIXCLS < 25`; else bills.
- **Result:** Sharpe +0.49 against +0.54 for buy and hold from 1990 to 2026, with a drawdown of 42% against 70%; candidate.

## Thesis

`LMT` exhibits strong volatility clustering (0.262 lag-1 absolute-return autocorrelation) yet maintains a positive daily mean return (+0.050%) in the most turbulent market condition. Testing a `VIXCLS < 25` cap with 18% volatility targeting measures whether volatility management protects capital or exits `LMT` during conflict-driven rallies.

## Result

From `1990-01-09` to `2026-12-24` (9,309 trading days), `lmt-vix-vol-managed-trend` returned +8.62%/yr at 13.23% volatility (Sharpe +0.493, max drawdown −41.86%, DSR 0.999), earning a `candidate` verdict and passing StepM. It halved `LMT`'s volatility (13.23% vs 25.94%) and cut maximum drawdown by 28.6 percentage points (−41.86% vs −70.43%), posting the highest full-sample Sharpe of all ten `lmt-*` strategies, yet collapsed post-2015 OOS (+0.208 vs +0.604 buy-and-hold) as conflict rallies occurred with `VIXCLS` above 25.

## Caveats

- Pre-2015 Sharpe (+0.929 vs +0.663) drove the full-sample StepM pass; post-2015 OOS Sharpe fell sharply (+0.208 vs +0.604).
- Fails `after the source` and `excess after costs and tax`; capping `VIXCLS` exits `LMT` during geopolitical turbulence when defense stocks often rally.
