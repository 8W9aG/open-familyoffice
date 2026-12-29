# QCOM versus GLD innovation-gold barbell

## In brief

- **Claim:** Pairing high-beta `QCOM` with uncorrelated gold (`GLD`, 0.064 correlation) should slash semiconductor drawdowns while keeping equity upside (`docs/tickers/QCOM.md`).
- **Rule:** Monthly, hold the stronger of `QCOM` or `GLD` by 126-day return when its 200-day return exceeds zero, scaled to 16% target volatility, else bills.
- **Result:** 9.0% a year, Sharpe 0.49, max drawdown -29.9% over 1992-10-02 to 2026-12-28; candidate.

## Thesis

`QCOM` carries a 1.32 `SPY` beta and 86.75% historical drawdown, yet correlates just 0.064 with `GLD`. Pairing a patent-heavy growth equity with physical bullion under a 200-day trend gate tests a low-beta cross-asset barbell.

## Rule

At each monthly rebalance, rank `QCOM` and `GLD` by trailing 126-day return. Hold the stronger asset scaled to a 16% annualized volatility target (63-day window) whenever its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 1992-10-02 to 2026-12-28 (8,618 days), net annual return is 8.95% at 14.84% volatility (Sharpe 0.488, Sortino 0.714), cutting maximum drawdown by nearly two-thirds from -86.75% to -29.87%. Market beta drops to 0.224 (`R^2 = 10.8%`), FF5 plus momentum alpha reaches +4.40% +/- 2.37%, turnover stays low (0.96% daily), and DSR reaches 0.998 for a `candidate` verdict. However, post-2008 out-of-sample Sharpe eases to 0.397 versus 0.662 for 1/N, and it misses StepM and the shared-pool null (`null_p = 0.914`).

## Caveats

`GLD` enters in November 2004, so 1992 to 2004 trades `QCOM` and bills only.
