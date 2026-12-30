# META versus QQQ market-neutral idiosyncratic momentum spread

## In brief

- **Claim:** A monthly market-neutral long-short momentum spread between `META` and `QQQ` isolates `META`'s idiosyncratic ad and capex cycles with zero equity market beta.
- **Rule:** Monthly, rank `META` and `QQQ` by trailing 126-day return, holding the leader long and the laggard short in equal dollar weights against a cash benchmark.
- **Result:** Sharpe +0.10 and +2.3% a year, against bills' +1.9% a year, from 2012 to 2026, with a drawdown of 39%; rejected.

## Thesis

`META` carries a 0.532 daily correlation with `SPY`, leaving large idiosyncratic variance (`docs/tickers/META.md`). A zero-beta long-short spread against `QQQ` tests whether medium-term relative momentum harvests pure idiosyncratic alpha without market exposure (`data_through: 2026-12-29`).

## Test and result

Backtested over 3,538 daily periods from 2012-12-04 to 2026-12-29 (`backtests/meta-qqq-idiosyncratic-spread.json`). The book achieved exact market neutrality (market beta -0.00, up +0.01, down -0.02), but net return was only +2.30% a year at 15.10% volatility (Sharpe +0.104, Sortino +0.151) with a -39.02% maximum drawdown. Both DSR (0.6521) and StepM failed, yielding a **rejected** verdict as abrupt earnings reversals whipsawed the spread.
