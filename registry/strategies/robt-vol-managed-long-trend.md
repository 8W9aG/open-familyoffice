# ROBT volatility-managed long trend

## In brief

- **Claim:** Volatility-managed trend gating tames `ROBT`'s 25.76% volatility and 44.47% drawdown (Moreira and Muir, 2017).
- **Rule:** Each month hold `ROBT` scaled to a 15% volatility target when trailing 200-day return exceeds zero, else hold T-bills.
- **Result:** +2.59%/yr net, Sharpe +0.05, max drawdown -24.2% versus buy-and-hold Sharpe +0.41 over 2019–2026; rejected.

## Thesis

`ROBT` exhibits strong volatility clustering (`0.214` lag-1 absolute autocorrelation) and a `44.47%` drawdown over `2021–2022` (`docs/tickers/ROBT.md`). Monthly volatility scaling tests whether trend gating improves risk-adjusted returns after `19 bps` spreads.

## Result

Over `2,006` trading days (`2019-01-03` to `2026-12-24`), the strategy failed (`rejected`) with `+2.59%/yr` net, `13.35%` volatility, a `+0.045` net Sharpe ratio, and a `-24.25%` maximum drawdown. It cut buy-and-hold's `-44.49%` drawdown nearly in half and kept cost drag at `15%` of gross Sharpe. However, it lagged buy-and-hold's `+0.409` Sharpe, missed the `0.95` DSR threshold (`0.551`), and posted `-2.94% ± 4.02%` FF5+momentum alpha ($R^2 = 39.7\%$).
