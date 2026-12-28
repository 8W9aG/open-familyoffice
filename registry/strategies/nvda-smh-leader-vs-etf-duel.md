# NVDA versus SMH platform leader and ETF duel

## In brief

- **Claim:** Tests whether switching between the CUDA platform leader and the broad semiconductor basket captures platform dominance while muting single-name risk (Rochet and Tirole, 2003; Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `SMH` using 126-day relative return, 200-day trend gate, and 15% target volatility.
- **Result:** 11.2% a year, Sharpe 0.66, max drawdown -35.7% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

Under [Platform Competition in Two-Sided Markets](../../docs/literature/platform-competition-two-sided-markets.md), Nvidia's CUDA software lock-in supports structurally higher margins than commodity chipmakers, yet single-stock shocks such as Q4 2026 can hit `NVDA` harder than peers. Rotating monthly between `NVDA` and `SMH` tests whether sector diversification beats standalone volatility-managed `NVDA`.

## Rule

At each monthly rebalance, rank `NVDA` and `SMH` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 15% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 11.17% at 15.39% volatility, giving a Sharpe ratio of 0.663 (Sortino 1.013) and a -35.67% maximum drawdown versus 0.719 Sharpe and -84.75% drawdown for 1/N buy-and-hold. Deflated Sharpe ratio is 1.000, but Romano-Wolf StepM does not pass. FF5 plus momentum alpha is +7.27% +/- 2.52% ($R^2 = 28.0\%$, market beta 0.35), and post-2013 out-of-sample Sharpe is 1.326 versus 1.276 for 1/N.

## Caveats

Because `NVDA` and `SMH` share semiconductor cycle risk (and `NVDA` is `SMH`'s largest holding), switching between them adds turnover without true crisis diversification. It trails standalone `nvda-vol-managed-long-trend` (Sharpe 0.663 vs 0.751) and fails exposure-null testing (`p = 0.799`).
