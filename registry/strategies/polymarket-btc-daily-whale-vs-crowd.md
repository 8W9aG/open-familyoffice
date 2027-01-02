# Follow large-dollar wallets against the wallet-count crowd in Polymarket's daily Bitcoin markets

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1221061101`: an explore draw for an hourly strategy in the prediction markets market. This thesis was written before any code or any test. It is a new unit, not a revision.

The draw put `POLYMARKET-US-ELECTIONS` first, as the one prediction-market ticker that no strategy uses. It was not taken. Its only source, `polymarket-prices`, holds one price at each step with no size and no side, so the contract replay can't fill an order from it (`open_familyoffice/data/markets/polymarket_prices.py`). This unit takes the draw's next suggested ticker, `POLYMARKET-BTC-DAILY-WALLETS`, and its first suggested dataset, `polymarket-wallets`.

## In brief

- **Claim:** When concentrated taker dollars disagree with the majority of wallets in Polymarket's daily Bitcoin markets, following the dollars beats bills.
- **Rule:** Each hour, buy the side with at least 70% of 3-hour net taker dollars when most wallets are on the other side, at 15c to 85c.
- **Result:** +7.1% a year against bills' +4.0% from 2025 to 2027, Sharpe +0.27, drawdown 33.9%, DSR 0.456; rejected.

## The claim

In Polymarket's daily Bitcoin up-or-down markets, when most distinct taker wallets over the last three hours are net buyers of one side while at least 70% of the net taker dollars are on the opposite side, the concentrated dollars are better informed than the small-ticket crowd. Buying the side of the dollar majority each hour as a taker, at a price from 15c to 85c, and holding to resolution earns more than three-month bills after Polymarket's fee.

## The mechanism

Prediction markets mix a large crowd of small retail takers with a smaller set of well-capitalised traders. Mitts and Ofir (2026) use bet size and directional concentration among their screens for informed trading on Polymarket. Reichenbach and Walther (2026) find that a small share of Polymarket wallets have persistent prediction skill, while unskilled wallets lose and gradually exit. Bürgi, Deng and Whelan (2025) find on Kalshi that takers as a whole lose badly, especially on small-ticket retail flow.

Existing wallet rules on `POLYMARKET-BTC-DAILY-WALLETS` either rank wallets by their past resolved record (`polymarket-btc-daily-wallet-copy-top` and its family, and `polymarket-btc-daily-wallet-fade-bottom`) or follow wallets new to the series at a daily snapshot (`polymarket-btc-daily-new-wallet-follow`). None compares dollar-weighted taker conviction against wallet-count breadth in real time at the hourly horizon.

Why it might earn money here:

- When a crowd of small wallets piles onto one side of a daily Bitcoin contract, they can push the price away from Bitcoin's fair probability. A few larger, better-capitalised traders — for example desks pricing the contract against Coinbase spot and Deribit volatility — step in on the opposite side with larger stakes.
- Who loses: the small-ticket retail takers whose combined dollar flow is dwarfed by a handful of larger wallets taking the other side.

Why it may fail, known before this test:

- Reichenbach and Walther (2026) find that by late 2025, copying skilled wallets on Polymarket lost its edge within seconds. An hourly rule that fills at later taker trades in the next hour acts far slower than that, so any genuine information in the whales' trades may already be in the price.
- Large single-wallet bets on a daily Bitcoin contract need not be informed: a whale can be hedging, gambling, or chasing spot noise.
- Every earlier unit on `POLYMARKET-BTC-DAILY` and `POLYMARKET-BTC-DAILY-WALLETS` was rejected, including all five wallet rules.

## The sources

- Mitts, J. and Ofir, M. (2026), "From Iran to Taylor Swift: informed trading in prediction markets", working paper on SSRN (`docs/literature/informed-trading-prediction-markets.md`). The review read the authors' own account published on the Harvard Law School Forum on Corporate Governance on 25 March 2026, with data from "February 2024 to February 2026" (no end day stated). The spec sets `published: 2026-03-25` and no `sample_end`, so the after-the-source check splits at 25 March 2026.
- Reichenbach, F. and Walther, M. (2026), "Testing Market Efficiency and Market Selection: Evidence from Prediction Markets", SSRN working paper 7745681 (`docs/literature/polymarket-market-selection.md`), data to 28 April 2026, PDF metadata 24 November 2026.
- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD Working Paper WP25/19 (`docs/literature/kalshi-makers-takers.md`), data to April 2025, text dated September 2025.

No web search was used. The thesis rests on registered datasets and existing literature reviews only.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) has no edge into or out of `POLYMARKET-BTC-DAILY-WALLETS` or `POLYMARKET-BTC-DAILY`, because prediction-market series hold contract membership rather than a price series. No ticker report covers `POLYMARKET-BTC-DAILY-WALLETS` yet. The rule uses no graph edge.

## The exact rule

Each hour on the hour (UTC), read each open contract in `POLYMARKET-BTC-DAILY-WALLETS` that closes within `days_to_close` = 1 day and has at least one trade.

1. Keep the contract's trades in the last `window` = 3 hours (`trade.time > at - 3h`) that record a taker wallet (`trade.wallet is not None`).
2. For each trade, compute the taker's dollars spent: `size * side_price(side)`, where `side` is Up (`yes`) if `yes_taker` is true and Down (`no`) otherwise. Sum each wallet's net dollars in the window (`+` for Up, `-` for Down).
3. Drop wallets with a net of exactly 0. Count `yes_wallets` (net > 0) and `no_wallets` (net < 0), and sum `yes_dollars` (sum of positive nets) and `no_dollars` (sum of absolute negative nets).
4. Require at least `min_wallets` = 10 directional wallets (`yes_wallets + no_wallets >= 10`) and at least `min_dollars` = USD 1,000 of directional net volume (`yes_dollars + no_dollars >= 1000`).
5. Check for whale-versus-crowd disagreement with `dollar_share` = 0.70:
   - If `yes_dollars / (yes_dollars + no_dollars) >= 0.70` and `no_wallets > yes_wallets`, choose Up (`yes`).
   - If `no_dollars / (yes_dollars + no_dollars) >= 0.70` and `yes_wallets > no_wallets`, choose Down (`no`).
   - Otherwise, place no order.
6. If the chosen side's last traded price (rounded to the cent) is from `low` = 15c to `high` = 85c, buy it with `stake` = 5% of the bankroll as a taker within the hour, paying Polymarket's fee. Hold to resolution. The replay buys each market at most once.

The benchmark is cash (three-month bills). One set of parameters is run, with no search.

## The result expected, and what refutes it

Expected: if large-dollar wallets carry information that an hourly taker can still capture, the chosen side wins more often than its mean fill price plus Polymarket's fee, and the bankroll beats three-month bills. Because hourly execution is slower than the few-second decay Reichenbach and Walther (2026) report, a return near or below bills is a serious possibility.

Refuted if the return per dollar staked after fees is at or below 0, or if the bankroll earns at or below three-month bills over the test.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-whale-vs-crowd`, run on `POLYMARKET-BTC-DAILY-WALLETS` from 16 March 2025 to 19 December 2026 (644 days), from the Modal Volume's copy (`polymarket-wallets`). The contract replay steps hourly, fills each order as a taker at later trades on the same side within the hour, charges Polymarket's fee schedule in force at each date, and holds filled contracts to resolution. Idle cash earns FRED's three-month bill rate (`DTB3`), and the verdict is evaluated after United Kingdom tax. One set of parameters was run, with no search.

