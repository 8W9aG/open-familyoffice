# VGIT VIX-stress flight-to-safety

## In brief

- **Claim:** Intermediate Treasuries rally sharply during equity volatility spikes while lagging bills in calm markets (Baele et al., 2020).
- **Rule:** Monthly rebalance into `VGIT` at 6% target volatility when `VIXCLS` exceeds 20 and trailing 63-day return is positive.
- **Result:** 2.0% a year, Sharpe 0.27, max drawdown -3.4% over 2010-03-02 to 2026-12-28; rejected.

## Thesis

In `docs/tickers/VGIT.md`, `VGIT` averages +0.158% per day in Condition 3 and +0.047% per day in Condition 4 versus +0.002% in Condition 1. Gating `VGIT` on elevated `VIXCLS` tests whether harvesting flight-to-safety episodes beats holding intermediate duration full-time.

## Rule

At each monthly rebalance, check whether FRED `VIXCLS` exceeds 20 and `VGIT`'s trailing 63-day return is positive. Hold `VGIT` scaled by trailing 63-day volatility to a 6% annualized target when both hold, and hold three-month Treasury bills otherwise.

## Results

Over 2010-03-02 to 2026-12-28, net annual return is 2.03% at 1.88% volatility, delivering a 0.270 Sharpe ratio (Sortino 0.401) and cutting maximum drawdown from -16.56% to -3.36%. Time in market is only 15.2%, turnover is 0.47% per day, and FF5 plus momentum alpha is +0.90% +/- 0.41% ($R^2 = 10.5\%$, market beta -0.032). Deflated Sharpe reaches 0.866 (StepM false), so the strategy is rejected.

## Caveats

Monthly rebalancing misses brief intra-month VIX spikes such as the March 2020 shock and exposes the rule to inflationary stress regimes like 2022 where both stocks and bonds fell together.
