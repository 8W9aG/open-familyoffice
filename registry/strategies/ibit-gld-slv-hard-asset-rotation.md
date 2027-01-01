# IBIT, GLD, SLV, and VGIT dual-momentum hard-asset rotation

## In brief

- **Claim:** Rotating into the top two trending sleeves among `IBIT`, `GLD`, `SLV`, and `VGIT` captures hard-asset momentum while stepping out of crypto redemptions.
- **Rule:** Each month, rank `IBIT`, `GLD`, `SLV`, and `VGIT` on trailing 126-day return and hold the top two with positive trend, weighted inversely by 63-day volatility at a 12% target.
- **Result:** Sharpe +0.38 and +5.4% a year, against buy and hold's +8.1% a year, from 2005 to 2026, with a drawdown of 36.0%; candidate.

## The claim

Dual momentum across four non-equity sleeves (`IBIT`, `GLD`, `SLV`, `VGIT`) combines relative-strength leadership with an absolute trend gate to rotate between digital gold, precious metals, and Treasuries.

## The mechanism

When institutional ETF inflows push `IBIT` into leadership (2024–2025), the top-two rank captures crypto upside; when outflows reverse `IBIT`'s trend (2026), capital rotates into `GLD`, `SLV`, or `VGIT`.

## The sources

- Antonacci, G. (2014). *Dual Momentum Investing*. McGraw-Hill.
- Liu, Y., & Tsyvinski, A. (2021). Risks and Returns of Cryptocurrency. *Review of Financial Studies*, 34(6), 2689–2727 (`docs/literature/bitcoin-risks-and-returns.md`).
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`, `SLV`, `VGIT`.
- Horizon: monthly.
- Score: `return(price, 126)`; filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `top: 2`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `IBIT`, `GLD`, `SLV`, and `VGIT`.

## The result expected, and what refutes it

Expected: higher Sharpe than 1/N buy and hold with low `Mkt-RF`. Refuted if silver (`SLV`) whipsaws inflate drawdown and drag net Sharpe below 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-slv-hard-asset-rotation` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/ibit-gld-slv-hard-asset-rotation.json`.

## The result

**Candidate.** Net of costs, the rotation returned `+5.35%` a year at `10.3%` volatility for a Sharpe of `+0.38` (slightly trailing buy-and-hold's `+0.41`) and a `-35.96%` maximum drawdown driven by historical silver whipsaws. It passed DSR with low equity beta (`Mkt-RF = +0.045`, `R² = 0.029`, FF5+Mom alpha `+3.47%/yr`), though it did not pass StepM.
