# BTC-USD and GLD real-yield-falling shield

## In brief

- **Claim:** Holding inverse-volatility `BTC-USD` and `GLD` only when 10-year TIPS real yields fall shields capital from monetary tightening cycles.
- **Rule:** Monthly, hold `BTC-USD` and `GLD` inverse-volatility weighted over 63 days at 14% target volatility when `DFII10` is at or below its level 126 days earlier, bills otherwise.
- **Result:** 7.39% a year, 10.55% volatility, Sharpe 0.57, Sortino 0.81, max drawdown -27.43%; candidate.

## Thesis

Both Bitcoin and gold pay zero cash yield, so rising real Treasury yields drove their worst multi-quarter sell-offs in 2022 and 2026Q4 (`docs/tickers/BTC-USD.md`). Stepping into three-month Treasury bills whenever `DFII10` rises over six months should preserve capital during tightening regimes while harvesting uncorrelated upside during easing cycles ([bitcoin-risks-and-returns.md](../../docs/literature/bitcoin-risks-and-returns.md)).

## Result

From `2005-03-02` to `2026-12-30` (`6,795` sessions), the strategy returned 7.39% net per year with 10.55% volatility, a 0.57 Sharpe ratio, and a -27.43% maximum drawdown, compared with 0.75 Sharpe and -82.50% drawdown for buy-and-hold. Market beta stayed at 0.049, Fama-French five-factor plus momentum alpha reached +5.39% per year (SE 2.28%, R² 0.018), and post-2018 out-of-sample Sharpe rose to +1.06 versus +0.82 for the benchmark. It passed DSR (0.996) and drawdown checks, earning `candidate`, while missing StepM and excess-after-costs-and-tax checks.
