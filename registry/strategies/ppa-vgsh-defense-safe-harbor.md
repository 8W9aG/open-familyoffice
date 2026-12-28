# PPA versus VGSH defense safe-harbor barbell

## In brief

- **Claim:** Pairing `PPA` with short-term Treasuries (`VGSH`) should avoid long-bond rate crashes while protecting capital during defense drawdowns (Antonacci, 2014; Berndt, Lustig, and Yeltekin, 2012).
- **Rule:** Monthly dual-momentum switch between `PPA` and `VGSH` using 126-day score, 200-day trend gate, and 12% target volatility.
- **Result:** 8.7% a year, Sharpe 0.65, max drawdown -19.6% over 2006-09-05 to 2026-12-28; candidate.

## Thesis

Long-term Treasuries (`TLT`) carry heavy duration risk during inflationary defense buildups, whereas short-term Treasuries (`VGSH`) preserve principal and collect front-end yield (`docs/tickers/VGSH.md`). Switching monthly between `PPA` and `VGSH` tests whether short-duration sovereign debt dominates long duration as a defense-equity partner.

## Rule

At each monthly rebalance, rank `PPA` and `VGSH` by trailing 126-day return. Hold the stronger asset scaled to 12% annualized volatility when its trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2006-09-05 to 2026-12-28, net annual return is 8.71% at 10.97% volatility, producing a Sharpe ratio of 0.654 versus 0.544 for 1/N buy-and-hold. Maximum drawdown drops almost two-thirds from -57.44% to -19.65%, the shallowest drawdown of all ten `PPA` tests. The strategy clears DSR (0.998) and **passes Romano-Wolf StepM**, though it misses the shared pool (`null_p = 0.149`). FF5 plus momentum alpha reaches +3.80% +/- 2.07% (`32.3%` $R^2$, 0.28 market beta), and post-2013 out-of-sample Sharpe is 0.791 versus 0.798 for 1/N.

## Caveats

`VGSH` launched in November 2009, so the 2006 to 2009 window trades `PPA` and bills only. `PPA` disposals remain subject to U.K. offshore income gain rules even though `VGSH` is an HMRC reporting fund.
