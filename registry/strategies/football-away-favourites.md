# Back the away team when the market makes it the favourite

Draw `draw-1203035849`: an explore draw for a daily strategy in the sports betting market. The draw suggested the divisions that no strategy uses much yet: the Bundesliga (D1), Serie B (I2), the Segunda División (SP2), the Greek Super League (G1) and La Liga (SP1). This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates.

## The claim

When the away team is the favourite, the bookmakers underestimate its chance to win. So back the away team, one unit, at the best pre-match price among individual bookmakers, in each league match where the bookmakers' mean odds on the away team are below their mean odds on the home team. Over the five divisions, the return per unit staked is above 0.

## The mechanism

Bettors and bookmakers know that the home team has an advantage, and they price it into every match. An away favourite is a team strong enough to be the favourite in spite of that advantage. If the market gives the home advantage too much weight in these matches, or if home fans bet on their team and bookmakers shade the price to balance their book, the away favourite's odds are too long. The ones who lose to the rule are the bettors who back the home underdog or the draw at prices set by a home advantage that is too large for a mismatch.

The favourite-longshot bias works with the claim: in this registry, favourites at the best price lose less than other bets (`football-favourites-best-price`), so an away favourite starts from a small loss, not from the bookmaker's full margin.

## The sources

- Vlastakis, N., Dotsis, G. and Markellos, R. N. (2009), "How efficient is the European football betting market? Evidence from arbitrage and trading strategies", Journal of Forecasting 28(5), 426 to 444, doi:10.1002/for.1085. EconPapers gives the issue as 2009, volume 28, issue 5, so the publication is given as 2009. Its abstract says that the paper tests forecasts from the online and fixed odds of six major bookmakers, and that simple trading rules give significant positive returns. A later paper (below) reads its finding as an away-favourite bias: the market underestimates the chance of a favourite that plays away from home. The full text is behind Wiley's paywall and could not be read. So its exact definition of a favourite, its leagues and its seasons are not known here, and no sample end is given. The split is at the publication, 2009.
- Daunhawer, I., Schoch, D. and Kosub, S. (2017), "Biases in the football betting market", SSRN technical report, doi:10.2139/ssrn.2977118. With odds from many matches and bookmakers, it confirms the favourite-longshot bias but finds little evidence of the away-favourite bias. It is the result that would refute the claim.
- `football-favourites-best-price`, `football-favourites-southern-europe` and `football-ghost-games-away`: the same best-price rule for the bet. The first two back favourites home and away and lose about 1% to 2% per unit staked. The third backs every away team in 2020/21 and is rejected.

## The exact rule

- Tickers: D1, I2, SP2, G1 and SP1 from football-data.co.uk, on pre-closing odds.
- Away favourite: a match where the mean of the away odds across the individual bookmakers is below the mean of the home odds. The mean, not the best price, defines the favourite, so one bookmaker's stray price can't make a team the favourite. The paper's own definition isn't known here, so this is the rule's own choice, made before the test.
- Best price: the highest away odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summaries and not the Betfair exchange.
- Bet: one unit, 1% of the bankroll, on the away team of every away-favourite match, at its best price. Home teams, draws and other matches are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `unit_stake: 0.01`. No threshold is tuned. No other rule is run.

## The result expected, and what refutes it

Expected, from Vlastakis, Dotsis and Markellos: a return per unit staked above 0, before and after 2009. A weaker result that still supports the mechanism: away favourites lose less per unit staked than home favourites in the same odds range.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level, as Daunhawer, Schoch and Kosub would predict. It is weakened if the return is above 0 before 2009 but not after it.
