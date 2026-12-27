# Back for a month the ATP players who beat their odds the most over twelve months

Draw `draw-1227134522`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar month: it makes one list of players at the start of each month, and the list holds until the next.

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
