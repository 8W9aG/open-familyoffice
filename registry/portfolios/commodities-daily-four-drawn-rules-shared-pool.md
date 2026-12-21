# Commodity futures, metal ETFs, high-yield bonds and football prices, in a capped shared pool, daily

Draw `draw-1221065558`: a revise draw for a daily portfolio in the futures market, on `commodities-daily-four-drawn-rules-minvar`. This thesis was written before any test.

## What failed in the parent

`commodities-daily-four-drawn-rules-minvar` held four drawn sleeves under `shrunk_min_variance` with a 252-date window: `commodity-futures-restrictive-policy` (quarterly), `metals-etf-weekly-shock-uptrend` (weekly), `hyg-equity-stale-exit` (weekly) and `football-odds-dispersion-named-books` (daily). It was rejected, with a Sharpe ratio over bills of +0.25 a year, a deflated Sharpe ratio of 0.903 over 1 trial, and StepM failing to reject zero alpha.

The parent's write-up shows why it failed:

- **Fixed-sum weights starved the sparse betting sleeve.** Under `shrunk_min_variance`, the four weights sum to 1 on every date. Because the four sleeves had similar annualised volatilities (7% to 9%), minimum variance gave `football-odds-dispersion-named-books` a mean weight of 0.34, `metals-etf-weekly-shock-uptrend` 0.29, `hyg-equity-stale-exit` 0.28 and `commodity-futures-restrictive-policy` 0.09.
- **Idle capital was locked up.** Three of the four sleeves spend most of their time in bills. The football sleeve stakes 1% of its bankroll per match on match days only. The metals sleeve holds a metal in only 7.1% of weeks. The futures sleeve holds futures only during Fed tightening. Scaling the football sleeve down to 0.34 cut its 1% bet stakes to 0.34% of the bankroll, even though its capital sat idle on almost every other day.
- **No mean-return filter.** Because minimum variance ignores expected returns, it gave 29% of the book to the negative-Sharpe metals sleeve and 28% to the low-Sharpe HYG sleeve.

## The claim

Replacing `shrunk_min_variance` with a `shared_pool` capped at 0.25 per sleeve (`1/N`) on the exact same four sleeves raises the portfolio's Sharpe ratio over bills above +0.60 a year and achieves a deflated Sharpe ratio of at least 0.95.

## The mechanism

- **Each sleeve draws capital only when active.** In `shared_pool` (`pooling/sleeve_pool.py`, #3482), each sleeve asks only for the capital its active positions or bets actually use, up to `cap: 0.25`. Idle capital stays in bills.
- **No sleeve crowds out another.** Because four sleeves each capped at 0.25 can ask for at most 1.00 in total, the requests never exceed the budget of 1. `hyg-equity-stale-exit`, which holds HYG almost all the time, is capped at 0.25 and cannot crowd out the other three sleeves.
- **The sparse betting sleeve runs at full natural size.** `football-odds-dispersion-named-books` stakes 1% per qualifying match, so its active exposure on match days is almost always well below 0.25. Under `shared_pool` with `cap: 0.25`, it receives its full 1.0x multiplier instead of 0.34x, nearly tripling its contribution to the book while keeping its natural stake size.
- **The three price sleeves stay bounded.** Each price sleeve still runs at 0.25x whenever it holds a position, and 0 when it sits in bills. Unlike `shrunk_min_variance`, there is no covariance matrix to estimate from sparse overlapping dates, and no warm-up window.
- **Who loses:** the bookmakers whose prices are stale against consensus, the holders of HYG who stay in while it lags equity falls, and sellers of metals after sharp drops. The portfolio adds no edge of its own. It removes the artificial capital dilution imposed on a low-exposure betting sleeve by fixed-sum weights.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: equal-bound `1/N` allocations avoid estimation error from sample covariance matrices.
- The four members' sources, as each member's spec states: Jensen, Johnson and Mercer (2000) (#1957), Kang, Rouwenhorst and Tang (2020) (#1107), Kwan (1996) (#1483) and Kaunitz, Zhong and Kreiner (2017) (#67, closed).
- The shared-pool rule for mixed portfolios (`open_familyoffice/pooling/sleeve_pool.py`, #3482).

No source tests this combination, so the spec has no `source` and there is no `after the source` split. Each member's own after-source check is in its record.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` reports no usable edge into `GLD` in the latest build. The football sleeve bets on match tables with no daily bars, so the graph has no edge into it. The portfolio uses no graph edge.

## The exact rule

- **Members:** the exact four sleeves of `commodities-daily-four-drawn-rules-minvar`:
  - `commodity-futures-restrictive-policy`
  - `football-odds-dispersion-named-books`
  - `hyg-equity-stale-exit`
  - `metals-etf-weekly-shock-uptrend`
- **Weighting:** `shared_pool`, with `cap: 0.25` (equal `1/N` cap across the four sleeves) and the default budget of 1.
- **Horizon:** daily, the finest horizon of the members.
- **Calendar and defaults:** the union of the members' dates, with the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). The benchmark is cash.
- **Family:** this is the second trial in the family of `commodities-daily-four-drawn-rules-minvar`. Portfolio specs cannot yet declare `family` (#1554), so the harness's DSR will count 1 trial rather than 2. That limit is noted upfront.

## Hindsight

The four members are unchanged from the parent draw, so no new member selection was done. The change from `shrunk_min_variance` to `shared_pool` with `cap: 0.25` was motivated by the parent's published result showing that the football sleeve carried the edge while fixed-sum weights cut it to 0.34. This is a second trial in the same family.

## The result expected, and what refutes it

Expected: with the football sleeve running near 1.0x (excess return about +7.2% a year, volatility about 8.2%) and each price sleeve capped at 0.25x (combined excess return near +0.3% a year, combined volatility near 3.4%, near-zero correlation with football), the portfolio should earn about +9% a year against bills' +1.9% with volatility near 9%, a Sharpe ratio over bills near +0.80, a maximum drawdown near 15% to 20%, a deflated Sharpe ratio above 0.95, and a verdict of `paper trade`.

Refuted if the portfolio's Sharpe ratio over bills is at or below +0.60 a year, or if the deflated Sharpe ratio is below 0.95, or if the verdict is `rejected`. The rules will not change after the test, whatever the result.
