# AVGO versus QCOM fabless silicon spread

## In brief

- **Claim:** A market-neutral long-short momentum spread between `AVGO` and `QCOM` captures structural divergence between hyperscaler custom silicon and mobile chipmakers with near-zero equity beta.
- **Rule:** Each month, rank `AVGO` and `QCOM` on trailing 63-day return and hold the winner long and the laggard short in equal halves.
- **Result:** Sharpe -0.07 and -1.5% a year, against cash's +1.6% a year, from 2009 to 2026, with a drawdown of 56.9%; rejected.

## The claim

`AVGO` and `QCOM` share fabless semiconductor economics but diverged sharply after their blocked 2018 merger. A long-short pair strips out equity-market beta and tests whether 63-day relative momentum captures those regime shifts.

## The mechanism

Cross-sectional ranking on 63-day return goes long the stronger fabless franchise and short the weaker one in equal weights (Bena & Li, 2014; Macher, 2006).

## The sources

- Bena, J., & Li, K. (2014). Corporate Innovations and Mergers and Acquisitions. *The Journal of Finance*, 69(5), 1923–1960 (`docs/literature/corporate-innovations-ma.md`).
- Macher, J. T. (2006). Technological Development and the Boundaries of the Firm. *Management Science*, 52(6), 826–843 (`docs/literature/semiconductor-firm-boundaries.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `QCOM`.
- Horizon: monthly.
- Score: `return(price, 63)`.
- Sizing: `weights: equal`, `side: long_short`, `top: 1`.
- Benchmark: `cash`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta near `0.00` and positive net Sharpe above cash. Refuted if net Sharpe is below `0.30` or DSR fails `0.95`.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-qcom-silicon-spread`. Record: `backtests/avgo-qcom-silicon-spread.json`.

## The result

**Rejected.** Net of costs, the long-short spread removed equity-market beta (`Mkt-RF = +0.044`, `R² = 0.017`) but suffered severe momentum whipsaws, returning `-1.52%` a year at `18.90%` volatility (Sharpe `-0.07`, drawdown `-56.92%`, DSR `0.392`, FF5+Mom alpha `-1.95%/yr`, OOS Sharpe `+0.01`).
