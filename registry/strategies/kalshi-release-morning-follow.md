# Follow a Kalshi Fed or GDP market's move in the hours after another US data release

Draw `draw-1227023530`: an explore draw for an hourly strategy in the prediction markets market. This thesis is committed before any code is written and before any backtest is run.

The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The first idea considered was Polymarket's daily Bitcoin market before its first noon, when a fair price is near 50c. It was dropped on its trade prices alone: 6,871 of the 6,932 prices sampled there, one for each market and hour with a trade, round to 50c or 55c. So there is almost nothing to fade. No payout was read. This unit trades `KALSHI-GDP`, another suggestion, and `KALSHI-FED`.

## In brief

- **Claim:** Kalshi's Fed and GDP markets move too little in the hours after a CPI, payrolls, PPI or retail sales release.
- **Rule:** Up to 6 hours after a release, buy the side of a move of 5c or more, at 10c to 90c, with 5% of the bankroll, and hold it to its payout.
- **Result:** Sharpe +0.91 and +6.7% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 6.8%; rejected.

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

This rule is a new signal and not a revision of a unit, so it names no `family`. (The spec names one since the first run: see *The result*.) It is still close to the ten or more momentum trials on Kalshi's markets. A pass would have to be read with those trials in mind, because its deflated Sharpe ratio doesn't count them.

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

## The test

`uv run python scripts/backtest.py kalshi-release-morning-follow` replayed the rule on Kalshi's Fed and GDP markets from 2 July 2021 to 27 December 2026 (2,005 days), with the parameters above and no others. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_release_morning_follow.py`, with its tests in `tests/test_kalshi_release_morning_follow.py`. The backtest ran twice with the same rule and the same returns. Only the spec's `family` changed between the runs.

## The result

**Rejected.** The bankroll earned +6.7% a year against bills' +3.7%: +42.8% in all, against +22.3%. Its Sharpe ratio was +0.91, its drawdown 6.8% and its mean gross exposure 1.6% (`backtests/kalshi-release-morning-follow.json`). These figures are net of costs and before UK tax. The one check that fails the verdict is the deflated Sharpe ratio: 0.546 against the level of 0.95, over 12 trials.

**The family was named after the first run, and it changed the verdict.** The first run named no `family`, as the thesis said, and its verdict was "paper trade": a deflated Sharpe ratio of 0.983 over 1 trial. That count was wrong. The rule rests on the same source and the same claim as `kalshi-momentum` and its revisions: a move in a Kalshi macro market continues. `kalshi-cpi-gasoline-momentum`, which also follows a move only with news behind it, is in that family. Eleven trials of the claim came before this one, so a lone count would reward the search and not the rule. The thesis had said that a pass must be read with those trials in mind. The change can only make the verdict stricter. The eleven members' records were rerun, each at its own run time. Their returns and verdicts didn't change.

**The thesis held on the money staked, but not against the number of trials.** A separate replay of the same rule listed its positions. It is not a trial. The rule filled 109 positions, and 108 of those positions have settled. Their side won 68.5% of the time at a mean cost of 58.5c a contract with the fee. They earned 33.3% on the $57,105 staked. Of the refutations in the thesis, only the harness's rejection came true.

| Series | Side | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- | --- |
| Fed | yes | 36 | 47.5c | 75.0% | +38.3% |
| Fed | no | 20 | 67.8c | 75.0% | +41.6% |
| GDP | yes | 23 | 60.5c | 56.5% | -44.4% |
| GDP | no | 29 | 65.7c | 65.5% | +35.6% |

- **It is mostly the Fed.** Fed markets gave $17,637 of the $19,001 gained, and GDP markets $1,364. The replay on Fed markets alone earned 41.7% in all, and on GDP markets alone 23.3%, against bills' 22.3%. So the second-hand news of the mechanism shows in the Fed's markets and hardly in GDP's.
- **It isn't one event.** The positions fall in 51 meetings and quarters, and 39 of them gained. A bootstrap that draws whole events puts the return on each dollar from +16.0% to +50.5% (5% to 95%). With the three best events left out, the replay still earned 31.7% in all. The best one, the September 2024 meeting, gave a quarter of the gain.
- **It isn't one year, but it isn't steady.** The return on each dollar was +30.5% in 2022, -1.4% in 2023, +47.3% in 2024, +22.0% in 2025 and +62.6% in 2026.
- **It differs from the move after a statement.** `kalshi-fed-post-decision-follow` lost when it followed the Fed's own news and sold after five days. This rule follows other news and holds to the payout. Which of the two differences matters is not tested.

These splits were seen after the test. A rule for the Fed markets alone would be fitted to them, and it would be a further trial in this family.

**After the source.** The whole sample is after the source's publication in 2015, so the check splits nothing.

## What it had to do without

- **Quotes.** The price before and the price now are last trades, up to 72 hours and 1 hour old. Of the 989 orders, 660 were repeats in a market that the replay already held, which it drops. Of the other 329, in 174 markets, 220 found no later trade by a taker on their side within the hour.
- **The size of the news.** The rule reads the news from the market's own move. The economists' consensus would say whether the release was a surprise at all.
- **A long sample.** 51 events in five and a half years are a small sample, and it holds no crisis window.

## Literature

Ottaviani and Sørensen (2015) is already issue #1682. The other two sources have pages in `docs/literature/`. So this unit opened no literature issue. The run was unattended and searched for no new source.
