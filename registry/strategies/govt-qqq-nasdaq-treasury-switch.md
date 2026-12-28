# GOVT versus QQQ Nasdaq safe-harbor switch

## In brief

- **Claim:** Pairing `QQQ` with `GOVT` should slash Nasdaq crash drawdowns while stepping into bills when both equities and bonds fall (Antonacci, 2014).
- **Rule:** Monthly dual-momentum holding the stronger of `QQQ` or `GOVT` by 126-day return when its 200-day return exceeds zero, at 12% target volatility.
- **Result:** 5.6% a year, Sharpe 0.38, max drawdown -27.6% over 2000-01-04 to 2026-12-28; candidate.

## Thesis

Long-duration growth equities (`QQQ`) suffered an 83% dot-com crash and a sharp 2022 drawdown (`docs/tickers/GOVT.md`). Combining `QQQ` and `GOVT` with a 200-day trend gate tests whether core Treasuries plus a bill fallback improve Nasdaq risk-adjusted returns.

## Rule

At each monthly rebalance, rank `QQQ` and `GOVT` by trailing 126-day return. Hold the stronger fund scaled to 12% target volatility when its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 2000-01-04 to 2026-12-28, net annual return is 5.62% at 11.61% volatility, raising Sharpe from 0.283 (1/N buy-and-hold) to 0.380 and cutting maximum drawdown by two-thirds from -82.96% to -27.62%. The strategy clears DSR (0.976) and **passes Romano-Wolf StepM**, earning **candidate** status, though it misses the shared pool (`null_p = 0.568`) and trails 1/N post-2013 (0.622 versus 0.928). FF5 plus momentum alpha is +0.51% +/- 1.53% (0.36 market beta).

## Caveats

`GOVT` enters in 2012, so the 2000 to 2012 window trades `QQQ` and bills only. `GOVT` is not an HMRC reporting fund.
