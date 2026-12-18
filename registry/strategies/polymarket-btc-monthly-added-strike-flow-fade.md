# Fade one-sided taker buying in the strikes that Polymarket adds to a monthly Bitcoin event

Draw `draw-1218213542`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. Its first idea, a touch price from Bitcoin's volatility, needs each market's strike, which our copy of `POLYMARKET-BTC-MONTHLY` doesn't store. All three `KALSHI-FED` ideas already have units (`kalshi-fed-hike-follow`, `kalshi-fed-doubt-bill-lead`, `kalshi-fed-post-decision-follow`). So this unit tests the next idea of the `POLYMARKET-BTC-MONTHLY` report that no unit has tested: the strikes added during the month. This thesis is committed before any code is written and before any backtest is run.

## The claim

In Polymarket's monthly Bitcoin hit-price events, a strike that Polymarket adds after the event's first day draws one-sided taker buying in its first week, and that side is too dear. So the family's taker-flow fade, on these strikes only and only in their first week, earns money: the return on each dollar staked, after fees, is above 0.

## The mechanism

- **Why it should earn money.** Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers: −31.46% after fees against −11.99% (`docs/literature/kalshi-makers-takers.md`). A week in which 85% or more of the takers' contracts bought one side is a week of one-sided demand. If that demand is not informed, it pushes the price past the fair chance, and the other side is cheap.
- **Why the added strikes.** Polymarket adds a strike when Bitcoin's price has moved near it, so a new strike is near the money, where a touch is most in doubt. A new market starts with a thin book, and its first traders are the ones who came for the new strike, often after the move that caused it. Their buying can follow the move further than the chance of a touch justifies. Makers have not yet set a price from a long history, so a one-sided week can move the price more than in an old strike.
- **Who loses.** The takers who crowd into one side of a new strike in its first week.
- **Why it might fail.** A strike added after a move is near the price, and the flow that follows a move can be informed: Bitcoin's moves have momentum over days, so a buyer of "reach" after a rise can be right. The added strikes start from the July 2026 event, so the sample is about six events and may have fewer than 30 positions. Every position in one event shares one path of Bitcoin.

## The sources

- The research report on `POLYMARKET-BTC-MONTHLY`, section 8, "Strikes added during the month", and section 1, "The strikes" (`docs/tickers/POLYMARKET-BTC-MONTHLY.md`, `data_through: 2026-12-15`). The idea comes from a read of the full history, so it carries hindsight. This unit counts as a trial in the family `kalshi-taker-flow-fade`, and the spec's `source` sets `sample_end: 2026-12-15`.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD working paper WP25/19 (`docs/literature/kalshi-makers-takers.md`). Its data run to April 2025, and its text is dated September 2025. It is the source of the family, not of this unit's split.
- The write-up and paper of `polymarket-btc-monthly-taker-flow-fade` (`papers/polymarket-btc-monthly-taker-flow-fade/README.md`).

## What the dependency graph says

The dependency graph has no edge to or from `POLYMARKET-BTC-MONTHLY`, because the series has no price (section 4 of its report, `registry/graphs/all.json`). This rule uses no graph edge.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly`. Each event is a set of markets, one for each strike.
- Events: the data have no event id, so the rule finds an event by its close time, as `polymarket-btc-yearly-taker-flow-fade` does: the markets that close at one time are one event. The rule keeps the first open time of each event from day to day, so a strike that settled early still counts. An event is monthly when its first market opened at most `max_event_days` = 45 days before its close. A monthly event opens about 30 days before it closes, and a yearly one about 365.
- Which markets: only a strike that opened `added_days` = 1 day or more after its event's first market, and only while it is at most `young_days` = 7 days old.
- Decision: once a day, for each such open market that closes within `days_to_close` = 30 days.
- Flow: the contracts that takers bought on each side over the last `lookback` = 7 days. With at least `min_volume` = 500 contracts, when `imbalance` = 70% or more of the flow (that is, 85% or more of the contracts) bought one side, buy the other side.
- Band: only when the last traded yes price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 2% of the bankroll a market. Each market is bought at most once.
- Fill: as a taker, by the contract replay, at the prices of later trades on the same side, less the on-chain revert haircut. Polymarket's taker fee is paid on each fill (`polymarket-economics`).
- Exit: none. Each contract is held to its resolution. Idle cash earns the bill rate. The benchmark is cash.

The flow, band, stake and close parameters are the monthly unit's, with no change. `added_days` and `young_days` are the report's "after the event's first day" and "a strike's first week". `max_event_days` only picks the events, and any value from 35 to 300 days picks the same ones.

## The result expected, and what refutes it

- **Expected:** a positive return on each dollar staked after fees, from fewer positions than the monthly unit's 28.
- **Refuted:** a return on each dollar staked after fees at or below 0, or fewer than 30 settled positions. A bankroll that earns at or below bills also fails the claim of a strategy worth running.
