## In brief

- **Claim:** Monthly dual-momentum rotation between `SPYD` and pure REITs (`VNQ`) isolates whether `SPYD`'s non-REIT dividend basket improves risk-adjusted returns (Plyakha, Uppal, and Vilkov, 2021).
- **Rule:** Monthly, hold the stronger of `SPYD` or `VNQ` by 126-day return at 15% target vol when its 200-day return is positive, else bills.
- **Result:** +3.85%/yr, Sharpe +0.226, DD −38.02%, DSR 0.853 over 5,384 days; rejected.

## Thesis

Because roughly a quarter of `SPYD` sits in Real Estate, `SPYD` correlates at +0.823 with `VNQ`. Rotating monthly between them under a 200-day trend filter tests whether `SPYD`'s Staples, Financials, and Utilities sleeves provide a tradable buffer when REITs sell off.

## Result

From `2005-08-02` to `2026-12-24` (5,384 trading days), `spyd-vnq-reit-income-duel` returned +3.43%/yr at 13.43% volatility (Sharpe +0.194, Sortino +0.260, max drawdown −38.03%, DSR 0.816), earning a `rejected` verdict. Although it halved max drawdown versus 1/N `{SPYD, VNQ}` (−38.03% vs. −73.49%) across 16 trades (71.5% invested), it failed DSR (0.816 < 0.95) and lagged 1/N on return (+3.43% vs. +6.59%/yr) and Sharpe (+0.194 vs. +0.358).

## Caveats

- High daily correlation (+0.823) means both ETFs drop together during rate and liquidity shocks, leaving momentum switching little cross-sectional dispersion to harvest.
- Post-2012 out-of-sample Sharpe (+0.200) trailed static 1/N (+0.536) sharply.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.43% | +3.85% |
| Sharpe ratio, net | +0.194 | +0.226 |
| Maximum drawdown | -38.0% | -38.0% |
| Costs, of capital | 21.8% | 7.8% |
| Deflated Sharpe ratio | 0.816 | 0.853 |

The verdict does not change.
