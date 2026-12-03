# Back promoted teams away from home in the first quarter of the season

Draw `draw-1203010111`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The quarterly horizon is the rule's clock: it bets only in the first quarter of each season, the first 9 league matches of a newly promoted team.

## The claim

At the start of a season, bookmakers underrate the teams that were just promoted. They price a promoted team from what it did in the lower division and from the record of past promoted teams, and they learn how strong it is only as its matches are played. So back a newly promoted team, one unit, at the best pre-match price among individual bookmakers, in each of its away matches among its first 9 league matches of the season. Over the Bundesliga (D1) and Serie A (I1), the return per unit staked is above 0.

## The mechanism

A promoted team changes its squad in the summer and plays opponents it did not meet the season before. Its strength in the new league is the least known of any team's when the season starts. Deutscher, Frick and Ötting (2018) find that the odds underrate promoted teams at the very start of a Bundesliga season, most of all in their away matches, and that the bookmakers correct this within the season. Winkelmann, Ötting and Deutscher (2020) find the same positive effect of betting on promoted teams away at the very start of the season in Germany, and say "the same result holds" for Italy. The ones who lose to the rule are the bettors who back the established home team against a promoted visitor, at a price that assumes the promoted team is weak.

## The sources

- Deutscher, C., Frick, B. and Ötting, M. (2018), "Betting market inefficiencies are short-lived in German professional football", Applied Economics 50(30), 3240 to 3246, doi:10.1080/00036846.2017.1418082. The page gives the date as 2018, so the publication is given as 2018. Its abstract says: "We analyse odds from German first division Bundesliga soccer for the seasons from 2002/03 to 2015/16", and that "betting on recently promoted team wins generates temporarily positive returns, especially for away games". Its sample end is the end of the 2015/16 season, so the split is at 2016. The full text is paywalled. Only the abstract was read, so its exact window of matchdays and its odds are not known here.
- Winkelmann, D., Ötting, M. and Deutscher, C. (2020), "Short and long-term biases in European football pre-game betting markets", Bielefeld University Working Papers in Economics and Management No. 06-2020, August 2020. With football-data.co.uk's average odds for the big five leagues from 2005/06 to 2018/19, it finds "significantly increased chances betting on recently promoted teams in their away games at the very beginning of the season in Germany", and says "the same result holds for the Italian Serie A". It also says that the effect occurs "in only three of the fourteen seasons" in Germany. It is a check of the main source, not the source of the dates.
- `football-favourites-best-price`, `football-midweek-away` and their siblings: the same best-price rule for the bet. They all lost; random bets lose about 6.7% per unit staked.

## The exact rule

- Tickers: D1 (Bundesliga) and I1 (Serie A) from football-data.co.uk, on pre-closing odds. D1 is registered in this PR.
- Promoted team: a team in this season's division that played no match in the same division the season before. The first season in the data has no season before, so it is not bet. The rule reads only matches played before the date.
- First quarter: the promoted team's first 9 league matches of the season, counted from the matches played before the date (34 rounds in the Bundesliga, 38 in Serie A, so 9 is about a quarter of each).
- Bet: one unit, 1% of the bankroll, on the promoted team to win, in each of its away matches within its first quarter, at the best price. A match between two promoted teams is not bet, as in Winkelmann et al. Home matches of promoted teams, draws, and all other matches are not bet.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the sibling units.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `matches: 9`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the sources: a return per unit staked above 0 on the promoted teams' early away bets, before 2016 at least. A weaker result that still supports the mechanism: those bets lose less than the same teams' away bets later in the season.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2016 but not after it.
