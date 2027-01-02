# BOTZ, GLD, and VGSH crisis-shield barbell

## In brief

- **Claim:** Pairing `BOTZ` with `GLD` and short-term US Treasuries (`VGSH`) under a 126-day trend gate and inverse-volatility weights dampens thematic drawdowns while keeping equity beta low.
- **Rule:** Each month, hold each of `BOTZ`, `GLD`, and `VGSH` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to a 10% volatility target.
- **Result:** Sharpe +0.46 and +4.9% a year, against buy and hold's +8.7% a year, from 2005 to 2026, with a drawdown of 14.0%; candidate.

## The claim

Adding short-dated US Treasuries (`VGSH`) alongside `GLD` and `BOTZ` curbs post-hype thematic drawdowns (Ben-David et al., 2023) without introducing long-bond duration risk.

## The mechanism

Inverse-volatility weighting concentrates capital in low-volatility `VGSH`, allocates a balanced sleeve to `GLD`, and caps `BOTZ` risk, stepping into three-month Treasury bills when any sleeve trends down.

## The sources

- Ben-David, I., Franzoni, F., Kim, B., & Moussawi, R. (2023). Competition for Attention in the ETF Space. *Review of Financial Studies*, 36(3), 987–1042 (`docs/literature/etf-competition-for-attention.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`, `VGSH`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `BOTZ`, `GLD`, and `VGSH`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, drawdown under `15%`, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or drawdown exceeds `20%`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-vgsh-crisis-barbell` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-vgsh-crisis-barbell.json`.

## The result

**Candidate.** Net of costs, the barbell returned `+4.86%` a year at `6.96%` volatility for a Sharpe of `+0.46` (versus buy-and-hold's `+0.55`) while cutting maximum drawdown more than in half from `-29.41%` to `-14.04%`. It cleared DSR (`0.983`) with low equity exposure (`Mkt-RF = +0.062`, `R² = 0.076`, FF5+Mom alpha `+2.53%/yr`), though post-2019 out-of-sample Sharpe lagged (`+0.24` versus `+0.64`) because `VGSH` diluted gold's upside.
