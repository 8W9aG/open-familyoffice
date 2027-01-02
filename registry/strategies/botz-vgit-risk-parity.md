# BOTZ and VGIT Treasury risk parity

## In brief

- **Claim:** Pairing `BOTZ` with intermediate US Treasuries (`VGIT`) under a 126-day trend gate and inverse-volatility weights tests whether sovereign duration alone tames robotics equity drawdowns.
- **Rule:** Each month, hold each of `BOTZ` and `VGIT` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe +0.09 and +1.9% a year, against buy and hold's +4.1% a year, from 2010 to 2026, with a drawdown of 14.8%; rejected.

## The claim

Balancing cyclical robotics equities (`BOTZ`) against intermediate US Treasuries (`VGIT`) under risk-parity sizing (Asness, Frazzini & Pedersen, 2012) should dampen drawdowns and lower equity beta without requiring commodities.

## The mechanism

Inverse-volatility weighting allocates most capital to low-volatility `VGIT` and caps `BOTZ` exposure, stepping into three-month Treasury bills whenever trailing 126-day return turns negative.

## The sources

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- Graetz, G., & Michaels, G. (2018). Robots at Work. *The Review of Economics and Statistics*, 100(5), 753–768 (`docs/literature/robots-at-work.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `BOTZ` and `VGIT`.

## The result expected, and what refutes it

Expected: DSR above `0.95` and net Sharpe above 1/N buy and hold. Refuted if Treasuries without gold fail to clear DSR `0.95` or lag 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-vgit-risk-parity` over `2010-06-02` to `2026-12-31` (`4,172` trading days). Record: `backtests/botz-vgit-risk-parity.json`.

## The result

**Rejected.** Drawdown dropped from `-37.00%` to `-14.77%` with low equity beta (`Mkt-RF = +0.047`, `R² = 0.100`), but net return was only `+1.94%` a year at `4.92%` volatility for a Sharpe of `+0.09` (trailing buy-and-hold's `+0.30`), DSR `0.649`, and FF5+Mom alpha `-0.29%/yr`. Without gold, the 2022–2023 simultaneous stock-bond selloff and flat-yield Treasury whipsaws erased risk-adjusted returns.
