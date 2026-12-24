# Take the gaps between thresholds of Kalshi's Fed, CPI and payrolls ladders that takers have paid on both sides

Draw `draw-1224120752`: a revise draw for a quarterly strategy in the prediction markets market. It revises `kalshi-ladder-arbitrage`, and is a new trial in that family. This thesis was written before any test.

## In brief

- **Claim:** Gaps between Kalshi thresholds that takers have paid on both sides pay more than bills after fees.
- **Rule:** In a ladder's last 92 days, on a gap of 5c or more between such prices, buy yes on the lower and no on the higher threshold, 2% each, and hold.
- **Result:** Sharpe -0.75 and +2.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 2.2%; rejected.

## What failed in the unit it revises

`kalshi-ladder-arbitrage` read the last traded price of each threshold, whichever side the taker was on. It was rejected: +3.3% a year against bills' +3.7%. Its write-up found two faults:

1. **The gaps were not there to take.** In 35 of the 36 pairs whose two legs filled, the two taker prices with the fees added to more than $1.
2. **The legs filled apart.** In 94 of 130 pairs only one leg filled, and those lone legs lost 41.9% on each dollar.

Its write-up gave a cause for the first fault: "A gap between two last trades is not a gap between two asks." `kalshi-ladder-maker-arbitrage`, the family's second trial, rested maker bids in the same pairs. The pairs that filled kept their gap, but 67 of 81 filled on one leg only, and it was rejected too.

This revision goes back to taker legs, and changes how the gap is read. It has no order book, but each stored trade says which side its taker bought. That gives the side of the book that the trade hit.

## The claim

In a Kalshi ladder, take each threshold's price for a leg only from the last trade in which a taker bought that leg. A gap of 5c or more between those two prices is one that takers have paid on both sides. Buying the two legs as a taker then returns more than the bill rate on the money staked, after Kalshi's fees.

## The mechanism

Yes on the lower threshold L and no on the higher threshold H pay at least $1 together, whatever the number is. The pair locks in a profit when the ask of yes on L and the ask of no on H add to less than $1, less the fees.

- A trade in which the taker bought yes on L printed at the ask of yes on L.
- A trade in which the taker bought no on H printed at the ask of no on H, which is 1 less the yes bid of H.
- A trade on the other side of either book printed at the wrong quote for this pair. When the spread is wide, a last trade at the bid of L and a last trade at the ask of H show a gap that is only the two spreads.

The parent mixed the four kinds of trade. The bounce between the bid and the ask is thus one source of its false gaps, and this rule removes it. The gap that is left is between prices that takers have paid for the same two legs.

The rule should also help the second fault. Each leg has had a taker on its own side within the last three days. The replay fills a leg only at such trades, so both legs should fill more often than the parent's did.

The losers are the traders who sell yes on L, or no on H, at a price that the other book already contradicts.

One source of false gaps stays: the two trades can be up to three days apart, and news can move the ladder between them.

## The sources

- Saguillo, Ghafouri, Kiffer and Suarez-Tangil (2025), "Unravelling the probabilistic forest: arbitrage in prediction markets", arXiv:2508.03474, reviewed in `docs/literature/prediction-market-arbitrage.md`. Its data are Polymarket's markets resolved from 1 April 2024 to 1 April 2025, so its sample end is 2025-04-01. Version 1 was published on 2025-08-05. It keeps opportunities worth $0.05 or more on the dollar, and this unit keeps that gap.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`: Kalshi's API records which side of each trade was the taker's, and takers lose more than makers.
- The write-ups of `kalshi-ladder-arbitrage` and `kalshi-ladder-maker-arbitrage`, for the faults above.
- `papers/coherent-strike-ladders`, published 2026-12-24, read before this thesis. It reads hourly quotes of the same ladders in the last 28 days before each cutoff. The quotes lock in a profit after fees in only 12 pairs of 8 events. So a small number of true gaps is the prior, and this thesis is written with that hindsight. The paper doesn't cover days 29 to 92.

## What the dependency graph says

