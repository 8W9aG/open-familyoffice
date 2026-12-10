## The claim

A club just relegated from the top division is overbet on its name in its first season in the second division, so its price is too short and its opponent's price is too long. So back the opponent: the club that was not relegated, one unit, at the best pre-match price among individual bookmakers, in each league match of a relegated club against a club that was not relegated. Over the Championship (E1), the 2. Bundesliga (D2), Serie B (I2) and the Segunda División (SP2), the return per unit staked is above 0.

This is a revision of `football-relegated-clubs`, and a new trial in its family. That unit backed the relegated club in the same matches.

## The mechanism

`football-relegated-clubs` tested the story of Forrest and Simmons (2008): a bookmaker shades the price of a club with many supporters up, to win their bets. That unit was rejected. Backing the relegated club lost 4.1% per unit staked. Its mean closing line value was -2.3%, and only 38.0% of its bets beat the closing price. So the price on the relegated club lengthened toward kickoff, in every division, on both sides and in both periods. That is the other story that the unit's mechanism named: a fallen big club is overbet on its name, and the market corrects its price before kickoff.

If the pre-closing price on the relegated club is too short, the price on its opponent is too long at the same time. The opponent is the smaller club, and most bettors don't support it. The ones who lose to this rule are the bettors who back the fallen big club on its name at the short price, and the bookmakers who take the opponent's side at a price that the closing market makes shorter.

The case against it: the relegated club's bets lost less than a random bet (-4.1% against -7.2%). So the relegated club's price did not carry more of the margin than an average price. The opponent is usually the underdog, and the favourite-longshot bias makes an underdog's bet lose more than a favourite's. The closing line value can be above 0 while the return stays below 0.

## The sources

- `football-relegated-clubs` (this repo): the parent unit, rejected. Its record and its diagnostic give the closing line value of -2.3% and the returns by side, division and period. This revision was chosen after that result was known, so the parent's whole sample, 2000-08-11 to 2026-05-31, is in sample for the idea. It is counted as a second trial of the family.
- Forrest, D. and Simmons, R. (2008), "Sentiment in the betting market on Spanish football", Applied Economics 40(1), 119 to 126, doi:10.1080/00036840701522895. This is the parent's source. This unit tests the opposite sign of the effect that the source found, so the spec doesn't set `source`. The source's sample end is not known.
- The sibling football units: the same best-price rule for the bet. Random bets lose about 7% per unit staked.

## The exact rule

- Tickers: the second divisions E1, D2, I2 and SP2, and their top divisions E0, D1, I1 and SP1, from football-data.co.uk, on pre-closing odds. The top divisions are read only to find the relegated clubs. No top-division match is forecast or bet.
- Relegated club: a club in this season's second division that played in the paired top division the season before (E0 for E1, D1 for D2, I1 for I2, SP1 for SP2), the same test as the parent's. The rule reads only matches played before the date.
- Bet: one unit, 1% of the bankroll, on the club that was not relegated to win, in each league match between a relegated club and a club that was not relegated, at home and away, at the best price. A match between two relegated clubs is not bet. Draws, the relegated club, and all other matches are not bet. So the matches are exactly the parent's 10,995 bets, and only the side changes.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the parent.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1, for each second-division match, as in the parent.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a mean closing line value above 0, as the price on the opponent shortens toward kickoff, and a return per unit staked above 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. If the closing line value is above 0 but the return is below 0, the price moves as the claim says but the move is smaller than the margin, and the rule is rejected.
