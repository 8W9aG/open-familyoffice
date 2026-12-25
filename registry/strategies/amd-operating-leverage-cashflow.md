# AMD operating cash-flow margin leverage

## In brief

- **Claim:** Holding `AMD` when operating cash-flow margin expands captures fabless R&D leverage without GAAP amortization noise.
- **Rule:** Hold `AMD` quarterly when `sec-xbrl` `operating_cash_flow / revenue` is positive and exceeds its prior filing, else bills.
- **Result:** Sharpe +0.63 and +20.2% a year, against `AMD`'s +0.94 and +46.8% a year, from 2013 to 2026; candidate.

## Thesis

- **Claim:** Holding `AMD` quarterly only when point-in-time `sec-xbrl` `operating_cash_flow / revenue` is positive and higher than its prior filing clears DSR across 2013–2026.
- **Mechanism:** Chan, Lakonishok, and Sougiannis (2001) show that immediate R&D expensing distorts GAAP earnings for technology firms, while AMD's 2022 Xilinx acquisition added heavy non-cash intangible amortization. Operating cash-flow margin strips out non-cash charges and isolates true fabless operating leverage.
- **Sources:** Chan, Lakonishok, and Sougiannis (2001), *The Stock Market Valuation of Research and Development Expenditures* (`docs/literature/rd-valuation-stock-returns.md`, sample end 1995, published 2001), Novy-Marx (2013), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Quarterly rebalance on `AMD`. Hold `AMD` long when `ratio(filed(operating_cash_flow), filed(revenue))` is positive and strictly above its 1-filing lag; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to clear DSR with lower volatility than unhedged `AMD`. Refuted if annual filing lag fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.990):** Over 2013-04-02 to 2026-12-22 (3,454 bars, 1,693 in market, 49.0% time in market), the rule returned **+20.17%/yr** net of costs and before UK tax at 41.7% volatility (**Sharpe +0.631**, Sortino +0.96, max drawdown **−65.4%**) against buy-and-hold `AMD`'s +46.81%/yr at 59.0% volatility (Sharpe +0.939, max drawdown −65.4%).
- **Thesis evaluation:** Cleared DSR cleanly (0.990) and earned +20.17%/yr while invested less than half the time (49.0%), cutting volatility from 59.0% to 41.7%. Like gross profitability, annual filing frequency limits responsiveness to intra-year drawdowns.
