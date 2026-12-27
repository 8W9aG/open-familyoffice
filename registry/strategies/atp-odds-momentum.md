# Back for a month the ATP players who beat their odds the most over twelve months

Draw `draw-1227134522`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar month: it makes one list of players at the start of each month, and the list holds until the next.

## In brief

- **Claim:** An ATP player who beat his closing odds over the last twelve months keeps beating them in the next month.
- **Rule:** Each month, back in every match each player in the best fifth by mean result minus odds over twelve months.
- **Result:** Sharpe -0.93 and -25.8% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 99.8%; rejected.

## The claim

An ATP player who won more than his closing odds implied over the last twelve months keeps doing so in the next month. So a bet on each of his matches in that month returns more than 0 per unit staked.

## The mechanism

A player's level changes: he grows up, changes his coach or recovers from an injury. Bettors see the wins, but they may anchor on his ranking, his name and his level of last year, and so move the price only part of the way. The prices then lag behind him while he improves. Price momentum in assets is often explained in the same way, as slow news. Tennis is a cleaner place to look than football. One person plays, so no transfer or team selection changes who is measured.

The bettors who lose to the rule are those who back the known opponent of an improving player.

The counter-claim is strong for three reasons:

- The results are public, and the closing price is the sharpest price of the match.
- Most of a player's surprise is luck. Over 40 matches, luck alone gives the mean surprise a standard error of about 0.07 wins a match. So the best fifth holds many players who were only lucky. If bettors chase recent winners, those players are overpriced.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/value-momentum-everywhere.md` (Asness, Moskowitz and Pedersen, 2013) and `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen, 2012): the past twelve months' return predicts the next month's across many assets. The rule takes its twelve-month window and one-month hold from them. Neither paper tests sport, so this is an analogy, not evidence.
- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds better than plain scaling. Plain scaling gives a longshot too high a chance. A ranking on it would then favour the players who are often the favourite.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little, so a rule that places many bets is easier to judge.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on bettors and players are general knowledge, not cited findings.

**What was known before.** `football-odds-beaters` backed the football teams that beat their odds over 19 matches, for a month. It was rejected with a large loss, so the prior for this rule is low. Its bets paid the margin on many longshots, and a team is not one person. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) gives the returns of favourites and longshots, but none by a player's past surprise. None of its four ideas is this one.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The surprise: 1 for a win or 0 for a loss, minus the player's chance in the closing odds after Shin's method. Only a completed match with prices counts.
- The list: on the first match date of a calendar month, rank the players with at least 20 counted matches in the 12 calendar months before (`window: 12`, `min_matches: 20`), by their mean surprise. List the best fifth, rounded down (`share: 0.2`).
- Bet: in each match of the month with exactly one listed player, one unit, 1% of the bankroll, on him (`unit_stake: 0.01`). A match between two listed players gets no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the matches that the list selects and read their prices, and read no result or return of those matches.

## The result expected, and what refutes it

Expected: about 13,200 bets from 2007 to 2026, or 660 a year, on about 19 listed players a month, at a median price of 1.7. The standard error of the return should be about 1 point, so a true edge of 3% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the listed players win more often than their margin-free odds say, but the return is still negative, then the prices do lag, by less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on the worst fifth: the players with the lowest mean surprise. If the prices lag behind a change in level, the best fifth must return more than the worst fifth, against bets at the same prices.

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 13,225 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.1%, standard error 1.0 point | Harness's random bets: -7.4%, p = 0.001; the favourite: -3.8% |
| Bankroll Sharpe ratio | -0.93 | — |
| Return a year | -25.8% | Bills: +1.7% |
| Max drawdown | -99.8% | Cap: 50% |
| Deflated Sharpe ratio | 0.00 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.29, p = 1.00 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0 by four standard errors.
- **The prices don't lag.** The listed players won 54.5% of the bets that stood. Their odds, with the margin removed by Shin's method, gave them 55.1%. The gap is -0.5 points with a standard error of 0.4. So there is no smaller edge under the margin either.
- **The harness's random bets flatter the rule.** They come from every price between the rule's lowest and highest (1.00 to 71), so they hold more longshots than the rule does. Against random bets at the rule's own prices (below), it did no better than chance.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on the worst fifth.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from at least 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| The list | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| Best fifth (the rule) | 13,225 | -4.1% ± 1.0 | -3.6%, p = 0.69 | -0.5 ± 0.4 points |
| Worst fifth | 10,040 | -2.2% ± 1.4 | -4.3%, p = 0.05 | +0.2 ± 0.5 points |

If the prices lag, the best fifth must return more than the worst. It returned 1.9 points less, with a standard error of 1.7. So the order is the wrong way round, but the gap could be chance. The worst fifth lost money too, so its opposite is no rule to bet on.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| 2007 to 2016 | 6,964 | -1.9% ± 1.5 | -3.8% |
| 2017 to 2026 | 6,261 | -6.6% ± 1.3 | -3.5% |
| At Pinnacle | 11,755 | -3.8% ± 1.1 | -3.2% |
| At bet365 | 1,470 | -6.8% ± 2.8 | -7.0% |
| At odds below 2 | 8,125 | -3.9% ± 0.7 | -2.2% |
| At odds from 2 to 5 | 4,152 | -3.8% ± 2.1 | -3.9% |
| At odds of 5 or more | 948 | -7.5% ± 8.4 | -14.6% |

Every split lost money. From 2017, and at odds below 2, the listed players did worse than others at the same prices. That fits bettors who chase recent winners, the second counter-claim. But these are two of seven splits, chosen after the fact. The thesis did not hold.

## What it did without

- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. If a lag exists, it is more likely in the first quotes. Timed quotes are under `wanted` in the spec.
- **The matches below the tour.** The table has no Challenger matches and no price for a qualifying match. So a player who improves there reaches the list late.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 1,470 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