## The result

**Rejected.** The strategy earned +13.2% in all, or +7.3% a year, against three-month bills' +7.2% in all (+4.0% a year), with annualised volatility of 39.2%, a Sharpe ratio of +0.27, a Sortino ratio of +0.38, and a maximum drawdown of 33.9%.

- **Gating checks.** The rule passed `excess after costs and tax` (+0.013918 Sharpe a period over bills, mean excess +0.029% a period), `maximum drawdown` (33.9% against the 50% cap), `position` (514 filled orders), `look-ahead oracle`, and `contract fills`. It failed the statistical gates: `deflated Sharpe ratio` was 0.642 against the 0.95 threshold over 1 trial, and `StepM` did not reject zero alpha at a 10% family-wise error rate.
- **Fills and costs.** 514 of 1,544 hourly orders filled at later taker trades within the hour, with 0 sales before settlement. Fees totalled 1.84% of starting capital. Two-thirds of signals found no later taker trade on the same side within the hour.
- **After the source.** Split at 25 March 2026 (publication of Mitts and Ofir's account): before the split (375 days), Sharpe was +0.42 with mean excess +0.039% a period; after the split (269 days), Sharpe was +0.31 with mean excess +0.016% a period. The `after the source` check passed, with a positive but weak edge in both halves.

The thesis is not strongly supported: although following concentrated dollars against the wallet-count crowd beat bills slightly in both halves of the sample—faring better than the rejected wallet-copy and new-wallet rules—the volatility is high relative to the excess return, so the gain cannot be separated from noise.

## What it did without

- **An order book.** The rule reads the last traded price and fills only at later taker trades within the hour, not at quoted asks; 1,030 of 1,544 orders did not fill.
- **Wallet entity clustering.** One trader splitting orders across multiple Polygon addresses counts as multiple wallets.
- **Crisis windows.** The sample begins in March 2025 and covers none of the historical crisis windows (`crisis windows` warning).

Under `wanted`, the spec asks for a historical Polymarket order book and Polygon wallet-level entity clustering.

## Literature

The thesis cites `docs/literature/informed-trading-prediction-markets.md` (Mitts and Ofir, 2026), `docs/literature/polymarket-market-selection.md` (Reichenbach and Walther, 2026), and `docs/literature/kalshi-makers-takers.md` (Bürgi, Deng and Whelan, 2025). All three are already reviewed in `docs/literature/`, so no new literature issue was opened.
