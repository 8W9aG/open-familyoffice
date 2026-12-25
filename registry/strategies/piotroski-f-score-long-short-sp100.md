# Piotroski's F-score long-short (8–9 vs 0–1) among cheap S&P 100 stocks

A pre-registered trial for `#811`, from `docs/literature/piotroski-f-score.md`, sharing the `piotroski-f-score-sp100` family (2 trials). All thresholds were taken directly from Piotroski (2000) before running the backtest.

## In brief

- **Claim:** Among cheap stocks (top prior-year book-to-market quintile), going long high F-score (8–9) and short low F-score (0–1) beats cash.
- **Rule:** Each quarter, hold +50% long in cheap S&P 100 members with F-score 8–9 and −50% short in 0–1, else Treasury bills.
- **Result:** 0.0% time in market from 2010 to 2026 because no cheap S&P 100 member scored 0–1 alongside an 8–9 member (+1.6%/yr cash); rejected.

## The rule and pre-registered trial choices

- **Universe:** the 157 S&P 100 tickers of `graham-defensive`, gated by point-in-time `member(sp100) > 0`.
- **Cheap filter and signals:** identical to `piotroski-f-score-sp100` (prior-year top book-to-market quintile `bm_quantile = 0.80`; nine binary `sec-xbrl` signals summed with unit weights from 0 to 9).
- **Portfolio:** `score = difference(piotroski(score) >= $high_score, piotroski(score) <= $low_score)` with `high_score = 8`, `low_score = 1`, and `sizing: {weights: equal, side: long_short}`. Whenever both legs exist, longs receive +50% equal weight and shorts receive −50% equal weight. Whenever either leg is empty, all qualifying scores equal +1 (or all equal −1), so the mean equals the score and the book stays flat in three-month Treasury bills (`DTB3`) instead of taking an unhedged directional bet.
- **Benchmark:** `cash` (three-month Treasury bills, `DTB3`), because the book is dollar-neutral long-short.

## Backtest result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). The strategy never trades, so its returns did not change.

`uv run python scripts/backtest.py piotroski-f-score-sp100 --family --verbose`, from 2010-10-04 to 2026-12-04 (4,068 periods, 2 trials in family): **`rejected`**.

| Metric | Strategy, net | Buy and hold (cash) |
| --- | ---: | ---: |
| Total | +29.6% | +29.6% |
| A year | +1.6% | +1.6% |
| Volatility | 0.2% | 0.2% |
| Sharpe ratio | — | — |
| Sortino ratio | — | — |
| Max drawdown | −0.0% | −0.0% |

- **Key metrics:** costs 0.0% of capital, turnover 0.0% a rebalance, mean gross exposure 0.0%, time in market 0.0%, excess over SPY −0.000456 a period.
- **Checks:** passed `look-ahead oracle`, `risk-free rate`, `tax`, `regulated venues`, `crisis windows`, and `trading speed`. Failed `returns vary` (every period returned the bill rate, leaving no excess variance to test).
- **Warnings:** `survivorship` fired (on 2010-10-04 only 93 of the S&P 100's about 100 members have prices here, so at least 7 are missing), `competitor` fired, and `after the source` fired (all 4,068 periods follow Piotroski's 1996 sample end).
- **Comparison with source and `trading-costs-anomalies.md`:** Piotroski (2000) reported +23.0%/yr long-short (1976–1996) from only 396 low-score (0–1) firm-years out of 14,043 Compustat firm-years (~2.8%, mostly distressed small-caps), and `trading-costs-anomalies.md` reported +0.09%/mo net (t = 0.45) across all US stocks. In the S&P 100 `sec-xbrl` sample from 2012 to 2026, `open-familyoffice piotroski --history` found **0/59 quarters** with any cheap S&P 100 member scoring 0–1 (0.00%/mo, t = 0.00 across all three size terciles).

## Limits and caveats

- **Survivorship bias:** Yahoo Finance omits delisted stocks. Low-score (0–1) firms are more than five times as likely to delist (Piotroski, 2000), so a survivor-biased large-cap universe removes the very distressed companies required to populate the short leg (#830).
- **Large-cap universe:** Testing Piotroski's 0–1 short leg requires a survivor-free small- and mid-cap universe with stock-level short borrow fees (not IBKR's 0.20%/yr general-collateral default).
- **No parameter relaxation (#7):** Widening the short leg from 0–1 to 0–3 or 0–4 to force trades would be a new trial; the paper-fixed thresholds are reported honestly as rejected.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +nan to +nan, and the largest drawdown stays at 0.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
