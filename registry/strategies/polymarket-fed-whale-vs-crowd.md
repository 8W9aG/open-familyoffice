# Follow large-dollar wallets against the crowd in Polymarket's far Fed markets

Draw `draw-0102041514`: an explore draw for a quarterly strategy in the prediction markets market. The draw's first suggested ticker, `POLYMARKET-US-ELECTIONS`, holds only price snapshots with no size or side (`open_familyoffice/data/markets/polymarket_prices.py`), so the contract replay cannot fill orders on it. This unit takes the draw's second suggested ticker, `POLYMARKET-FED` (which only two units have used), and the suggested dataset `polymarket-wallets`, which records the taker's wallet on each trade.

This thesis was committed before any code was written or any backtest was run. No prices, payouts, or signal counts on `POLYMARKET-FED` were inspected for this rule. Every threshold is carried directly from `polymarket-btc-daily-whale-vs-crowd` and `polymarket-fed-far-favourites`, with a seven-day lookback for the quarterly horizon.

## The claim

In Polymarket's markets on the Federal Reserve that close one to four months out, when most distinct taker wallets over the last seven days are net buyers of one side while at least 70% of directional net taker dollars are on the opposite side, the concentrated dollars are better informed than the small-ticket crowd. Buying the dollar-majority side once a day at 15c to 85c as a taker and holding to payout earns a positive mean excess return over three-month Treasury bills after Polymarket's fee.

## The mechanism

Long-dated Federal Reserve markets on Polymarket mix a large retail crowd placing small bets around headlines and long shots with a smaller set of larger wallets—macro desks, rates traders, and well-capitalised specialists—who price upcoming FOMC meetings against Treasury yields, fed funds futures, and macro releases.

- **Why it should earn money.** Mitts and Ofir (2026) use bet size and directional concentration as markers of informed trading on Polymarket. Le (2026) finds that large trades on Kalshi and Polymarket are better calibrated than single-contract trades, especially at longer horizons where prices are compressed toward 50c. When small wallets pile onto one side of a far-dated Fed market while larger wallets stake at least 70% of net directional dollars on the other side, following the concentrated dollars aligns with the better-informed, better-capitalised side.
- **Who loses.** The small-ticket retail takers whose headcount outnumbers the whales while their combined dollar flow is dwarfed by the opposite side.
- **Why this horizon differs from daily Bitcoin.** `polymarket-btc-daily-whale-vs-crowd` tested the same signal hourly on 1-day Bitcoin markets (`POLYMARKET-BTC-DAILY-WALLETS`). It beat bills (+7.3% a year against +4.0%, Sharpe +0.27) in both halves of its sample, but failed the statistical gates because daily Bitcoin outcomes are noisy (39.2% annualised volatility) and hourly fills lag fast spot repricing. Far-dated Fed contracts settle on scheduled FOMC meetings months away, so informed macro positioning should decay more slowly than intraday crypto flow, and daily fills over a one-to-four-month horizon should face less immediate adverse selection.

Why it may fail, known before the test:

- Reichenbach and Walther (2026) show that by late 2025, copying skilled wallets on Polymarket lost its edge within seconds; a daily rule filling at later taker trades over the next 24 hours may still arrive after the market has repriced.
- Large wallets on Fed markets may be hedging rate exposure rather than expressing a directional view, or may be overconfident on macro surprises (as occurred in 2024 on `polymarket-fed-far-favourites`).
- Outcomes of contracts on the same FOMC meeting settle together, so losses cluster and three years of data hold relatively few independent meetings.

## The sources

- Mitts, J. and Ofir, M. (2026), "From Iran to Taylor Swift: informed trading in prediction markets", working paper on SSRN (`docs/literature/informed-trading-prediction-markets.md`). The review read the authors' own account published on the Harvard Law School Forum on Corporate Governance on 25 March 2026, covering data from "February 2024 to February 2026" (no exact end day stated). The spec sets `published: 2026-03-25` and no `sample_end`, so the after-the-source check splits at 25 March 2026.
- Reichenbach, F. and Walther, M. (2026), "Testing Market Efficiency and Market Selection: Evidence from Prediction Markets", SSRN working paper 7745681 (`docs/literature/polymarket-market-selection.md`), data to 28 April 2026, PDF metadata 24 November 2026.
- Le, N. A. (2026), "Decomposing Crowd Wisdom: Calibration in Prediction Markets", arXiv:2602.19520 v2 (`docs/literature/crowd-wisdom-calibration.md`), data to December 2025, revised 4 August 2026.
- Bürgi, C., Deng, W. and Whelan, K. (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD Working Paper WP25/19 (`docs/literature/kalshi-makers-takers.md`), data to April 2025, text dated September 2025.

No web search was used. All sources are already reviewed in `docs/literature/`.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) holds price and macro series, not event contracts, so no graph edge points into or out of `POLYMARKET-FED`. No ticker research report covers `POLYMARKET-FED` yet. This rule uses no graph edge.

## The exact rule

- **Series:** `POLYMARKET-FED`, every Polymarket market in an event with the tag `fed-rates` (`polymarket-wallets`).
- **Decision:** once a day at 00:00 UTC, for each open contract scheduled to close from `min_days_to_close` = 30 to `days_to_close` = 120 days later, with at least one trade up to the decision time.
- **Window:** keep trades strictly after `at - window` where `window` = 7 days (`trade.time > at - 7 days`) that record a taker wallet (`trade.wallet is not None`).
- **Wallet nets:** for each trade, compute taker dollars spent (`size * side_price(side)`) and sum each wallet's net dollars (`+` for the first outcome `yes`, `-` for the second outcome `no`). Drop wallets with a net of 0.
- **Activity gate:** require at least `min_wallets` = 10 directional wallets (`yes_wallets + no_wallets >= 10`) and at least `min_dollars` = 1,000 dollars of directional net volume (`yes_dollars + no_dollars >= 1000`).
- **Whale-vs-crowd signal:** with `dollar_share` = 0.70:
  - if `yes_dollars / (yes_dollars + no_dollars) >= 0.70` and `no_wallets > yes_wallets`, choose `yes`;
  - if `no_dollars / (yes_dollars + no_dollars) >= 0.70` and `yes_wallets > no_wallets`, choose `no`;
  - otherwise, place no order.
- **Price band and stake:** if the chosen side's last traded price (rounded to the cent) is from `low` = 0.15 to `high` = 0.85, buy it with `stake` = 2% of the bankroll as a taker within the day, paying the `polymarket-economics` fee in force on the fill date. Each market is bought at most once.
- **Exit:** none; hold each contract to settlement.
- **Benchmark:** cash (three-month Treasury bills). Idle cash earns the bill rate; open positions earn nothing.

## The family

This is the whale-versus-crowd idea of `polymarket-btc-daily-whale-vs-crowd` tested on a new market (`POLYMARKET-FED`) and quarterly horizon. The spec therefore sets `family: polymarket-btc-daily-whale-vs-crowd` so the deflated Sharpe ratio counts both trials.

## The result expected, and what refutes it

Expected: the chosen side wins more often than its mean fill price plus Polymarket's fee, the bankroll earns a positive excess return over three-month bills with lower volatility than the daily Bitcoin sibling, and the edge holds after 25 March 2026.

Refuted if the mean excess return over bills is at or below 0, if the dollar-weighted return per dollar staked after fees is at or below 0, or if the harness rejects the rule.
