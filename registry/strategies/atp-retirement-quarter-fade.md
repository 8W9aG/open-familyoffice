# Fade for a quarter the ATP player who retired hurt in the quarter before

Draw `draw-1227044555`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one list of players at the start of each quarter, and the list holds until the next.

## The claim

An ATP player who retired from a match in one quarter carries part of the injury into the next quarter, and the closing odds leave out part of that. So a bet on each of his opponents through that next quarter returns more than 0 per unit staked.

## The mechanism

A player who stops in the middle of a match gives up the prize money and the ranking points of a win, so most retirements are a real injury or illness. Many injuries take weeks to heal, and some come back. A player still has reasons to return early: his ranking points expire after a year, and a main draw pays its first-round losers. So some listed players start matches below their usual level.

The bettors who lose to the rule rate a player by his ranking and his past results, which were earned when he was healthy. News of an injury is loud on the day of the retirement. Weeks later, it is a detail that a casual bettor does not look up.

The counter-claim is strong for three reasons:

- A retirement is public, and the closing price is the sharpest price of the match.
- The list is coarse. It holds a player with a cramp beside one with a torn muscle, and it holds players who healed long before the quarter's end. The worst injured don't play at all, so the rule can't bet against them.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/favourite-longshot-bias.md` (Snowberg and Wolfers, 2010): prices overrate longshots. An opponent who is a longshot starts with this bias against the rule.
- `docs/literature/kelly-parameter-uncertainty.md` (Baker and McHale, 2013): a model of ATP matches on ranking points forecast worse than the bookmaker. So this rule uses no rating, only the retirements.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little, so a rule that places many bets is easier to judge.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on injuries, ranking points and bettors are general knowledge, not cited findings.

**What was known before.** `docs/tickers/ATP.md` (`data_through: 2026-12-13`) counts 1,779 retirements in 58,709 matches. It gives the returns of the matches that ended in a retirement, not those of the player's later matches. None of its four ideas is this one. `atp-deep-run-fade` backed the opponent of a tired player and was rejected, with a return that couldn't be told from 0.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The quarter: a calendar quarter, by the match's UTC date.
- The list: on the first match date of a quarter, each player who lost at least one match by retirement in the quarter before (`min_retirements: 1`). A walkover and a disqualification don't count, because their reasons vary more.
- Bet: in each match of the quarter with exactly one listed player, one unit, 1% of the bankroll, on his opponent (`unit_stake: 0.01`). A match between two listed players gets no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the matches that the list selects, and read no result or return of those matches.

## The result expected, and what refutes it

Expected: about 10,500 bets from 2007 to 2026, or 540 a year, on about 20 listed players a quarter. The standard error of the return should be 1 to 2 points, so a true edge of 4% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the return is negative but clearly above that of random bets at the same prices, then the odds do leave out some of the injury, but less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on a stale list: the players who retired two quarters before, and not in the quarter before. If a lasting injury is the cause, the fresh list must return more than the stale one.
