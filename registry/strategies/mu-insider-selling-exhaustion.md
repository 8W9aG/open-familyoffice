# Micron insider-selling exhaustion filter

## In brief

- **Claim:** Holding `MU` monthly only when Form 4 insider selling slows avoids cyclical distribution peaks.
- **Rule:** Hold `MU` when 63-day mean insider sales do not exceed 252-day mean or buys occur, else bills.
- **Result:** Sharpe +0.21 against `MU`'s +0.62 from 2007 to 2026, with a drawdown of 85.8% against 87.9%; rejected.

## Thesis

- **Claim:** Holding `MU` monthly only when trailing 63-day Form 4 insider share sales stay at or below their trailing 252-day quarterly pace (or when insiders record open-market purchases) avoids insider-distribution peaks and beats buy-and-hold `MU` on risk-adjusted return.
- **Mechanism:** Lakonishok and Lee (2001) show insider trading carries long-horizon valuation information. Because `MU` insiders rarely buy in the open market (zero buys from 2020 to 2025), surges in Form 4 selling relative to their own trailing baseline act as a proxy for management viewing shares as richly priced.
- **Sources:** Lakonishok and Lee (2001), *Are Insider Trades Informative?*, *Review of Financial Studies* 14(1), 79–111 (sample end 1995, published 2001), and `docs/tickers/MU.md` (`data_through: 2026-12-22`).
- **Dependency graph:** `scripts/ticker_profile.py MU` reports no usable edge in the latest build; this rule uses no graph edge.
- **Rule:** Monthly rebalance on `MU`. Hold `MU` 100% long when `mean(insider(sells), 63) <= mean(insider(sells), 252)` or `sum(insider(buys), 63) > 0`; otherwise hold three-month Treasury bills.
- **Expected and refuting result:** Expected to trim cyclical peak drawdowns and lift net Sharpe over `MU`. Refuted if routine 10b5-1 sales trigger false exits during strong uptrends, leaving net Sharpe below `MU`.

## Result

- **Outcome (`rejected`, DSR 0.832):** Over 2007-02-02 to 2026-12-22 (5,004 bars, 2,906 in market), the rule returned **+1.0%/yr** net of costs and before UK tax at 46.6% volatility (**Sharpe +0.22**, max drawdown **−85.8%**) against `MU`'s +23.0%/yr (Sharpe +0.62, max drawdown −87.9%).
- **Thesis evaluation:** Refuted. Routine Rule 10b5-1 executive sales accelerated precisely during `MU`'s strongest bull runs, kicking the strategy into bills during uptrends while keeping it invested during busts.
- **Proxy limits:** Aggregate `sec-insiders` mixes scheduled 10b5-1 plans with discretionary sales (`wanted`).
