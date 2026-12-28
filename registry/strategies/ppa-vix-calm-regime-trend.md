# PPA calm-VIX regime trend

## In brief

- **Claim:** Gating `PPA` on calm implied volatility (`VIXCLS < 25`) should avoid its negative-return, high-volatility stress regimes (Moskowitz, Ooi, and Pedersen, 2012).
- **Rule:** Hold `PPA` monthly at 15% target volatility when `VIXCLS < 25` and trailing 200-day return is positive, and hold Treasury bills otherwise.
- **Result:** 8.7% a year, Sharpe 0.59, max drawdown -30.5% over 2006-09-05 to 2026-12-28; candidate.

## Thesis

Across 21.2 years of `PPA` history, calm-VIX regimes drove all cumulative returns while high-VIX regimes lost money (`-0.579%/d` in Condition 3 and `-0.093%/d` in Condition 4) at more than double the volatility (`docs/tickers/PPA.md`). Adding a `VIXCLS < 25` gate tests whether avoiding stress clusters outperforms pure trend following.

## Rule

At each monthly rebalance, check whether `FRED VIXCLS` sits below 25 and `PPA` trailing 200-day return exceeds zero. Hold `PPA` scaled to 15% annualized volatility when both hold, and hold three-month Treasury bills otherwise.

## Results

Over 2006-09-05 to 2026-12-28, net annual return is 8.73% at 12.83% volatility, giving a Sharpe ratio of 0.587 versus 0.622 for buy-and-hold. Maximum drawdown falls nearly in half from -57.44% to -30.46%, the best standalone risk reduction in the ten-strategy suite. It clears DSR (0.996) as a candidate, misses StepM and the shared pool (`null_p = 0.706`), posts FF5 plus momentum alpha of +3.37% +/- 2.38% (`34.4%` $R^2$), and records post-2009 out-of-sample Sharpe of 0.706 versus 0.835.

## Caveats

The VIX filter exits on monthly boundaries, so intramonth volatility spikes still hit returns before rebalance. U.K. investors also face non-reporting offshore income gain taxation on `PPA` disposals.
