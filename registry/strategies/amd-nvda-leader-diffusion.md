# AMD timed by Nvidia GPU-leader diffusion

## In brief

- **Claim:** Gating volatility-targeted `AMD` exposure on GPU market leader `NVDA`'s 21-day relative trend captures intra-industry information diffusion.
- **Rule:** Hold `AMD` weekly at a 25% volatility target when `NVDA`'s 21-day return is positive and beats `SPY`, else bills.
- **Result:** Sharpe +0.40 against `AMD`'s +0.51 from 1999 to 2026, with a drawdown of 42.5% against 96.6%; candidate.

## Thesis

- **Claim:** Holding 25% volatility-targeted `AMD` weekly only when GPU leader `NVDA` posts a positive 21-day return ahead of `SPY` clears DSR and reduces crash risk across 1999–2026.
- **Mechanism:** Hou (2007) demonstrates that large industry leaders lead smaller rivals via slow intra-industry information diffusion, especially around negative shocks. `NVDA` anchors AI and discrete GPU demand while `AMD` is the primary merchant challenger (daily correlation 0.542 in 2025–2026, 0.481 full history).
- **Sources:** Hou (2007), *Industry Information Diffusion and the Lead-Lag Effect in Stock Returns* (`docs/literature/industry-information-diffusion.md`, sample end 2001, published 2007), Lee, Sun, Wang, and Zhang (2019), and `docs/tickers/AMD.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py AMD` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Weekly rebalance on `AMD`. When `return(NVDA, 21) > 0` and `return(NVDA, 21) > return(SPY, 21)`, hold `AMD` scaled to a 25% annualized volatility target (63-day window); otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to clear DSR and cut maximum drawdown sharply. Refuted if 21-day turnover or `NVDA`-idiosyncratic noise fails DSR.

## Result

- **Outcome (`candidate`, DSR 0.982):** Over 1999-03-02 to 2026-12-22 (6,997 bars, 3,727 in market, 53.3% time in market), the rule returned **+8.16%/yr** net of costs and before UK tax at 18.8% volatility (**Sharpe +0.396**, Sortino +0.60, max drawdown **−42.5%**) against buy-and-hold `AMD`'s +15.23%/yr at 62.3% volatility (Sharpe +0.505, max drawdown −96.6%).
- **Thesis evaluation:** Passed DSR (0.982) and cut maximum drawdown by 54.1 percentage points (−42.5% vs. −96.6%) with less than a third of `AMD`'s volatility (18.8% vs. 62.3%), though faster 21-day turnover against AMD's 27.63 bp spread proxy trailed 63-day `SMH` sector momentum.
