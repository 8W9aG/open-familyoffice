# NVDA versus GLD silicon-and-gold barbell

## In brief

- **Claim:** Near-zero daily correlation (`0.062`) lets gold absorb capital during semiconductor busts while preserving upside in AI compute cycles (Antonacci, 2014).
- **Rule:** Monthly dual-momentum switch between `NVDA` and `GLD` using 126-day relative return, 200-day trend gate, and 12% target volatility.
- **Result:** 11.0% a year, Sharpe 0.76, max drawdown -25.3% over 1999-12-02 to 2026-12-24; candidate.

## Thesis

`NVDA` suffers severe multi-year equity drawdowns (-89.72% in 2002, -40.62% in Q4 2026) yet correlates at only 0.062 with `GLD` (`docs/tickers/NVDA.md`). Pairing high-beta silicon growth with a non-equity real asset under Antonacci (2014) dual momentum tests whether switching into gold cuts tail losses without forfeiting risk-adjusted returns.

## Rule

At each monthly rebalance, rank `NVDA` and `GLD` by trailing 126-day return. Hold the stronger asset if its trailing 200-day return is positive, scaled by trailing 63-day volatility to a 12% annualized target, and hold three-month Treasury bills otherwise.

## Results

Over 1999-12-02 to 2026-12-24, net annual return is 10.95% at 12.60% volatility, producing the highest Sharpe ratio (0.758, Sortino 1.171) and shallowest maximum drawdown (-25.29%) across all ten `nvda-*` strategies. It beats 1/N buy-and-hold on Sharpe (0.758 vs 0.715) and slashes maximum drawdown from -89.72% to -25.29%. Deflated Sharpe ratio is 1.000, Romano-Wolf StepM passes at 10% FWER, FF5 plus momentum alpha is +8.03% +/- 2.20% ($R^2 = 16.7\%$, market beta 0.20), and post-2013 out-of-sample Sharpe is 1.499 versus 1.231 for 1/N.

## Caveats

Because `GLD` launched in November 2004, the first five years of the backtest trade only `NVDA` and Treasury bills. Exposure-null testing does not clear the 0.05 threshold, so the strategy remains outside the shared pool.
