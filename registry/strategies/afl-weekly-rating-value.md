# Back the AFL side that a weekly rating and the opening price together make worth more than its odds

Draw `draw-1223194243`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test on prices. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: the ratings are fitted once a week, and hold until the next.

## The claim

The opening price of an AFL match leaves out part of what the teams' recent margins say. So an average of a margin rating's probability and the opening price's probability forecasts the winner better than the opening price alone. Where that average makes a side worth at least 2% more than its odds, backing the side at the opening price returns more than 0 per unit staked.

## The mechanism

A bookmaker opens a market days before the match, at low limits. It then lets the bettors' money correct the price. So the opening price is a first estimate, and the bookmaker accepts some error in it because the early bets are small. The ones who lose to the rule are the bookmaker's opening line, and the bettors who take the other side of it.

The price is averaged with the rating because each knows something that the other doesn't. The rating knows only the margins and who played whom. The price also knows injuries, line-ups and venues. A rule that trusts the rating alone bets most where the price knows of something that the rating can't see, and that is how `football-elo-disagreement` lost.

The counter-claim is strong for three reasons:

- Results are public, and rating models are common. A bookmaker surely has one.
- The two rating rules on football in this registry, `football-elo-disagreement` and `dixon-coles-football`, lost to the odds. Their prices were taken a day or more after opening, so an opening price is a softer target, but maybe not soft enough.
- The bookmaker's margin of about 4% must be beaten.

## The sources

- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): a bettor can profit with a model less accurate than the bookmaker, when the errors of the two are not strongly correlated.
- `docs/literature/football-betting-efficiency.md` (Angelini and De Angelis, 2019): most football leagues are close to efficient at mean odds, which supports the counter-claim.
- `football-massey-rating-table` in this registry uses a least-squares rating of goal margins. This rule adds a decay, a shrinkage and a clock.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. No web search was made, because the run was unattended. The statements on how bookmakers open a market are general knowledge, not cited findings.

**The dependency graph.** AFL has no ticker report in `docs/tickers/`, and match tables are not price series, so the thesis uses no graph edge.

## The exact rule

- Ticker: AFL. The results are AFL Tables', and the prices are aussportsbetting's.
- The clock: the ratings are fitted once for each week, Monday to Sunday, from matches before that Monday. They hold for the whole week.
- The rating: a ridge regression of the home margin in points on the two teams (+1 for home, -1 for away) and on a home advantage. The home advantage applies only when the two teams come from different states, because many Victorian teams share grounds. A match's weight halves every `half_life: 90` days. The penalty on each team's squared rating is `shrink: 2`, and the home advantage has none. Matches more than three years before the Monday are left out: their weight is below 0.1%.
- The rating's probability that the home team wins: the normal distribution function of the expected margin divided by `spread: 38` points.
- The price's probability: the opening prices with the margin removed by Shin's method (`odds.probabilities`).
- The forecast: `weight: 0.5` of the rating's probability plus the rest of the price's.
- Bet: one unit, 1% of the bankroll, on a side whose forecast probability times its price is at least 1 plus `min_edge: 0.02`. The two sides can't both pass, because of the margin.
- Price: the bookmaker's opening head-to-head price, which is Pinnacle's before 2 April 2018 and bet365's from that day. Prices start on 22 March 2013. A dead heat pays half the stake at the price.
- Benchmark: cash.
- Parameters: `half_life: 90`, `shrink: 2`, `spread: 38`, `weight: 0.5`, `min_edge: 0.02`, `unit_stake: 0.01`. No other value is run on prices.

**How the values were chosen.** `half_life`, `shrink` and `spread` come from matches of 2000 to 2012 only, each week forecast from the weeks before it. No price exists in those years, and no match from 2013 on was read. A grid of 27 pairs of half-life (45 to 730 days) and shrinkage (1 to 8) gave the lowest log loss, 0.587, at 90 days and 2, inside the grid. The error of the margin there was 37.9 points. `weight` and `min_edge` were set by hand, with no test.

**What was known before.** The write-up of `afl-conversion-luck` says that AFL's opening odds score 0.578 against 0.566 for the closing odds. That gap is why this thesis looks at the opening price. It was measured on the same matches that this backtest uses, so it is a hint that the opening price can be beaten, but not a hint about this rating.

## The result expected, and what refutes it

Expected: 60 to 80 bets a season, a return per unit staked above 0, a lower log loss than the opening price, and a mean closing line value above that of a bet with no information (-5.8%, from `afl-conversion-luck`).

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the return is negative but the closing line value is clearly above -5.8%, then the rating holds information that the opening price lacks, but less than the margin.

**One check fixed now.** The sheet doesn't say when a price opened. If some opened before the last matches of the week before, the rule would bet with results that the price could not know. So, whatever the result, the rule is run once more outside the harness with ratings one week older. If a profit disappears there, it is not evidence for the claim.
