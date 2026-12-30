# Back for a quarter the ATP players who beat their odds in that quarter of past years

Draw `draw-1230144524`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one list of players at the start of each quarter, and the list holds until the next.

## The claim

An ATP player who beat his closing odds more in one calendar quarter than in the rest of the year, over the last three years, does so again when that quarter returns. So a bet on each of his matches in that quarter returns more than 0 per unit staked.

## The mechanism

The tour's calendar gives each quarter its own courts. The first has hard courts and then the clay of South America. The second has clay and grass. The third is mostly hard courts, and the fourth is hard courts, many of them indoors. A player's game suits some courts better than others, and that changes slowly. Bettors may price him on his ranking and his latest results, which come from the courts of the quarter before. Then the price of a specialist lags each year when his season starts.

The bettors who lose to the rule are those who back the better-known or better-ranked opponent of a specialist in his own season.

The counter-claim is strong for three reasons:

- Everyone knows who the clay-court players are, and the closing price is the sharpest price of the match.
- Most of a player's tilt is luck. With 15 to 40 matches in a season's sample, luck alone gives his mean surprise a standard error of about 0.07 to 0.12 wins a match.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds better than plain scaling. Plain scaling would favour the players who are often the favourite.
- `docs/literature/jkp-replication-crisis.md` (Jensen, Kelly and Pedersen): seasonality is one of the 3 themes of 13 in stock returns that did not replicate at 75% or more. The rule has the shape of a return seasonality, so this lowers its prior. It is an analogy, not evidence on sport.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little, so a rule that places many bets is easier to judge.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on courts and bettors are general knowledge, not cited findings.

**What was known before.** `atp-odds-momentum` backed the players with the best mean surprise over twelve months, whatever the season. It was rejected, with -4.1% per unit staked, and its best fifth did worse than its worst. This rule takes a player's all-year surprise out, so it doesn't rank on the same thing. But the same prices gave no lag there, so the prior is low. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) has an idea near this one: a surface rating against the close. That idea rates players on each surface and bets on the gap to the price. This rule has no rating and reads no surface, because the replay's match carries none. The report gives no return by a player's season, so I saw no result that bears on the rule. It does say that Pinnacle's favourite lost money on every surface.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The surprise: 1 for a win or 0 for a loss, minus the player's chance in the closing odds after Shin's method. Only a completed match with prices counts.
- The tilt: a player's mean surprise in the same calendar quarter of the last three years (`years: 3`), minus his mean surprise in the other nine quarters of that window.
- The list: on the first match date of a calendar quarter, rank by tilt the players with at least 15 counted matches in each of the two parts (`min_matches: 15`). List the best fifth, rounded down (`share: 0.2`).
- Bet: in each match of the quarter with exactly one listed player, one unit, 1% of the bankroll, on him (`unit_stake: 0.01`). A match between two listed players gets no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the players with at least 10, 15 and 20 matches, and the bets that the list selects, and read those bets' prices. I read no result or return of those bets.

## The result expected, and what refutes it

Expected: about 8,800 bets from 2008 to 2026, on about 20 listed players a quarter and 10 in the fourth, at a median price of 1.8. The standard error of the return should be about 1.4 points, so a true edge of 4% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the listed players win more often than their margin-free odds say, but the return is still negative, then the prices do leave out part of the season, by less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on the worst fifth: the players with the lowest tilt. If the prices lag behind a player's season, the best fifth must return more than the worst fifth.
