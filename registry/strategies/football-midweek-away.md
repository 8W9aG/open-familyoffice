# Back the away team in midweek matches

Draw `draw-1202231113`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the day of the week of each match.

## The claim

The home advantage is smaller in a match played in the middle of the week than in one played at the weekend. Bookmakers price the home advantage the same on every day, so in a midweek match the away team's odds are too long. So back the away team, one unit, at the best pre-match price among individual bookmakers, in each league match played on a Tuesday, a Wednesday or a Thursday. Over the four English divisions, the return per unit staked is above 0.

## The mechanism

Krumer and Lechner (2018) find that the usual home advantage disappears in Bundesliga matches played in the middle of the week. Midweek matches have fewer spectators, and the home team gets less support from its crowd. The players also have less time to recover and prepare, which takes away the routine of a home week. Fischer and Haucap (2022) find that betting odds were slow to price the loss of the home advantage when there were no spectators at all. If the market prices one home advantage for every match, from the full season's average, the home team is too short and the away team too long in midweek. The ones who lose to the rule are the bettors who back the home team in midweek at a price that assumes a weekend crowd.

## The sources

- Krumer, A. and Lechner, M. (2018), "Midweek effect on soccer performance: Evidence from the German Bundesliga", Economic Inquiry 56(1), 193 to 207, doi:10.1111/ecin.12465. The issue is dated January 2018, so the publication is given as 2018. Its data are 2,013 Bundesliga matches from the 2007–2008 season to the 2016–2017 season. Its sample end is given as the end of the 2016–2017 season, so the split is at 2017. Its abstract says that "the usual home advantage disappears when the game is in the middle of the week instead of being on the weekend". It does not test betting odds, and the abstract does not say which days are midweek. An earlier working paper (St. Gallen Economics Working Paper 1609, 2016) has 1,908 matches to 2015–16.
- Fischer, K. and Haucap, J. (2022), "Home advantage in professional soccer and betting market efficiency: The role of spectator crowds", Kyklos 75(2), 294 to 316, doi:10.1111/kykl.12291. With 6,120 German matches from 2011/12 to 2020/21, it finds that the odds did not price the loss of the home advantage in the first matches without spectators, but did price it in the long run. It supports the mechanism (the crowd makes the home advantage) and the price channel (the odds are slow to price a change in it).
- `football-favourites-best-price`, `football-odds-dispersion` and `football-cod-overreaction`: the same divisions and the same best-price rule for the bet. They lost 1.8%, and 1.4% per unit staked; random bets lose about 6.7%.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on pre-closing odds.
- Midweek: a match whose date is a Tuesday, a Wednesday or a Thursday (`first_day: 1` to `last_day: 3`, with Monday as 0). Monday and Friday matches are mostly single televised matches moved from the weekend, so they are not midweek. The paper's abstract does not define the days, so this is the rule's own choice, made before the test.
- Best price: the highest odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange.
- Bet: one unit, 1% of the bankroll, on the away team of every midweek match, at its best price. Home teams and draws are not bet. Weekend matches are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `first_day: 1`, `last_day: 3`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0 on midweek away bets, both before and after 2017. A weaker result that still supports the mechanism: midweek away bets lose less than away bets at the weekend.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 2017 but not after it.
