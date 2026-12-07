# Back a team in a bad month whose season had met its odds

## In brief

- **Claim:** A bad month is an overreaction when the team's season before it met its odds, so the paper's cutoffs should profit on such teams only.
- **Rule:** Bet one unit at the best price on a home team whose five-match COD is below 0.3, or an away team below 0.2, when its earlier season's COD is at least 0.5.
- **Result:** Sharpe -0.42 and -12.6% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98%; rejected.

## The claim

`football-cod-overreaction-deciles` ran the paper's own cutoffs on six divisions outside England: the home team when its five-match COD is below 0.3, and the away team when it is below 0.2. It lost 2.3% per unit staked. Its home bets were at 0 (+0.3%) and its away bets lost 6.2%. Its closing line value was -2.1%: after the bet, the price moved further against the team before kickoff. That is what the market does to a team that is really getting worse, not to a team that had bad luck.

A bad month is an overreaction only when it is chance. A low COD does not tell chance from a real decline: an injury, a sold player, a new coach. This revision adds one condition that separates them. The team's matches of the season before the five-match window must have met their odds: their COD, over all of those earlier matches, must be at least 0.5. Then the bad month is a short run against a longer record that the market had priced right, and the claim is that it is chance. The claim: on the same six divisions (D1, I1, I2, SP1, SP2 and G1), with the paper's home and away cutoffs, backing only such teams at the best price returns more than 0 per unit staked.

The condition is chosen after the last trial's result: its negative closing line value suggested it. The deflated Sharpe ratio counts this trial with the family's five others.

## The mechanism

The mechanism is the family's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds. The market's own price also learns from real news, and a real decline shows as a run that goes on. A team whose season so far met its odds has a longer record that says its true strength is near its price. A short bad run against that record is weak evidence of a decline, so a lengthened price is more likely to be an overreaction. The bettors who chase the last month's form lose to the rule. A team that was already below its odds before the month is left alone, because its bad month is more likely news that the market is right to price.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions up to the end of the 2017/18 season, so the split is at 2018, as in the rest of the family. With the whole season so far as the window, betting the lowest three COD deciles at home and the lowest two away made a profit over its sample. The text of the paper is not open. The rule is as `football-cod-overreaction`'s thesis gives the paper. The season condition is this unit's, not the paper's.
- The family's five trials: `football-cod-overreaction` (England, -1.4% per unit), `football-cod-overreaction-europe` (six divisions, -3.5%), `football-cod-overreaction-contrast` (ten divisions, -0.8%), `football-cod-overreaction-favourites` (twelve divisions, odds 2.0 or less, +2.8% a year) and `football-cod-overreaction-deciles` (six divisions, the paper's deciles, -2.3%).

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The month's COD: as in the family, over the last `window = 5` league matches of the same season and division, by convolution of the matches' normalised best prices. A team without 5 priced matches has no COD and is not bet.
- The season's COD: the same statistic over all of the team's earlier matches of the season, before those 5. A team with fewer than `min_prior = 5` earlier matches, or with an earlier match that has no prices, has no season COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its month's COD is below `alpha_home = 0.3`, and on the away team when its month's COD is below `alpha_away = 0.2`, each only when the team's season COD is at least `season_min = 0.5`, at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha_home: 0.3`, `alpha_away: 0.2`, `season_min: 0.5`, `min_prior: 5`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, before and after 2018, and a closing line value nearer 0 than `football-cod-overreaction-deciles`'s -2.1%.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 only before 2018, or if the return per unit staked is not above `football-cod-overreaction-deciles`'s -2.3% by more than one standard error.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 9,729 bets: the season condition keeps 42% of `football-cod-overreaction-deciles`'s 23,083 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.0% | `football-cod-overreaction-deciles`: -2.3%; random bets: -7.9%; the favourite at the average price: -4.6% |
| Mean closing line value | -2.4% | 38.3% of bets beat the closing line; `football-cod-overreaction-deciles`: -2.1% |
| Bankroll Sharpe ratio, over the bills | -0.42 | — |
| Max drawdown | -98.1% | — |
| Deflated Sharpe ratio | 0.000 | Level 0.95, over 6 trials in the family |
| Sharpe ratio to 2018 / after 2018 | -0.54 / +0.04 | Cash: +4.35 / +3.85 |
| Return per unit staked to 2018 / after 2018 | -4.2% / -0.4% | `football-cod-overreaction-deciles`: -2.1% / -2.8% |

The return per unit staked by side, with its standard error in points:

| Bets | Count | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| Home, month's COD below 0.3 | 5,942 | +0.2% | 1.6 |
| Away, month's COD below 0.2 | 3,787 | -8.1% | 2.9 |
| Home to 2018 / after 2018 | 4,220 / 1,722 | +0.3% / -0.1% | 1.8 / 3.1 |
| Away to 2018 / after 2018 | 2,649 / 1,138 | -11.2% / -0.8% | 3.4 / 5.4 |
| The deciles rule's bets that this rule drops | 13,354 | -1.7% | 1.4 |

- **The thesis does not hold.** The bets that the season condition keeps return -3.0% per unit staked. The bets that it drops, on teams whose season before the month was below its odds or too short, return -1.7%. The condition kept the worse half, not the better one. The difference is under one standard error, so the condition did nothing that can be told from chance.
- **The price still moves against the bet.** The closing line value is -2.4%, a little worse than the deciles rule's -2.1%. So a team with a good season and a bad month is not a team whose bad month the market later forgives. The market goes on lengthening its odds to kickoff, as it does for every team in the family's trials.
- **The home side is at 0 again.** The home bets return +0.2%, as the deciles rule's home bets did (+0.3%). The season condition does not change them.
- **The away side loses more.** The away bets return -8.1%, against -6.2% for the deciles rule, and -11.2% to 2018.
- **After the source's date it is near 0, but no better than cash.** After 2018, 2,860 bets return -0.4% (standard error 2.8 points), and the Sharpe ratio is +0.04 against cash's +3.85. The away bets' loss is small after 2018, but on 1,138 bets its standard error is 5.4 points.
- **Its gain over random bets is the best price,** as in the family's other trials. The bookmakers' mean margin is 6.2%, and random bets lose 7.9%.

## What it did without

- **The season's record.** The season's COD reads only the league matches of the same season and division before the month. Early in a season it has no record, so the rule bets nothing in a team's first ten matches. Last season's record, or a rating such as Elo, would give a longer record, but it would also carry over the changes of a summer: sold players and new coaches.
- **The cause of a bad run.** The condition is a stand-in for chance against news. Injury and team news would separate them directly. No registered dataset has them.
- **The paper's text, the window and the divisions** are as `football-cod-overreaction-deciles` gives them: the paper is not open, the window is five matches, and six of its 20 divisions are registered.

## Literature

- Wheatcroft (2020) has an open literature issue, #1467. No new source is cited.
