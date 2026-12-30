# XAR VIX-regime volatility-targeted equity

## In brief

- **Claim:** Gating `XAR` by `VIXCLS < 25` and targeting 16% volatility avoids high-VIX crash regimes that erase defense returns.
- **Rule:** Monthly, hold `XAR` scaled to 16% annualized volatility (63-day window) only when `VIXCLS` sits below 25; hold bills otherwise.
- **Result:** Net +11.37%/yr, Sharpe +0.66, max drawdown -31.48%, DSR 0.995, StepM fail; candidate.

## Thesis

`docs/tickers/XAR.md` (`data_through: 2026-12-29`) shows that `XAR` lost -1.372%/d in Condition 3 and -0.252%/d in Condition 4 at triple normal volatility. Grounded in Moreira and Muir (2017) and [Apergis et al. (2018)](../../docs/literature/geopolitical-risk-defense-volatility.md), stepping to bills when VIX exceeds 25 trims left-tail aviation shocks.

## Result

Net annual return reached +11.37% at 14.81% volatility (+0.663 Sharpe vs +0.703 buy-and-hold), cutting max drawdown from -46.42% to -31.48% and halving market beta to +0.481 (`FF5 + momentum` alpha +4.20% ± 3.19%, `R^2` 0.368). DSR passes (0.995), while StepM fails because monthly rebalancing still catches intra-month VIX spikes. Post-2015 Sharpe is +0.68 versus +0.71.