`registry/graphs/all.json` (as of 2026-12-15) has none of `KALSHI-FED`, `KALSHI-CPI` or `KALSHI-PAYROLLS` as a member. Section 4 of `docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from the series. The other two have no report. So the thesis uses no edge, and none agrees or disagrees with it.

## The exact rule

The parent's parameters are kept, so that the only change is which trades give the prices.

- **Markets:** each Kalshi market of `KALSHI-FED`, `KALSHI-CPI` and `KALSHI-PAYROLLS` whose id ends in a threshold. The markets of one series that close at the same time form one ladder.
- **When:** each day at 00:00 UTC, for each ladder whose markets close within 92 days (`days_to_close: 92`).
- **Prices:** each market has up to two yes prices. The *ask* is the yes price of its last trade in which the taker bought yes. The *bid* is the yes price of its last trade in which the taker bought no. Each one counts only when its trade is at most 3 days old (`fresh: 3`).
- **Signal:** a pair of thresholds L < H in which H's bid is above L's ask by 5c or more (`gap: 0.05`). Within a ladder, the pairs are taken from the largest gap down, and each market is in at most one pair a day.
- **Orders:** buy yes on L and no on H, each with 2% of the bankroll (`stake: 0.02`). The replay fills each leg as a taker at later trades on its side within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: fewer pairs than the parent, a larger share of them with both legs filled, and a positive return on each dollar staked after fees. The return a year is above bills', with a Sharpe ratio above zero after the bill rate. The exposure will be small.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero. That would say that the bounce between bid and ask was not what made the parent's gaps false. The cause would then be the time between the two trades, or the time from the signal to the fill.

## The test

`scripts/backtest.py kalshi-ladder-taker-side-arbitrage --family` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on Kalshi's `KXFED`, `KXCPI` and `KXPAYROLLS` markets, from July 2021 to 24 December 2026. The contracts were read again from the Volume before the run. The rule is `open_familyoffice/strategies/kalshi/macro/kalshi_ladder_taker_side_arbitrage.py`, with its tests in `tests/test_kalshi_ladder_taker_side_arbitrage.py`. `--family` also ran the two other members again, so that each record counts 3 trials. Both stay rejected.

The breakdown of pairs below comes from the same replay, with each fill recorded with the pair that ordered it. It is not a further trial. The parent's column is the same count on the same data, so it differs from the count in the parent's own write-up.

## The result

**Rejected.** The bankroll earned +2.9% a year, against bills' +3.7% a year. Its Sharpe ratio was -0.75 and its drawdown 2.2% (`backtests/kalshi-ladder-taker-side-arbitrage.json`). These figures are net of costs and before UK tax. The deflated Sharpe ratio is 0.014 against the level of 0.95, over the family's 3 trials, and StepM doesn't reject. The mean excess over bills is below 0 after UK tax. The mean gross exposure was 0.08%. Of 176 orders, 61 filled at later taker trades. Fees were 0.29% of the starting capital.

The thesis did not hold. The filled legs lost 48.9% on each dollar staked, with fees, against 9.8% for the parent. Both of its refuting results came true.

| | This unit | Parent |
| --- | --- | --- |
| Pairs signalled | 58 | 203 |
| Pairs with a fill | 39 | 114 |
| Pairs with both legs filled | 22 | 39 |
| Median cost of those pairs at the signal's prices, before fees | 87.5c | 90.0c |
| Median cost of those pairs as filled, with fees | $1.17 | $1.17 |
| Those pairs that cost more than $1 | 19 of 22 | 37 of 39 |
| Return on each dollar, both legs filled | -23.9% | +5.9% |
| Return on each dollar, only yes on the lower filled | +111.6% (9 legs) | -3.0% (39 legs) |
| Return on each dollar, only no on the higher filled | -97.6% (8 legs) | -78.9% (33 legs) |

**What the thesis got right.** The rule signalled 58 pairs where the parent signalled 203. A larger share of the pairs with a fill filled on both legs: 56% against 34%. So a leg that has just had a taker on its side is more likely to have another.

**What it got wrong.** The bounce between the bid and the ask was not what made the gaps false. With it removed, a pair that filled on both legs still cost a median of $1.17, for a payout of $1 or $2. That is the same as the parent paid.

**What is left as the cause.** The thesis named two: the time between the two trades of a signal, and the time from the signal to the fill. The two trades of a signal were a median of 12 hours apart, and only 11 of the 58 signals had them within an hour. But the 4 filled pairs with trades that close together all cost more than $1 too (median $1.22). So the time between the trades does not explain it alone. The gap had closed by the time that the next takers traded. Four pairs are too few to settle it. I looked at this split after the test, so it is a hint and not a result.

**The lone legs.** The returns of 9 and 8 legs say little: each is a few bets on the number. The +111.6% is not evidence of an edge in the lower leg.

Most legs were in the CPI (43) and payrolls (16) ladders, and 2 in the Fed's.

**After the source.** The paper's sample ends on 1 April 2025. Only 7 of the 39 pairs with a fill came before that date. Over the 632 days after it, the mean excess over bills was -0.006% a day. So the rule did not earn after the source either.

**The family.** Three trials have now read these ladders for crossings: from any last trade, with maker bids, and from the takers' own side. Each lost to bills. `papers/coherent-strike-ladders` found that the quotes of the same ladders almost never cross. The three results agree with it. A further way to read crossings from stored daily decisions is unlikely to help, because the gap does not last until the next trades.

## What it had to do without

- The order book. The side of the taker gives the quote that was hit, but only at the time of that trade. The rule can't see whether the quote still stood at the decision.
- A fast decision. The rule decides once a day at 00:00 UTC, and the newest trade of a signal can be hours old by then.
- Paired fills. The replay fills each leg on its own, so 17 of the 39 pairs filled on one leg only.
- Equal contracts. Each leg spends 2% of the bankroll, so the cheaper leg buys more contracts, and the pair is not an exact hedge.
- A short sample with no crisis, and only 61 fills.

## Literature

The thesis rests on two sources that `docs/literature/` already reviews (`prediction-market-arbitrage.md` and `kalshi-makers-takers.md`). The run was unattended and read no new source, so it opened no literature issue.
