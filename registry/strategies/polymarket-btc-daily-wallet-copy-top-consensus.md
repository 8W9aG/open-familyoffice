# Buy a side of Polymarket's daily Bitcoin market when three of the top 20 wallets agree

Draw `draw-1231220032`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-consensus`. This thesis was written before any code or any test.

## In brief

- **Claim:** Agreement among three of the top 20 wallets (`t > 0`) beats bills where `t >= 3.0` traded too rarely.
- **Rule:** Each hour, buy a side at 5c to 95c with 5% of capital when at least 3 top-20 wallets bought it over 24 hours with none opposing.
- **Result:** Sharpe -0.75 and -16.3% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 41.4%; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, when at least 3 of the 20 most skilled wallets (`t > 0` over at least 25 settled markets) buy one side of an open market on net over the last 24 hours, and none of the 20 buy the other side, a taker who buys that side at 5c to 95c and holds it to resolution earns more than the three-month Treasury bill rate after fees and tax.

## What failed before, and what this changes

`polymarket-btc-daily-wallet-copy-consensus` required at least 3 wallets with a t-statistic of 3.0 or more (`t_min: 3.0`) to agree on one side over the last 24 hours, with none on the other side. It was the only pure follower in the `polymarket-btc-daily-wallet-copy-top` family to beat bills: it earned +7.9% a year against bills' +4.0% a year, with a Sharpe ratio of +0.61, a maximum drawdown of 6.3%, and 38 wins in 49 settled positions (+2.6% a dollar, t = 0.3). By comparison, following any net buy by the top 20 wallets (`polymarket-btc-daily-wallet-copy-top`, `window: 1`, `agree: 1`) lost 20.9% a year over 503 filled orders, and the hashed control (`polymarket-btc-daily-wallet-copy-random`) lost 5.7% a year.

Yet `polymarket-btc-daily-wallet-copy-consensus` was rejected:

- **Too few trades and too late a start.** Because the daily Bitcoin series settles one market a day, almost no wallets reached `t >= 3.0` over the first year. The rule did not fill its first position until 30 May 2026 — more than 14 months into the 21-month sample — leaving only 49 filled orders across 52 in-market days (3.5% time in market).
- **Insufficient power.** With 49 bets in 7 months, its monthly excess Sharpe ratio over bills missed the 10% one-sided threshold (p = 0.2278 over 22 months), and its deflated Sharpe ratio over the family's 7 trials was 0.149 against the 0.95 bar.

This revision makes one change: it replaces the fixed `t_min: 3.0` cut with the **top 20 eligible wallets by skill above 0** (`top: 20`, `skill_rank`), the same leader pool used by `polymarket-btc-daily-wallet-copy-top`. That pool populates as soon as 25 markets settle (around mid-April 2025) instead of waiting 14 months for three wallets to clear `t >= 3.0`. Every other parameter of `polymarket-btc-daily-wallet-copy-consensus` — `min_markets: 25`, `agree: 3`, `window: 24`, price band 5c to 95c, 5% stake, taker execution in the next hour, hold to resolution — stays unchanged.

## The mechanism

In `papers/polymarket-wallet-copy/`, skill persists in rank across the 643 daily Bitcoin markets: across 20 non-overlapping 30-day cut-offs, the top decile of eligible wallets lost 0.6% a market while the bottom decile lost 15.4% (a +14.8 point spread, t = 2.1), and deciles 2 through 8 lost 10% to 16%. A single wallet in the top 20 still trades on noise or short-lived speed advantages that decay within an hour (-7.0% a dollar at a one-hour delay, t = -3.6). Requiring at least three of the top 20 wallets to buy the same side on net over 24 hours, with none of the other top 20 wallets taking the opposite side, filters out idiosyncratic single-wallet noise and selects markets where independent skilled traders share a directional view that persists over hours.

Who loses to it: the retail and lower-decile takers (deciles 1 to 8 in `papers/polymarket-wallet-copy/`, who lose 10% to 16% a market) and passive liquidity providers whose quotes lag when multiple skilled wallets converge on the same side.

Why it may fail, known before this test:

- **Speed decay still applies.** Even when three top-20 wallets agree within 24 hours, the hourly copier still enters in the next hour as a taker after the leaders' trades have moved the price, and pays Polymarket's taker fee on markets listed from 5 March 2026 onward.
- **Lower average skill than `t >= 3.0`.** Relaxing from `t >= 3.0` to the top 20 wallets with `t > 0` admits wallets with weaker statistical evidence of skill, especially early in the sample when the eligible pool is small.
- **Favourite bias.** In `polymarket-btc-daily-wallet-copy-consensus`, 38 of 49 bets won (+2.6% a dollar), indicating the rule mostly bought favourites with small upside per win and large loss per miss. A few sharp Bitcoin reversals can erase months of small gains.
- **Eight-trial family bar.** This is the eighth trial in the `polymarket-btc-daily-wallet-copy-top` family, so the deflated Sharpe ratio bar is steep.

## Sources

- **Main source:** Reichenbach, F., & Walther, M. (2026). *Testing Market Efficiency and Market Selection: Evidence from Prediction Markets*. SSRN working paper 7745681 (`docs/literature/polymarket-market-selection.md`). Sample end: **2026-04-28**. Published: **2026-12-04**. Source of the 25-market eligibility floor and the wallet skill persistence test.
- Harvey, C. R., & Liu, Y. (2020). *False (and Missed) Discoveries in Financial Economics*. Journal of Finance, 75(5), 2503–2553 (`docs/literature/false-and-missed-discoveries.md`). Argues that a fixed t-statistic threshold such as `t >= 3.0` does not suit every data set; motivates using the top-ranked pool (`top: 20`, `t > 0`) in a single daily series.
- The repository's paper `papers/polymarket-wallet-copy/` and the earlier family member `polymarket-btc-daily-wallet-copy-consensus`, which showed that agreement among skilled wallets beat bills over its short active window while `t_min: 3.0` left the rule idle for the first 14 months.

## Dependency graph

The dependency graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report (`docs/tickers/`) covers it. This rule uses no graph edge.

## Rule and parameters

Each hour on the UTC clock, over all open contracts in `POLYMARKET-BTC-DAILY-WALLETS`:

1. Settle any markets whose payout is known by the decision time, and update each wallet's per-market taker return record.
2. When at least one new market has settled since the last ranking, select the eligible wallets with at least `min_markets = 25` settled markets and rank them by the t-statistic of their per-market return per dollar. Keep the `top = 20` wallets with the highest t-statistic above 0 (`wallet_book.skill_rank`).
3. For each open market, compute each followed wallet's net taker dollars over the last `window = 24` hours (positive for Yes, negative for No).
4. If at least `agree = 3` of the top 20 wallets bought one side on net in the last 24 hours, and 0 of the top 20 wallets bought the opposite side on net, and that side's last traded price is within `[low, high] = [0.05, 0.95]`, place a taker buy order for that side sized at `stake = 0.05` of the bankroll.
5. Buy each market at most once, fill as a taker at the next hour's trades on the same side (paying Polymarket's taker fee), and hold to resolution. Idle cash earns the three-month Treasury bill rate.

Parameters:

- `min_markets: 25`
- `top: 20`
- `agree: 3`
- `window: 24`
- `low: 0.05`
- `high: 0.95`
- `stake: 0.05`

The spec names `family: polymarket-btc-daily-wallet-copy-top` so the deflated Sharpe ratio counts all eight trials of the family. One parameter set is run, with no search. The benchmark is `cash`.

## Expected result and what would refute it

- **Expected result:** Replacing `t_min: 3.0` with the top 20 wallets (`t > 0`) starts trading in spring 2025 instead of May 2026, produces substantially more than 49 filled orders, beats bills after fees and UK tax across both the pre-source window (through `2026-04-28`) and the after-source window (after `2026-04-28`), and improves the excess-return p-value and deflated Sharpe ratio over `polymarket-btc-daily-wallet-copy-consensus`.
- **What would refute it:** The rule loses money against bills over the full sample, loses money in the after-source window after `2026-04-28`, produces a negative mean return per dollar across settled positions, or fails `excess after costs and tax` and `deflated Sharpe ratio` over the 8-trial family.

## Result

I ran `uv run python scripts/backtest.py polymarket-btc-daily-wallet-copy-top-consensus --family --as-of 2026-12-18T18:04:28+00:00`, matching the rest of the `polymarket-btc-daily-wallet-copy-top` family on the 643 days from 16 March 2025 to 18 December 2026 (one trial, no parameter search).

**Verdict: `rejected`. The thesis did not hold.**

| Metric | Strategy (net) | Bills (`cash`) |
| --- | --- | --- |
| Total return | -26.9% | +7.2% |
| Return a year | -16.3% | +4.0% |
| Volatility | 23.1% | 0.0% |
| Sharpe ratio | -0.75 | — |
| Sortino ratio | -0.96 | — |
| Max drawdown | -41.4% | 0.0% |

- **Fills and activity:** Replacing `t_min: 3.0` with `top: 20` (`t > 0`) solved the signal-starvation problem as expected. The rule began trading in late April 2025 rather than May 2026 and filled 129 of 671 orders across 151 in-market periods (12.0% time in market, fees 0.29% of starting capital, 0 sales before settlement), compared with 49 filled orders and 3.5% time in market for `polymarket-btc-daily-wallet-copy-consensus`.
- **Checks:** Passed `look-ahead oracle`, `maximum drawdown` (41.4% against the 50% cap), `position` (129 filled orders), `contract fills`, `risk-free rate`, `tax`, and `after the source`. Failed `excess after costs and tax` (monthly Sharpe over bills -0.2433, one-sided p = 0.8072 over 22 months; per-period gap -0.0433, mean excess -0.052% a period), `deflated Sharpe ratio` (DSR 0.004 against 0.95 over 8 trials), and `StepM`. Warnings: `crisis windows` (none covered) and `tail exponent` (lower tail exponent 1.47 ± 0.26).
- **After the source (Reichenbach and Walther, 2026, sample end 2026-04-28):** The split explains why the rule failed. Before 2026-04-28 (409 periods), the rule had a Sharpe ratio of -1.38 and mean excess of -0.108% a period — the exact early window in which `t_min: 3.0` kept `polymarket-btc-daily-wallet-copy-consensus` out of the market. After 2026-04-28 (234 periods), once the eligible wallet pool had matured, the rule turned positive (Sharpe +0.82, mean excess +0.045% a period), though still below `polymarket-btc-daily-wallet-copy-consensus`'s +1.38 Sharpe in the same window.
- **Family rerun:** Rerunning all eight members of `polymarket-btc-daily-wallet-copy-top` updated every sibling record to 8 trials. No sibling's verdict changed; all eight members remain `rejected`.

**Takeaway:** The `t_min: 3.0` cut in `polymarket-btc-daily-wallet-copy-consensus` was not merely starving a good signal. Early in a single daily series, the top 20 wallets with `t > 0` contain too many noisy winners, so copying their 24-hour consensus lost heavily before April 2026.

## What the unit had to do without

- **Cross-series wallet histories:** Wallet skill is estimated from this single daily Bitcoin series alone, so early rankings rest on few settled markets per wallet.
- **Maker counterparties and sub-hour fills:** The Data API provides taker wallets only, and the hourly replay enters at the next hour's trades after price impact has occurred.
- **Longer history and crisis regimes:** The series spans 643 days from March 2025 to December 2026 and covers no major market crisis.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/polymarket-btc-daily-wallet-copy-top-consensus.yaml`:

- **Polymarket's on-chain fills with the block of each** (free, Polygon indexer of the CTF Exchange): adds each fill's block and both counterparties (makers and takers) so copies can be tested at second-level delays as in Reichenbach and Walther (2026).

## Literature issues

None opened. Both cited papers are already reviewed in `docs/literature/`: Reichenbach and Walther (2026) in `docs/literature/polymarket-market-selection.md` and Harvey and Liu (2020) in `docs/literature/false-and-missed-discoveries.md`.
