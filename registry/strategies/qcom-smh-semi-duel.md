# QCOM versus SMH semiconductor relative-strength duel

## In brief

- **Claim:** Rotating between `QCOM` and `SMH` should capture creative destruction across semiconductors while avoiding single-stock underperformance (Kogan et al., 2017).
- **Rule:** Monthly, hold the stronger of `QCOM` or `SMH` by 126-day return when its 200-day return exceeds zero, scaled to 22% target volatility, else bills.
- **Result:** 12.2% a year, Sharpe 0.57, max drawdown -44.4% over 1992-10-02 to 2026-12-28; candidate.

## Thesis

[Kogan, Papanikolaou, Seru, and Stoffman (2017)](../../docs/literature/technological-innovation-patent-value.md) show that technological breakthroughs reallocate capital rapidly across rivals. Switching monthly between `QCOM` and `SMH` lets the portfolio concentrate in `QCOM` when wireless cycles lead and shift into the broader semiconductor ETF when AI or foundry leaders dominate.

## Rule

At each monthly rebalance, rank `QCOM` and `SMH` by trailing 126-day return. Hold the stronger asset scaled to a 22% annualized volatility target (63-day window) whenever its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 1992-10-02 to 2026-12-28 (8,618 days), net annual return is 12.18% at 20.16% volatility (Sharpe 0.567, Sortino 0.832), halving 1/N buy-and-hold's maximum drawdown (-44.38% versus -88.51%). It clears DSR (1.000) for a `candidate` verdict with +4.46% +/- 2.92% FF5 plus momentum alpha, 0.519 market beta, and 0.752 post-2010 out-of-sample Sharpe (nearly matching 1/N's 0.765 at half the volatility). It does not pass StepM or the shared-pool null (`null_p = 0.738`).

## Caveats

`SMH` enters in 2000, so 1992 to 2000 trades `QCOM` and bills only. `SMH` also holds `QCOM`, creating partial overlap when `SMH` is selected.
