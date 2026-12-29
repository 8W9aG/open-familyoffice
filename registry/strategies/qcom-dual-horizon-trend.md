# QCOM dual-horizon trend breakout

## In brief

- **Claim:** Requiring both 63-day and 200-day returns to be positive should capture `QCOM`'s multi-quarter rallies while sidestepping semiconductor busts (Moskowitz et al., 2012).
- **Rule:** Daily, hold `QCOM` unlevered when both trailing 63-day and 200-day returns exceed zero, else hold three-month Treasury bills.
- **Result:** 7.4% a year, Sharpe 0.30, max drawdown -84.2% over 1992-10-01 to 2026-12-28; candidate.

## Thesis

Long-horizon time-series momentum ([Moskowitz, Ooi, and Pedersen, 2012](../../docs/literature/time-series-momentum.md)) and persistent profitability shifts ([Hirshleifer, Hsu, and Li, 2018](../../docs/literature/innovative-originality-stock-returns.md)) suggest requiring intermediate and long-term trend confirmation on `QCOM` without volatility-scaling away right-tail rallies.

## Rule

Each trading day, hold `QCOM` at 100% weight when both trailing 63-day and 200-day returns exceed zero, and hold three-month Treasury bills otherwise.

## Results

Over 1992-10-01 to 2026-12-28 (8,619 days), net annual return is 7.36% at 30.70% volatility (Sharpe 0.295, Sortino 0.458), trailing buy-and-hold (19.49% a year, Sharpe 0.570). The rule clears DSR (0.958) for a `candidate` verdict with +5.73% +/- 5.08% FF5 plus momentum alpha, but fails StepM and the exposure null (`null_p = 0.725`). Daily whipsaws drove 4.29% daily turnover and failed to contain the dot-com crash (-84.18% maximum drawdown versus -86.75% buy-and-hold).

## Caveats

Daily binary gating around zero return triggers heavy whipsaw turnover (4.29% per day) and still leaves the portfolio exposed to an 84% drawdown.
