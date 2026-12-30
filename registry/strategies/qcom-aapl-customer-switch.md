# QCOM versus AAPL customer-supplier switch

## In brief

- **Claim:** Switching between `QCOM` and its largest customer `AAPL` should capture handset supply-chain momentum while cutting single-name customer-loss drawdowns (Cohen and Frazzini, 2008).
- **Rule:** Monthly, hold the stronger of `QCOM` or `AAPL` by 126-day return when its 200-day return exceeds zero, scaled to 20% target volatility, else bills.
- **Result:** 14.1% a year, Sharpe 0.58, max drawdown -36.9% over 1981-10-02 to 2026-12-28; candidate.

## Thesis

[Cohen and Frazzini (2008)](../../docs/literature/economic-links-predictable-returns.md) document predictable return transmission between linked customers and suppliers. Pairing `QCOM` with its largest handset customer `AAPL` lets the portfolio rotate into whichever side of the wireless value chain holds pricing power and retreat to bills during joint drawdowns.

## Rule

At each monthly rebalance, rank `QCOM` and `AAPL` by trailing 126-day return. Hold the stronger stock scaled to a 20% annualized volatility target (63-day window) whenever its trailing 200-day return exceeds zero, else hold three-month Treasury bills.

## Results

Over 1981-10-02 to 2026-12-28 (11,400 days), net annual return is 14.15% at 19.39% volatility (Sharpe 0.581, Sortino 0.855) with -36.88% maximum drawdown versus -77.49% for 1/N buy-and-hold. This is the strongest strategy in the `QCOM` suite: it clears DSR (1.000), **passes Romano-Wolf StepM**, earns +5.16% +/- 2.55% FF5 plus momentum alpha (market beta 0.497, `R^2 = 23.9%`), keeps turnover low (0.91% daily), and delivers 0.766 post-2004 out-of-sample Sharpe. It earns `candidate` but misses the shared-pool exposure null (`null_p = 0.510`).

## Caveats

`QCOM` enters in December 1991, so 1981 to 1991 trades `AAPL` and bills only. Both stocks are long-lived survivors, and both carry high exposure to global smartphone demand.
