# XAR versus PPA equal-weight and cap-weight defense duel

## In brief

- **Claim:** Rotating between modified equal-weight `XAR` and cap-weight `PPA` captures mid-cap aerospace expansions while shifting to mega-cap primes during rate-tightening stress.
- **Rule:** Monthly, hold the 126-day momentum leader between `XAR` and `PPA` at 16% target volatility (63-day window) if positive; hold bills otherwise.
- **Result:** Net +9.09%/yr, Sharpe +0.58, max drawdown -24.10%, DSR 0.996, StepM pass; candidate.

## Thesis

Grounded in [Plyakha, Uppal, and Vilkov (2021)](../../docs/literature/equal-or-value-weighting.md), [Willenbrock (2011)](../../docs/literature/diversification-return-portfolio-rebalancing.md), and `docs/tickers/XAR.md` (`data_through: 2026-12-29`), equal-weighted `XAR` outperforms during mid-cap aerospace cycles while cap-weighted `PPA` loses less during rate shocks (-18.37% vs -27.55% in 2022). Dual momentum switches cleanly between both weightings.

## Result

Net annual return reached +9.09% at 13.27% volatility (+0.582 Sharpe vs +0.574 buy-and-hold), cutting max drawdown by more than half from -57.44% to -24.10% at +0.349 market beta (`FF5 + momentum` alpha +4.07% ± 2.42%). Both DSR (0.996) and StepM pass. After 2015-12-31, Sharpe rises to +0.82 against the benchmark's +0.77.
