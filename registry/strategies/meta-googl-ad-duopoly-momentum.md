# META and GOOGL digital-advertising duopoly momentum

## In brief

- **Claim:** Rotating into the stronger 126-day performer between `META` and `GOOGL` with an absolute-trend cash filter captures digital-advertising leadership shifts at lower drawdown.
- **Rule:** Monthly, hold the higher 126-day performer of `META` and `GOOGL` if its 126-day return is positive, scaled to a 20% volatility target, holding three-month bills otherwise.
- **Result:** Sharpe +0.76 and +15.2% a year, against 1/N's +21.9% a year (Sharpe +0.76), from 2005 to 2026, with a drawdown of 39%; candidate.

## Thesis

Privacy shocks (Goldfarb & Tucker, 2011), platform-ranking shifts (Rochet & Tirole, 2003), and capex waves periodically rotate leadership between Meta and Alphabet. Dual-momentum rotation with volatility scaling should capture the winner and sit in bills when both weaken (`data_through: 2026-12-29`).

## Test and result

Backtested over 5,492 daily periods from 2005-03-02 to 2026-12-29 (`backtests/meta-googl-ad-duopoly-momentum.json`). Net return reached +15.25% a year at 19.35% volatility (Sharpe +0.756 vs 1/N's +0.752, Sortino +1.099), cutting maximum drawdown from -65.29% to -38.64% at a market beta of +0.46. Both DSR (0.9998) and StepM passed, earning a **candidate** verdict. After 2009-12-31, Sharpe was +0.73 against 1/N's +0.81.
