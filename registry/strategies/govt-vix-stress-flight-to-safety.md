# GOVT VIX-stress flight-to-safety

## In brief

- **Claim:** Holding `GOVT` only during equity-volatility spikes should isolate its +0.184%/day flight-to-safety payoff (Baele, Bekaert, Inghelbrecht, and Wei, 2020).
- **Rule:** Monthly gate holding `GOVT` at 6% target volatility when `VIXCLS` exceeds 20 and trailing 63-day return is positive, else bills.
- **Result:** 1.5% a year, Sharpe -0.17, max drawdown -4.9% over 2012-06-04 to 2026-12-28; rejected.

## Thesis

In `docs/tickers/GOVT.md`, high-VIX steep-curve days (Condition 3) average +0.184% a day, echoing [Flights to Safety](../../docs/literature/flights-to-safety.md). Gating `GOVT` on `VIXCLS > 20` and positive 63-day momentum tests whether monthly rebalancing can harvest crisis rallies without holding bonds during calm markets.

## Rule

At each monthly rebalance, hold `GOVT` scaled to 6% target volatility whenever FRED `VIXCLS` exceeds 20 and `GOVT`'s trailing 63-day return is positive. Hold three-month Treasury bills otherwise.

## Results

Over 2012-06-04 to 2026-12-28, net annual return is 1.49% at 1.76% volatility (Sharpe -0.172 versus -0.223 buy-and-hold), with a shallow -4.86% maximum drawdown and only 9.3% time in market. Post-2015 out-of-sample Sharpe reaches 1.030, but full-sample DSR (0.256), StepM, and the exposure null (`null_p = 0.790`) all fail, so the strategy is **rejected**.

## Caveats

Monthly rebalancing misses short intraday flight-to-safety spikes that reverse before month end. `GOVT` is not an HMRC reporting fund.
