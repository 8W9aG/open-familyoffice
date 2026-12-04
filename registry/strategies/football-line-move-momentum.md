# Back the team that the closing line moved toward over the last month

Draw `draw-1204094135`: an explore draw for a monthly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the rule's clock: it reads each team's matches in the last 31 days.

## The claim

When Pinnacle's price on a team shortened from its pre-closing odds to its closing odds in the team's league matches of the last 31 days, by a mean of at least 2 percentage points of win probability, the team wins its next match more often than the next pre-closing odds say. So back that team, one unit, at the best pre-closing price among the individual bookmakers. Over the twelve registered divisions, the return per unit staked is above 0.

## The mechanism

The pre-closing odds come out days before a match. They come mostly from the bookmakers' ratings of the teams. The closing odds hold what the informed bettors added in the days before kick-off: team news, injuries and their own ratings. The closing price is a better forecast than the opening price (`docs/literature/football-data.md`, on closing line value). So a move from the pre-closing to the closing price is information. When a team's price moves the same way in match after match, the informed bettors rate the team higher than the bookmakers' ratings do, again and again. If the bookmakers set the next pre-closing price from ratings that adjust slowly, the price stays too long, and the move repeats. The ones who lose to the rule are the bookmakers who post the slow price, and the bettors who take the other side of it.

The counter-claim is that the bookmakers use the closing price of the last match when they set the next opening price. Then the move does not repeat, and the rule pays the margin for nothing.

## The sources

- Moskowitz, T. J., "Asset Pricing and Sports Betting", *Journal of Finance* 76(6), 2021. It studies momentum, value and size in the movement of betting lines from open to close, in American sports. Its page refused the fetch, so its sample end and its publication date are not given here, and the spec gives no `source`. The rule is this unit's own: the paper did not test a team's past line moves in football. A literature issue asks for a copy.
- `football-favourites-pinnacle-value` and `football-odds-dispersion`: Pinnacle's margin-free odds and the consensus are close to fair, so a rule must find a price that is not.
- `football-rest-advantage`: the same best-price bet. Every side at the best price loses about 2% to 5% per unit staked, so the rule must beat that cost.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk.
- Move of a team in a past match: Pinnacle's closing win probability for the team less its pre-closing win probability. Each is Pinnacle's home, draw and away odds as probabilities scaled to sum to 1. A match with no full set of Pinnacle pre-closing and closing odds has no move. Pinnacle has closing odds from 2012/13.
- Momentum of a team: the mean move over its league matches in the same division in the `window_days: 31` days before the match date. The team needs at least `min_matches: 2` matches with a move, else it has no momentum.
- Bet: when one team's momentum is at least `min_move: 0.02`, and the other team's is not, bet one unit, 1% of the bankroll, on that team to win, home or away, at the best pre-closing price among the individual bookmakers (the books of `football-favourites-best-price`: not the `Avg` or `Max` summaries and not the Betfair exchange). When both teams or neither team pass, there is no bet. The draw is not bet.
- No bet on a match from 23 July 2025 on, when football-data says Pinnacle's odds are out of date (`PINNACLE_STALE_FROM`).
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_days: 31`, `min_matches: 2`, `min_move: 0.02`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 on the backed team, and a mean closing line value above 0, because its price keeps shortening before kick-off.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but the mechanism supported, if the bets beat the closing line on average and still lose: then the move repeats, but less than the margin.
