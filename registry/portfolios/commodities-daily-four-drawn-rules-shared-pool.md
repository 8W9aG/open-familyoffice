# Commodity futures, metal ETFs, high-yield bonds and football prices, in a capped shared pool, daily

Draw `draw-1221065558`: a revise draw for a daily portfolio in the futures market, on `commodities-daily-four-drawn-rules-minvar`. This thesis was written before any test.

## In brief

- **Claim:** Replacing shrunk minimum variance with a 0.25-capped shared pool on the same four sleeves raises the Sharpe ratio over bills above +0.60.
- **Rule:** Hold the four drawn sleeves in one shared pool capped at 0.25 per sleeve, with idle capital in bills.
- **Result:** Sharpe +0.84 and +9.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 18%; paper trade.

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

The spec does not set `chosen_by_results` (#5044). All four members were taken as drawn in the parent, and three of the four were rejected alone. Only the weighting changed.

## The result expected, and what refutes it

Expected: with the football sleeve running near 1.0x (excess return about +7.2% a year, volatility about 8.2%) and each price sleeve capped at 0.25x (combined excess return near +0.3% a year, combined volatility near 3.4%, near-zero correlation with football), the portfolio should earn about +9% a year against bills' +1.9% with volatility near 9%, a Sharpe ratio over bills near +0.80, a maximum drawdown near 15% to 20%, a deflated Sharpe ratio above 0.95, and a verdict of `paper trade`.

Refuted if the portfolio's Sharpe ratio over bills is at or below +0.60 a year, or if the deflated Sharpe ratio is below 0.95, or if the verdict is `rejected`. The rules will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --betting commodities-daily-four-drawn-rules-shared-pool`, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed` and `pooling/sleeve_pool.py`). The run has 11,677 periods from 2000-10-03 to 2026-12-18, about 446 periods a year. It placed 856 bets and 838 trades. The benchmark is cash.

**Verdict label: paper trade.** The thesis held on every condition.

| Metric (net of costs) | Shared pool (`cap: 0.25`) | Parent (`shrunk_min_variance`) | Bills (`DTB3`) |
| --- | ---: | ---: | ---: |
| Return a year | +9.6% | +3.2% | +1.9% |
| Total return | +998.5% | +128.7% | +63.4% |
| Volatility a year | 8.9% | 5.8% | 0.1% |
| Sharpe ratio over bills | +0.84 | +0.25 | |
| Sortino ratio | +1.60 | +0.39 | |
| Maximum drawdown | −17.7% | −16.1% | 0.0% |
| Mean gross exposure | 30.1% | 17.5% | |
| Deflated Sharpe ratio | 1.000 | 0.903 | |

Each member's capital usage, return contribution and risk share in the shared pool:

| Member | Capital used | Return contribution (a period) | Share of risk |
| --- | ---: | ---: | ---: |
| `commodity-futures-restrictive-policy` | 9.3% | +0.000023 | 5.2% |
| `football-odds-dispersion-named-books` | 0.2% | +0.000192 | 83.8% |
| `hyg-equity-stale-exit` | 19.1% | +0.000014 | 6.6% |
| `metals-etf-weekly-shock-uptrend` | 1.6% | +0.000005 | 4.4% |

- **The thesis held.** The Sharpe ratio over bills rose from +0.25 to +0.84, well above the +0.60 threshold and close to the +0.80 expected. The deflated Sharpe ratio is 1.000 (0.999992 over 1 trial), and StepM rejects zero alpha at the 10% family-wise level.
- **No crowding out occurred.** The pool never scaled down a request (`pool scaled down: 0`). Mean gross exposure was 30.1%, with 69.9% of capital earning bills on average.
- **The betting sleeve drove the result.** `football-odds-dispersion-named-books` used only 0.16% of capital on average but supplied 81.9% of return contributions and 83.8% of total risk. Its Sharpe ratio over bills on the book's calendar is +0.87 (+0.0414 a period), slightly above the combined pool's +0.84 (+0.0406 a period). The three price sleeves add modest diversification without matching the football sleeve's Sharpe ratio.
- **Other checks.** The look-ahead oracle, excess after costs and tax (+0.040579 Sharpe a period, +0.000172 mean excess a period), maximum drawdown (17.7% against the 50% cap) and position check all pass. The football sleeve's own betting checks match its standalone record: closing line value is +10.0% (88.0% beating the closing line) and ROI is +22.0% against −8.0% for price-matched random bets, while its log and Brier scores remain worse than closing odds. Those diagnostic checks do not decide the portfolio verdict.
- **Paper.** [Idle Capital and One Engine](../../papers/commodities-daily-four-drawn-rules-shared-pool/README.md) studies this result (#3781). Counted over bills, the football sleeve gives 94% of the return. The 81.9% above counts each sleeve's bill return too. The pool does not beat the football sleeve alone. With the bets cut to the market's maximum price, its Sharpe ratio over bills is +0.50.

## What it had to do without

- **Family DSR counting (#1554).** Portfolio specs cannot yet declare `family`, so the harness reports DSR over 1 trial rather than 2. Given the z-score behind DSR 0.999992, a two-trial count would still stay far above 0.95.
- **Same member limits as the parent.** The football sleeve uses football-data's named bookmakers' odds with no quote timestamps, and the futures sleeve uses Yahoo's continuous front months with back-adjusted rolls (#464).
- **Single-source concentration.** Even though all four drawn sleeves stay in the pool, 83.8% of risk comes from `football-odds-dispersion-named-books`. Any live account limits or stale-quote slippage on bookmakers would hit most of the return.

## Literature

All cited sources are already covered in `docs/literature/` or open issues: DeMiguel, Garlappi and Uppal (2009) in `docs/literature/optimal-versus-naive-diversification.md`, Jensen, Johnson and Mercer (2000) #1957, Kang, Rouwenhorst and Tang (2020) #1107, Kwan (1996) #1483 and Kaunitz, Zhong and Kreiner (2017) #67. No new literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.2316 to 0.2159, with a one-sided p-value of 0.0002. The cost is small because most of the return comes from bets, which are exempt. The verdict is still "paper trade". The returns in the record and in the text above stay before tax.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-21, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | paper trade | paper trade |
| Return a year, net | +9.49% | +9.51% |
| Sharpe ratio, net | +0.834 | +0.836 |
| Maximum drawdown | -17.8% | -17.8% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

The verdict does not change.
