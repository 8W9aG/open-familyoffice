# Back the away team in midweek matches

Draw `draw-1202231113`: an explore draw for a weekly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The weekly horizon is the rule's clock: it reads only the day of the week of each match.

## In brief

- **Claim:** The home advantage is smaller in midweek, but bookmakers price it the same on every day, so the away team is too long.
- **Rule:** Bet one unit on the away team at the best pre-match price in each league match on a Tuesday, a Wednesday or a Thursday.
- **Result:** Sharpe -0.53 and -21.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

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

## The result

Rejected. Run on 2000-08-12 to 2026-05-24, 4,760 match dates, with 11,120 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.7% | Random bets: -6.7%; the favourite at the average price: -5.2% |
| Mean closing line value | -2.4% | 37.0% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.53 | Cash: +3.24 |
| Max drawdown | -99.8% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95 |
| Sharpe ratio to 2017 / after 2017 | -0.54 / -0.52 | Cash: +2.87 / +3.86 |

A diagnostic outside the harness took every match with a best price and found the return per unit staked of each side by day. Midweek is Tuesday to Thursday, the weekend is Saturday and Sunday. Its midweek away bets are the unit's 11,120 bets.

| Bet at the best price | Midweek | Weekend | Monday and Friday |
| --- | --- | --- | --- |
| Away, all years | -4.7% (11,120) | -3.4% (37,223) | -5.4% (4,319) |
| Away, to 2017 / after | -4.8% / -4.4% | -3.9% / -2.2% | -4.7% / -6.7% |
| Home, all years | -4.8% (11,120) | -2.8% (37,223) | -2.3% (4,319) |
| Home, to 2017 / after | -6.4% / -1.8% | -3.5% / -1.5% | -2.8% / -1.4% |

- **It loses.** The away team in midweek, at the best price, loses 4.7% per unit staked. That is better than random bets (-6.7%), but most of the gain is the best price, not the day.
- **The weak form fails too.** Away bets lose more in midweek (-4.7%) than at the weekend (-3.4%), before 2017 and after it. Home bets also lose more in midweek. Midweek prices are worse for both sides, so the margin is larger, and the rule pays more of it.
- **Any midweek shift is small.** At the weekend, home bets do 0.6 points better than away bets. In midweek, they do 0.1 points worse. So midweek moves value toward the away team by about 0.7 points. With a standard error of about 1.5 points on 11,120 longshot-sized bets, this is no evidence of the effect. It is far too small to beat the margin.
- Its closing line value is -2.4%, and only 37.0% of its bets beat the closing odds. The price of the midweek away team lengthens between the pre-closing quote and kickoff: the market moves away from it, not toward it.
- **After the source's date** it does not hold: the Sharpe ratio is -0.52 after 2017 and -0.54 before.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.00, below 0.95.

## What it did without

- **The league.** The paper's evidence is the Bundesliga, where nearly every match is at the weekend and a midweek round is rare. In England, the Championship and Leagues One and Two play full Tuesday rounds all season. A midweek match there is routine, so the crowd and the preparation may differ less from the weekend. Only E0 to E3 are registered.
- **The days.** The abstract does not say which days are midweek. Tuesday to Thursday was chosen before the test. No other set was run.
- **Rest.** The rule reads the day, not each team's rest. Cup and European matches are not in football-data's league files, so a team's days since its last match can't be measured from them.
- **The exchange.** The Betfair exchange is left out, as in the sibling units, because of its commission.

## Literature issues

- Issue #1475: Krumer and Lechner (2018), the source.
- Issue #1476: Fischer and Haucap (2022), the mechanism's evidence that the odds are slow to price a change in the home advantage.

## Note, 2026-12-03

The revision `football-midweek-away-top-flights` (D1, I1 and SP1) made the family 2 trials. The rerun moved this unit's recorded Sharpe ratio to -0.59 and its deflated Sharpe ratio to 0.00. Its verdict is still rejected.
