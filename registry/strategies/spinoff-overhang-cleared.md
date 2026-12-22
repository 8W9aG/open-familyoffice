# Spin-offs after initial overhang and volatility subside

Built for the `SNDK` deep dive to test whether waiting for post-spin-off parent share overhang and initial volatility to settle improves on the baseline `spin-offs` strategy across 92 Form 10 spin-offs (including `SPINCO-2023554`, `SNDK`).

## In brief

- **Claim:** Delaying spin-off entry until 90 days post-distribution and requiring 21-day volatility below 63-day volatility avoids forced institutional selling and parent overhang drawdowns.
- **Rule:** Monthly, hold Form 10 spin-offs between 90 and 730 calendar days after distribution whose 21-day volatility is below 63-day volatility, inverse-63-day-volatility weighted (25% cap). Idle cash earns bills.
- **Result:** Net Sharpe +0.18 vs. +0.56 for 1/N (2001–2026), annualized return +3.4%, max drawdown −62.0%, DSR 0.52; rejected.

## The claim and mechanism

Cusatis, Miles, and Woolridge (1993) document positive matched-firm returns over 24 to 36 months after tax-free spin-offs. Western Digital's retained 19.9% stake in `SNDK` created discrete secondary-offering overhangs, motivating a calm-volatility entry gate.

## The sources

- Cusatis, P. J., Miles, J. A., and Woolridge, J. R. (1993). Restructuring through spinoffs: The stock market evidence. *Journal of Financial Economics* 33(3), 293–311 (`docs/literature/spinoff-returns.md`).

## The result

`scripts/backtest.py spinoff-overhang-cleared` ran from 2001-10-02 to 2026-12-18 (6,345 periods) with one trial.

**Verdict label: rejected.** Net annualized return was +3.4% (Sharpe +0.18, Sortino +0.25, volatility 18.6%, max drawdown −62.0%, DSR 0.52) against +14.0% a year (Sharpe +0.56, max drawdown −57.6%) for 1/N buy-and-hold.

**What the result means.** Filtering spin-offs by short-over-long volatility cut exposure and missed early post-spin-off rallies (including `SNDK`'s 2025 surge) while failing to reduce maximum drawdown below 1/N. The simpler baseline `spin-offs` (`candidate`, Sharpe 0.47) remains superior.
