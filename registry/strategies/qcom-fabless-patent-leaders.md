# QCOM fabless patent-leaders rotation

## In brief

- **Claim:** Rotating into the top two patent-intensive semiconductor leaders should harvest innovation-driven return persistence (Hirshleifer et al., 2013; Kogan et al., 2017).
- **Rule:** Weekly, hold the top 2 of `[QCOM, AVGO, NVDA, AMD, TXN, INTC]` with positive 126-day return, inverse-63-day-vol weighted (55% cap), at 22% target volatility.
- **Result:** 11.1% a year, Sharpe 0.40, max drawdown -61.4% over 1972-12-05 to 2026-12-28; candidate.

## Thesis

[Hirshleifer, Hsu, and Li (2013)](../../docs/literature/innovative-efficiency-stock-returns.md) and [Kogan et al. (2017)](../../docs/literature/technological-innovation-patent-value.md) show that innovation leaders draw capital away from lagging rivals. Ranking six major semiconductor patent holders weekly tests whether price momentum captures those leadership waves around `QCOM`.

## Rule

At each weekly rebalance, rank `QCOM`, `AVGO`, `NVDA`, `AMD`, `TXN`, and `INTC` by trailing 126-day return. Hold up to the top 2 with positive 126-day returns weighted inversely by 63-day volatility (55% cap), scaled to 22% target volatility, with idle cash in bills.

## Results

Over 1972-12-05 to 2026-12-28 (13,628 days), net annual return is 11.12% at 20.15% volatility (Sharpe 0.398, Sortino 0.582, max drawdown -61.40% versus -81.16% 1/N). It clears DSR (0.998) for a `candidate` verdict with +4.09% +/- 2.40% FF5 plus momentum alpha, and surges to a 0.998 post-2008 out-of-sample Sharpe across 4,524 days as `NVDA` and `AVGO` join the basket. It fails StepM and the shared-pool null (`null_p = 0.939`).

## Caveats

All six semiconductor issuers are long-lived survivors, and pre-1991 history covers only `TXN`, `INTC`, and `AMD` before `QCOM`, `NVDA`, and `AVGO` list.
