# Back the ATP player whom the closing price has just marked down

Draw `draw-1229030700`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test on results. The rule's clock is the week: it rates the players once, on each Monday, and the ratings hold until the next Monday.

## In brief

- **Claim:** When the closing price puts an ATP player well below his level in earlier prices, it has moved too far.
- **Rule:** Each Monday, rate the players from a year of closing prices, then back a player whom the price puts 0.5 log-odds or more below his rating.
- **Result:** Sharpe -0.94 and -37.5% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 100%; rejected.

## The claim

When the closing price puts an ATP player well below the level that his earlier closing prices gave him, the price has moved too far. So a bet on him returns more than 0 per unit staked.

## The mechanism

Closing prices on many past matches say what the market thought of a player, against many opponents. One new price can differ from that view for a good reason, such as an injury or a surface that doesn't suit him. It can also differ because bettors give too much weight to his last few results, or to the last good week of his opponent. If bettors overreact in this way, a player who was just marked down is priced too long. The bettors who lose to the rule are those who back the opponent at a price that became too short.

The counter-claim is strong for four reasons:

- The closing price is the sharpest price of the match, and it knows everything that the old prices knew.
- The rule can't see the news. An injury, a new surface and a real fall in level all look like an overreaction to it.
- The bets are mostly on the longer price, and longshots lose more than favourites.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/contrarian-profits-overreaction.md` (Lo and MacKinlay, 1990): a profit from buying losers doesn't prove an overreaction. It tests stocks, so it is a caution here, not evidence.
- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. This works against the rule.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds. The rule uses it to read each price.
- `docs/literature/not-feeling-the-buzz.md` (Clegg and Cartlidge, 2025): one wrong price made most of a published tennis profit. A rule that looks for unusual prices finds wrong ones too, so this rule has a guard.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): a betting return must be compared with random bets.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on bettors are general knowledge, not cited findings.

**What was known before.** Two rejected units bear on this one, so the idea carries some hindsight.

- `football-market-rating-momentum` backed football teams whose rating in the odds had risen. It lost, and its prices moved against it before the close. Its write-up reads that as a small overreaction. That is a hint for this rule, but in football and before the close.
- `atp-odds-momentum` backed the players who beat their odds over twelve months. It lost 4.1% per unit staked, and its worst fifth lost 2.2%. That order also fits an overreaction, but the gap could be chance.

Both read another signal: the first a trend in ratings, the second results against odds. This rule compares one price with the level of earlier prices, and it reads no result. So it starts its own family. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) has no figure on this, and none of its four ideas is this one.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The view of a match: the log-odds of the home player's chance in the closing price, after Shin's method. The price is Pinnacle's, or bet365's when Pinnacle has none. A match whose two inverse prices sum to less than 1 has no view.
- The ratings: on each Monday, a ridge regression of the views of the matches in the 365 days before it (`window: 365`). A match's weight halves every 90 days (`half_life: 90`), and the penalty on each squared rating is 1 (`shrink: 1`). A player is rated when he has at least 15 views in the window (`min_matches: 15`).
- The drop: the difference of the two players' ratings, minus the view in the price now.
- Bet: when both players are rated and the drop is at least 0.5 against one of them, one unit, 1% of the bankroll, on him (`gap: 0.5`, `unit_stake: 0.01`). For two equal players, a drop of 0.5 takes a chance from 50% to 38%.
- Guard: no bet at a price above Odds Portal's highest price, in the matches that have one (from 2010).
- tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on results.

**How the values were chosen.** They were set by hand. I counted the matches that gaps of 0.3, 0.4, 0.5, 0.6 and 0.8 select, and read their prices. I read no result or return of those matches.

## The result expected, and what refutes it

Expected: about 10,300 bets from 2007 to 2026, or 515 a year, at a median price of 3.25. The standard error of the return should be about 2.1 points, so only a true edge of 4% or more would show clearly.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the players win more often than their margin-free odds say, but the return is still negative, then the price does overreact, by less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on the other side: the opponent in each of the same matches. If the price moves too far, the marked-down player must return more than his opponent, each against random bets at the same prices.

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 10,303 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -7.7%, standard error 1.9 points | Harness's random bets: -7.5%, p = 0.56; the favourite: -3.8% |
| Bankroll Sharpe ratio | -0.94 | — |
| Return a year | -37.5% | Bills: +1.7% |
| Max drawdown | -100.0% | Cap: 50% |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 1 trial |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0 by four standard errors.
- **The price doesn't overreact.** The marked-down players won 32.1% of the bets that stood. Their odds, with the margin removed by Shin's method, gave them 31.9%. The gap is +0.2 points with a standard error of 0.4. So there is no clear smaller edge under the margin either: on average, the new price was right to leave the old level.
- **The loss is the cost of longshots.** The median price was 3.25, and random bets at the rule's own prices lost 7.9%.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on the opponent.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from about 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| The bet | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| The marked-down player (the rule) | 10,303 | -7.7% ± 1.9 | -7.9%, p = 0.44 | +0.2 ± 0.4 points |
| His opponent | 10,303 | -3.0% ± 0.8 | -2.3%, p = 0.82 | -0.2 ± 0.4 points |

If the price moves too far, the marked-down player must do better than his opponent, each against random bets at the same prices. He did 0.2 points better than his random bets, and the opponent did 0.7 points worse than his. Both gaps are within one standard error. So neither side of a large move in the price is worth a bet.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| 2007 to 2016 | 5,697 | -7.3% ± 2.7 | -8.1% |
| 2017 to 2026 | 4,606 | -8.1% ± 2.6 | -7.6% |
| At Pinnacle | 9,163 | -6.6% ± 2.0 | -7.2% |
| At bet365 | 1,140 | -15.9% ± 4.6 | -13.1% |
| At odds below 2 | 1,920 | +1.7% ± 1.7 | -2.5% |
| At odds from 2 to 5 | 5,324 | -4.7% ± 2.0 | -5.0% |
| At odds of 5 or more | 3,059 | -18.6% ± 5.3 | -16.9% |
| A drop from 0.5 to 0.8 | 6,290 | -4.8% ± 2.2 | -6.3% |
| A drop of 0.8 or more | 4,013 | -12.1% ± 3.4 | -10.7% |

The one split above 0 is the players who were marked down and were still favourites. They beat random bets at the same prices (p = 0.006), but their return is only one standard error above 0. It is one of nine splits chosen after the fact. A rule for them would be a new trial in this family, and only matches after 2026-12-13 could test it fairly. A larger drop didn't return more, which an overreaction would need. The thesis did not hold.

## What it did without

- **The reason for the drop.** The rows don't say whether a player was hurt or ill. News of injuries is under `wanted` in the spec.
- **The surface.** tennis-data gives it, but the replay's match doesn't carry it. So a clay player who is priced down on grass counts as marked down.
- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. If bettors overreact, it is more likely to show in the first quotes. Timed quotes are under `wanted` too.
- **The highest price before 2010.** Odds Portal's prices start in 2010, so the guard against wrong prices doesn't act before then.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 1,140 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
