# PPA volatility-managed long trend

## In brief

- **Claim:** Volatility scaling plus a 200-day trend filter should tame `PPA` drawdowns given strong volatility clustering (Moreira and Muir, 2017; Apergis et al., 2018).
- **Rule:** Hold `PPA` monthly at 15% target volatility when trailing 200-day return is positive, and hold three-month Treasury bills otherwise.
- **Result:** 7.7% a year, Sharpe 0.48, max drawdown -39.9% over 2006-09-05 to 2026-12-28; candidate.

## Thesis

`PPA` shows persistent volatility clustering (`0.269` lag-1 and `0.273` lag-5 absolute-return autocorrelation) and suffered a `-57.37%` drawdown in 2007 to 2009 (`docs/tickers/PPA.md`). Scaling exposure inversely to trailing 63-day volatility tests whether risk-managed trend following improves risk-adjusted returns over buy-and-hold.

## Rule

At each monthly rebalance, compute `PPA` trailing 200-day return and 63-day realized volatility. Hold `PPA` scaled to 15% annualized volatility when trailing 200-day return exceeds zero, and hold three-month Treasury bills otherwise.

## Results

Over 2006-09-05 to 2026-12-28, net annual return is 7.68% at 14.23% volatility, giving a Sharpe ratio of 0.484 versus 0.622 for buy-and-hold. Maximum drawdown drops from -57.44% to -39.89%, and the strategy clears DSR (0.985) as a candidate. It fails StepM and shared-pool checks (`null_p = 0.923`), with FF5 plus momentum alpha of +1.04% +/- 2.43% (`46.3%` $R^2$) and post-2015 out-of-sample Sharpe of 0.618 versus 0.836 for buy-and-hold.

## Caveats

Monthly trend filtering exits late during sudden shocks such as COVID-19 and lags buy-and-hold during fast recoveries. `PPA` is not an HMRC reporting fund, so U.K. disposal gains face offshore income gain taxation.
