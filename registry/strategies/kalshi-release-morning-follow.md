# Follow a Kalshi Fed or GDP market's move in the hours after another US data release

Draw `draw-1227023530`: an explore draw for an hourly strategy in the prediction markets market. This thesis is committed before any code is written and before any backtest is run.

The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The first idea considered was Polymarket's daily Bitcoin market before its first noon, when a fair price is near 50c. It was dropped on its trade prices alone: 6,871 of the 6,932 prices sampled there, one for each market and hour with a trade, round to 50c or 55c. So there is almost nothing to fade. No payout was read. This unit trades `KALSHI-GDP`, another suggestion, and `KALSHI-FED`.

## The claim

The CPI, payrolls, PPI and retail sales releases at 08:30 New York time are news for Kalshi's markets on the Fed's rate and on GDP, which those releases don't settle. When such a market's price moves by 5c or more in the first hours after one of them, the move is news, and it is too small. So buying the side of the move as a taker, and holding it to its payout, earns more than Treasury bills after Kalshi's fees.

## The mechanism

- **Bounded bets.** Ottaviani and Sørensen (2015) show that a binary market's price underreacts to news when each trader can invest only a bounded amount. After good news for yes, the optimists can afford fewer contracts at the higher price, so the marginal trader is a more pessimistic one.
- **News separates a move that lasts from one that doesn't.** `kalshi-momentum` followed each week's large move and could not tell news from one order in a thin market. `kalshi-hourly-jump-fade` and `kalshi-quiet-day-vwap-reversal` faded moves, and the second did better on days with no release. If moves with no news come back, the moves just after a release are the ones to follow.
- **Second-hand news.** A jobs report settles the payrolls markets at once. What it means for next quarter's GDP print, or for a Fed meeting two months away, takes a second step, and few people watch those markets.
- **Who loses:** the traders who leave old quotes in the Fed and GDP markets after the release, and those who sell into the first move because it looks large.

**Why it may fail.** The evidence before the test is mostly against it.

- `kalshi-fed-post-decision-follow` is the nearest unit. It followed the next Fed meeting's move after a statement for five days, and its moves overshot as often as they continued. This rule differs in its news, in its markets and in its hold to the payout.
- `docs/literature/kalshi-contract-efficiency.md` finds that naive momentum rules on Kalshi lose money, though it leaves out the Fed markets.
- `docs/literature/informed-trading-prediction-markets.md` finds informed bets close to news. If the first traders after a release are informed, their move may hold all of the news.
- The thresholds of one event move together, so many positions are one bet.

This rule is a new signal and not a revision of a unit, so it names no `family`. It is still close to the ten or more momentum trials on Kalshi's markets. A pass would have to be read with those trials in mind, because its deflated Sharpe ratio doesn't count them.

## The sources

- **Main source:** Ottaviani, M. and Sørensen, P. N. (2015), "Price Reaction to Information with Heterogeneous Beliefs and Wealth Effects: Underreaction, Momentum, and Reversal", *American Economic Review* 105(1), 1–34. It is a theoretical model with no data sample, so it states no sample end. It was published in 2015. Issue #1682 asks for its review.
- `docs/literature/kalshi-contract-efficiency.md` and `docs/literature/informed-trading-prediction-markets.md`, which argue against the claim.

The run was unattended, so it searched for no other source.

## What the dependency graph says

The dependency graph has no edge to or from `KALSHI-FED` (section 4 of `docs/tickers/KALSHI-FED.md`), because a contract series has no single price. `KALSHI-GDP` has no research report and no edge either. This rule uses no edge.

## The exact rule

- **Markets:** each open market of `KALSHI-FED` and `KALSHI-GDP` that closes within `days_to_close` = 90 days.
- **Releases:** the times of CPI, the Employment Situation, PPI and advance retail sales, from `macro-calendar` (`release.10`, `release.50`, `release.46` and `release.9`). Each is at 08:30 New York time.
- **When:** each hour on the hour, when the last release at or before the decision is at most `window` = 6 hours old. A decision at the release's own time has no news yet.
- **Before:** the market's last trade at or before the release, at most `base` = 72 hours before it.
- **Now:** the market's last trade, which must be after the release and at most `fresh` = 1 hour old.
- **Move:** the yes price now less the yes price before, in whole cents. When it is `move` = 5c or more, buy yes. When it is -5c or less, buy no.
- **Price band:** only a side priced from `low` = 10c to `high` = 90c now.
- **Size:** `stake` = 5% of the bankroll for each market, and at most one purchase in a market. An order that finds no fill can be made again in a later hour.
- **Fill:** as a taker, at later trades within the hour in which a taker bought the same side, with Kalshi's fee.
- **Exit:** none. Each contract is held to its payout.
- **Benchmark:** cash.

The parameters are fixed here. Before they were fixed, one count read how many markets had a move and a later fill, at moves of 3c, 5c and 10c, with no payout and no limit on the days to the close. At 5c, about 99 Fed markets and 49 GDP markets had both. No other value will be backtested in this unit.

## The result expected, and what refutes it

Expected: 100 to 150 positions, a side that wins more often than its cost by a few cents, and a return a year above bills'.

Refuted: a mean return on the dollars staked, after fees, at or below zero, a return a year at or below bills', or a `rejected` verdict. A loss would say that the first hours' move holds all of the news, or more than all of it.
