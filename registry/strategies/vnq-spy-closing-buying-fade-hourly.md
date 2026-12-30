# Leave the fund that is bought into the close, REITs or stocks, hourly

Draw `draw-1230052216`: a revise draw for an hourly strategy in the real estate market. It revises `equity-etf-closing-half-hour-periodicity`, as trial 3 of that family. This thesis was written before any test of the rule.

## What failed in `equity-etf-closing-half-hour-periodicity`

- **The first unit** held six equity ETFs, `VNQ` among them, from 15:30 to 16:00 each day, by the sign of each fund's closing half-hours of the last 20 days. It earned 0.52 bp a day before costs, less than one quoted spread. It was `rejected`.
- **The second trial,** `vnq-closing-half-hour-votes-hourly`, mended the cost. It held `VNQ` for weeks while more of its last 40 closing half-hours rose than fell. It was `rejected` too: `VNQ` earned less in the held hours than in the others, before any cost.

Two faults are left, and this revision addresses both:

- **Both units read a fund alone.** The source sorts stocks against each other. A fund's own closing half-hour holds the move of the whole market, which says nothing about buying in that fund. So this rule reads `VNQ`'s closing half-hour against that of `SPY`.
- **The second trial followed the buying.** Its own thesis named the reason not to: funds with large inflows do worse later. So this rule steps away from the fund that is bought.

## The claim

When `VNQ` has beaten `SPY` in clearly more than half of the last 40 closing half-hours, steady buying into the close has pushed REITs too high against stocks, and they lag `SPY` until the buying has passed. The mirror image holds for `SPY`. So a book that leaves the fund that is bought, and holds both when neither is, has a higher Sharpe ratio after costs than the two funds in equal shares.

## The mechanism

- **Who buys.** Index funds, allocators and funds that rebalance to the closing price trade at the close. When money moves into one sector for weeks, that sector beats the market in the closing half-hour for weeks.
- **Why it reverses.** Such buyers trade because they have money to place, not because they know something. Brown, Davies and Ringgenberg find that funds with large creations earn less in the months after than funds with large redemptions. The late buyers pay, and a holder who can wait earns it.
- **Why votes.** One closing half-hour in a crash can outweigh a month of ordinary ones. A count reads how steady the buying is.
- **Why it may fail.** The closing half-hour is a noisy sign of flow, and most of it is news. The two funds are close to each other, with a correlation near 0.74, so the gain from choosing between them is small. A flow can also last longer than the count.

## The sources

- **The idea:** the record and write-up of `vnq-closing-half-hour-votes-hourly`, which end on 2026-12-24. They found that `VNQ` earned 0.99 bp an hour less in the held hours than in the others, and named the opposite rule as a possible trial 3.
- **The mechanism:** Brown, Davies and Ringgenberg (2021), "ETF arbitrage, non-fundamental demand, and return predictability", *Review of Finance* 25(4), 937–972, `docs/literature/etf-arbitrage-non-fundamental-demand.md`. It sorts funds against each other by creations and redemptions, not by closing prices. The page gives no sample end.
- **The pattern:** Heston, Korajczyk and Sadka (2010), `docs/literature/intraday-periodicity.md`, the family's source. It finds that a stock's return in a half-hour, against other stocks, repeats for up to 40 trading days.

**What was known before the test.** This idea carries hindsight, and the test can't remove it. The sign was suggested by trial 2, on the same bars of `VNQ` that this test uses. So the spec gives `sample_end: 2026-12-24`, and no span after it exists yet. Two things are new: the reading against `SPY`, and the holding in `SPY`. `vnq-lags-spy-selloff-switch-hourly` also moved between the two funds, after one day's gap, and was `rejected`.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). `SPY` has no report. The rule reads the prices of the two funds only, and uses no edge.

## The exact rule

- **Tickers:** `VNQ` and `SPY`, on the hourly bars of their registered source, Alpha Vantage.
- **Closing bar:** a bar whose next bar starts before 10:00 New York time (`open_end: 10`), as in trial 2. That is the last bar of each session, also on an early close.
- **Votes for a fund:** over the last 280 bars (`month: 280`, 40 sessions), the closing bars in which it beat the other fund, less those in which it trailed it. The votes of `SPY` are those of `VNQ` with the sign changed.
- **Bought:** a fund counts as bought once its votes are above 5 (`open: 5`), until they are at or below 0 (`close: 0`). The state also ends when the votes were last above 5 more than 280 bars ago (`hold: 280`).
- **Hold:** each fund that isn't bought, in equal shares. So the book holds both funds in ordinary times, and one of them while the other is bought. Both can't be bought at once.
- **Size:** half of the book (`gross: 0.5`), with the rest in three-month Treasury bills. Both funds lost more than half of their value from 2007 to 2009. So a full book would break the harness's 50% cap on drawdown whether or not the claim is true. Half size changes the Sharpe ratio little.
- **Buffer:** a held share trades only when it is more than a tenth of its size from its target (`buffer: 0.1`), so drift doesn't cost a trade each hour.
- **Benchmark:** the default, the two funds in equal shares.
- The window, both lines and the hold are those of trial 2. No other value was tried.

## The result expected, and what refutes it

Expected: one of the funds is bought in 40% to 80% of the hours, in fewer than 10 spells a year. The fund that is held beats the one that is left, by about 0.5 bp an hour before costs. A Sharpe ratio a little above that of the two funds in equal shares.

Refuted if the Sharpe ratio after costs is at or below that of the two funds in equal shares, or if the fund that was left earned as much as the one that was held.
