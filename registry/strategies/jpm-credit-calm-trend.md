# JPM high-yield credit calm trend

## In brief

- **Claim:** Filtering `JPM` trend exposure by calm high-yield credit spreads (`BAMLH0A0HYM2 < 5.0%`) avoids banking credit-cycle drawdowns.
- **Rule:** Each week hold `JPM` scaled to a 15% annualized volatility target when FRED `BAMLH0A0HYM2` sits below 5.0% and trailing 126-day return exceeds zero, holding three-month Treasury bills otherwise.
- **Result:** +11.73%/yr net, Sharpe +0.52, max drawdown -18.4% versus buy-and-hold Sharpe +0.98 over 2023–2026; rejected.

## Thesis

Banking crises are credit events first and equity events second, as reviewed in `docs/literature/bank-size-anomalies.md` and `docs/tickers/JPM.md`. Requiring calm high-yield option-adjusted spreads (`BAMLH0A0HYM2 < 5.0%`) alongside positive 126-day price momentum tests whether credit-market stress warns early enough to protect `JPM` capital.

## Result

The backtest is `rejected` over 767 trading days (`2023-12-05` to `2026-12-24`, constrained by the local `BAMLH0A0HYM2` history window). It returned +11.73%/yr net with 16.21% volatility, a net Sharpe of +0.521, and a -18.40% maximum drawdown, trailing `JPM` buy-and-hold (+27.14%/yr, Sharpe +0.980, -24.46% drawdown). It failed DSR (0.819 vs. 0.95), StepM, excess-after-costs, and post-2005 OOS (+0.80 vs. +1.17), with an FF5+momentum alpha of -3.28% ± 6.64% ($R^2 = 44.9\%$). Costs were minimal (1% of gross Sharpe), but the short credit-calm window provided no crisis test and volatility scaling left money on the table during a strong rally.
