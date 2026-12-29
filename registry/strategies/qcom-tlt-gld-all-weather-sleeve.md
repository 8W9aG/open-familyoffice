# QCOM-GLD-TLT all-weather innovation sleeve

## In brief

- **Claim:** Combining `QCOM` with near-zero-correlation `GLD` and `TLT` should produce a low-beta, low-volatility growth sleeve (`docs/tickers/QCOM.md`; Moreira and Muir, 2017).
- **Rule:** Monthly, hold up to the top 2 of `[QCOM, GLD, TLT]` with positive 126-day return, inverse-63-day-vol weighted (60% cap), at 15% target volatility.
- **Result:** 7.0% a year, Sharpe 0.41, max drawdown -41.8% over 1992-07-02 to 2026-12-28; candidate.

## Thesis

`QCOM` correlates 0.005 with `AGG` and 0.064 with `GLD`. Combining `QCOM` with long Treasuries (`TLT`) and gold (`GLD`) under inverse-volatility weighting and a 126-day trend gate tests an all-weather sleeve anchored by a single semiconductor innovator.

## Rule

At each monthly rebalance, rank `QCOM`, `GLD`, and `TLT` by trailing 126-day return. Hold up to the top 2 assets with positive 126-day returns weighted inversely by 63-day volatility (60% cap), scaled to 15% target volatility, with idle cash in bills.

## Results

Over 1992-07-02 to 2026-12-28 (8,682 days), net annual return is 7.04% at 12.14% volatility (Sharpe 0.410, Sortino 0.598), cutting 1/N maximum drawdown from -86.17% to -41.84% with just 0.133 market beta (`R^2 = 8.6%`). It clears DSR (0.992) for a `candidate` verdict with +3.42% +/- 1.99% FF5 plus momentum alpha. Post-2008 out-of-sample Sharpe drops to 0.261 versus 0.644 for 1/N as `TLT`'s 2022–2023 bond bear market weighed on multi-asset trend switches, and it misses StepM and the shared-pool null (`null_p = 0.970`).

## Caveats

`TLT` enters in 2002 and `GLD` in 2004, so the first decade trades `QCOM` and bills only.
