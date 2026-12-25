# Technology-linked semiconductor leader rotation

## In brief

- **Claim:** Rotating weekly into the top 3 uptrending silicon leaders across `AMD`'s technology-linked peers captures sector leadership at lower volatility.
- **Rule:** Rank `AMD`, `NVDA`, `AVGO`, `INTC`, `MU`, `QCOM`, and `LRCX` weekly by 63-day return; hold top 3 positive names inverse-vol weighted at 25% vol target.
- **Result:** Sharpe +0.43 and +12.2% a year, against the benchmark's +0.65 and +25.1% a year, from 1980 to 2026, with DSR 0.998; candidate.

## Thesis

- **Claim:** Ranking `AMD` and six closely linked semiconductor peers (`NVDA`, `AVGO`, `INTC`, `MU`, `QCOM`, `LRCX`) weekly by 63-day return and holding the top 3 uptrending names inverse-volatility weighted at a 25% volatility target clears DSR across 1980–2026.
- **Mechanism:** Lee, Sun, Wang, and Zhang (2019) and Moskowitz and Grinblatt (1999) show that technological links and industry momentum concentrate returns in current cycle winners. Rotating across the seven-name silicon cohort prevents single-company product misses while volatility targeting caps portfolio risk.
- **Sources:** Lee, Sun, Wang, and Zhang (2019), *Technological links and predictable returns* (`docs/literature/technological-links-returns.md`, sample end 2014, published 2019), Moskowitz and Grinblatt (1999), Moreira and Muir (2017), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance across `[AMD, NVDA, AVGO, INTC, MU, QCOM, LRCX]`. Filter to names with `return(price, 63) > 0`, select the top 3 by 63-day return, weight inversely by 63-day volatility (40% cap), and scale to a 25% annualized volatility target with idle cash in Treasury bills.
- **Expected and refuting result:** Expected to clear DSR and cut volatility and drawdown below 1/N. Refuted if weekly turnover and spread drag fail DSR.

## Result

- **Outcome (`candidate`, DSR 0.999):** Over 1980-06-24 to 2026-12-22 (11,719 bars, 10,296 in market, 87.9% time in market), the rule returned **+13.01%/yr** net of costs and before UK tax at 23.3% volatility (**Sharpe +0.455**, Sortino +0.66, max drawdown **−75.4%**) against 1/N buy-and-hold's +25.12%/yr at 40.9% volatility (Sharpe +0.647, max drawdown −82.0%).
- **Thesis evaluation:** Cleared DSR (0.999) across 46.5 years and cut portfolio volatility nearly in half (23.3% vs. 40.9%) with shallower drawdown (−75.4% vs. −82.0%). However, weekly 63-day top-3 turnover paid heavy spread and UK tax drag compared with passive 1/N survivorship across seven semiconductor winners.
