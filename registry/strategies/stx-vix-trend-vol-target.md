# STX VIX regime and trend volatility targeting

## In brief

- **Claim:** Pairing 126-day trend with a `VIXCLS < 30` filter and 25% volatility target tames `STX`'s 88.7% crash risk.
- **Rule:** Hold `STX` weekly at a 25% volatility target when its 126-day return is positive and `VIXCLS < 30`, else bills.
- **Result:** Sharpe +0.495 against `STX`'s +0.574 from 2003 to 2026, slashing max drawdown to 37.2% against 88.9% (DSR 0.992); candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `STX` weekly only when `STX`'s trailing 126-day return is positive and FRED `VIXCLS` is below 30 eliminates catastrophic crisis drawdowns while preserving steady compounding across 2003–2026.
- **Mechanism:** Moreira and Muir (2017) show that scaling down exposure when realized volatility rises improves risk-adjusted returns, and Moskowitz, Ooi, and Pedersen (2012) document time-series trend persistence. `STX` averages 47.24% volatility with heavy fat tails (kurtosis 11.63) and -0.796% mean daily return in high-VIX inverted-curve Condition 3.
- **Sources:** Moreira and Muir (2017), *Volatility-Managed Portfolios* (`docs/literature/volatility-managed-portfolios.md`, sample end 2015, published 2017), Moskowitz, Ooi, and Pedersen (2012), and `docs/tickers/STX.md` (`data_through: 2026-12-21`).
- **Dependency graph:** `scripts/ticker_profile.py STX` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `STX`. When `return(STX, 126) > 0` and `VIXCLS < 30`, hold `STX` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to pass DSR and cut maximum drawdown by more than half. Refuted if exiting above VIX 30 misses post-crash rebounds and leaves DSR below 0.95.

## Result

- **Outcome (`candidate`, DSR 0.992, StepM not passed):** Over 2003-06-17 to 2026-12-21 (5,917 bars, 3,609 in market, 61.0% time in market), the rule returned **+10.52%/yr** net of costs and before UK tax at 20.4% volatility (**Sharpe +0.495**, Sortino +0.71, max drawdown **−37.2%**) against buy-and-hold `STX`'s +19.75%/yr at 47.1% volatility (Sharpe +0.574, max drawdown −88.9%).
- **Thesis evaluation:** Held on drawdown and volatility compression, short of buy-and-hold Sharpe. Across 23.5 years, the rule cut volatility from 47.1% to 20.4% and slashed maximum drawdown from −88.9% to −37.2% while passing DSR at 0.992.
