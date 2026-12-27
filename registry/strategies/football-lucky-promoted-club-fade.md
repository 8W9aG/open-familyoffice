# Back the opponents of lucky promoted clubs in the first month of the season

Draw `draw-1227002047`: a revise draw for a monthly strategy in the sports betting market, of `football-promoted-club-fade`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-promoted-away-start`), the fourth.

## In brief

- **Claim:** A promoted club that took more points than its goal difference explains is priced too short in its first month up.
- **Rule:** Bet one unit at the best pre-match price on the opponent of each such club, in the first 31 days of the season, in six divisions.
- **Result:** Sharpe -0.30 and -1.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 52%; rejected.

## What failed before

`football-promoted-club-fade` backed the opponent of every newly promoted club, in every match of the season. It lost 3.7% per unit staked over 32,306 bets, and the bankroll fell by 100%. Three things failed:

1. **It treated all promoted clubs alike.** Its write-up names this under "What the unit did without". A club that earned its rise and a club that had luck are both bet against.
2. **It bet all season.** The price takes in the new season's results within weeks, so most of its bets had no reason to win.
3. **It placed about 1,250 bets a season.** At a loss on each unit, that many bets ruins the bankroll.

`football-promoted-club-fade-pinnacle-value` then changed the price that the rule accepts. It lost 2.2% per unit staked. Its write-up says that more trials in this family need new data on the promoted club itself, not another price rule. This trial uses such data: the club's record in the tier below, which no trial in the family has read.

## The claim

A promoted club that took more points than its goal difference explains was partly lucky. In the first month of the next season, its price is too short. So a bet on its opponent at the best pre-match price returns more than its cost.

## The mechanism

Clubs go up on points, not on goal difference. So the clubs that go up are chosen partly for luck: close wins that could have been draws. Goal difference measures strength with less noise than points (Heuer and Rubner, 2009). A club above the line that joins points to goal difference is likely to be weaker than its place in the table says.

In August the price has little else to rest on than last season's table and the story of the rise. The bettors who back the lucky club on its place in that table lose to this rule, and so does a bookmaker that shades its price toward them. After a month, the new results correct the price, and the reason to bet is gone.

The case against it:

- Deutscher, Frick and Ötting (2018) find that the odds underrate promoted clubs at the start of a Bundesliga season. This rule bets against them at that time. It can win only if luck, not promotion, is what the price misses.
- The market may read goal difference already. It is printed in every table.
- The best price still holds a margin. Random bets at matched prices lost about 9% per unit staked in the parent's test.

## The sources

- **Heuer and Rubner (2009)**, "Fitness, chance, and myths: an objective view on soccer results" (issue #1596). It finds that goal difference measures a team's strength better than points. It tests no bet. The repo's specs give its sample end as 2008 and its publication as 2009, and this spec gives the same.
- **`football-season-start-goal-difference`** (this repo, rejected): in a season's first month, it backed the team with the better goal difference and the fewer points last season. It returned +8.2% per unit staked over only 193 bets. It could not bet on promoted clubs' matches, because they have no record in the same division. This rule applies the same idea to them. Its window of 31 days is used here unchanged.
- **The D2 report** (`docs/tickers/D2.md`, section 8, `data_through: 2026-05-17`) and **`football-promoted-club-fade`**: they gave the side of the bet.

The last two carry hindsight over the whole sample. So the window after 2008 is out of sample for Heuer and Rubner's finding, but not for the choice of side or window. The family's trial count carries part of that. The trials in the season-start family are not in it.

## What the dependency graph says

Nothing. The graph `registry/graphs/all.json` has no football division, as the D2 report's section 4 says: it reads daily series, and a match table is not one. The thesis uses no edge.

## The exact rule

- **Tickers:** E0, E1, E2, E3, D1, D2, I1, I2, SP1 and SP2, from football-data.co.uk, on pre-closing odds.
- **Divisions bet:** the six whose tier below is registered: E0 (E1 below), E1 (E2), E2 (E3), D1 (D2), I1 (I2) and SP1 (SP2). The other four are read only for their records.
- **Promoted club:** a club that played in the tier below the season before.
- **Lucky club:** take all clubs of the tier below in the season before. Fit a least-squares line of points per match (3, 1 and 0) on goal difference per match. A promoted club is lucky when its points per match are above the line. There is no other threshold.
- **First month:** the match's date is fewer than 31 days after the division's first match of the season.
- **Bet:** one unit, 1% of the bankroll, on the opponent of a lucky promoted club to win, home or away, in the first month. A match between two promoted clubs is not bet. Draws, promoted clubs and all other matches are not bet.
- **Best price:** the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the parent.
- **Forecast for the scoring checks:** the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- **Benchmark:** cash. **Horizon:** monthly, as drawn.
- **Parameters:** `window_days: 31` and `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected: 1,000 to 2,000 bets in 26 seasons, a return per unit staked from -3% to +5%, and a drawdown under the cap of 50%. With so few bets, the standard error is near 4%, so the test has little power.

The claim is refuted if either of these holds:

- The return per unit staked is at or below 0.
- The deflated Sharpe ratio, over the family's four trials, is below the harness's level.

The mechanism is refuted, whatever the return, if the bets return no more than the same bets against promoted clubs on or below the line. It is weakened if the same bets later in the season return as much. A diagnostic outside the harness will make both comparisons.

## The result

Rejected. The test was `uv run python scripts/backtest.py football-lucky-promoted-club-fade --family`, run on 2000-08-11 to 2026-05-31, 6,148 match dates. The rule placed 1,440 bets, 43 to 76 a season.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.7% (standard error 3.1%) | Price-matched random bets: -8.5%; the favourite: -4.7%; the parent: -3.7% |
| Mean closing line value | -1.8% | 39.2% of the 738 bets with a closing price beat it. The parent: -2.3% |
| Bankroll return a year | -1.1% | Bills: +1.9% |
| Bankroll Sharpe ratio | -0.30 | The parent: -1.04 |
| Max drawdown | -51.6% | Cap: 50%. The parent: -100.0% |
| Deflated Sharpe ratio | 0.0001 | Level 0.95, over 4 trials |
| Exposure null | p = 0.154 | Random bets with the same exposure |

The returns, the Sharpe ratio and the drawdown are net of costs and before UK tax. The rule also failed StepM, the excess after costs and tax, and the log and Brier scores against the closing price.

A diagnostic outside the harness replayed the same matches, and found the same 1,440 bets and the same -4.7%. It then made the two comparisons that the thesis set, over the same six divisions.

| Bets on the opponent of a promoted club | Bets | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| Lucky club, first month (the rule) | 1,440 | -4.7% | 3.1% |
| Club on or below the line, first month | 576 | -2.4% | 5.2% |
| Lucky club, later in the season | 10,828 | -2.5% | 1.2% |
| Club on or below the line, later | 4,349 | -1.0% | 1.9% |
| The rule, to 2008 | 536 | +0.1% | 5.2% |
| The rule, after 2008 | 904 | -7.5% | 3.8% |

**The thesis did not hold.** Every condition that the thesis set is met:

- **The return per unit staked is below 0,** by about 1.5 standard errors.
- **The deflated Sharpe ratio is far below the level.**
- **The mechanism is refuted by the thesis's own test.** Bets against the lucky clubs returned 2.3 points less than bets against the others, not more. The gap is far inside the error, so it does not show that luck works the other way. It gives no sign that the market misses luck in a promotion.
- **The first month is no better than the rest of the season.** The same bets later in the season lost 2.5%.

The closing line value agrees. If the pre-closing price of a lucky club were too short, late money would lengthen it, and the bets on its opponent would beat the close. They did not.

**After the source.** After 2008, the sample end of Heuer and Rubner (2009), the Sharpe ratio is -0.30, against +3.33 for bills. The rule's bets lost 7.5% per unit after that date, and returned +0.1% before it.

**What the change did.** It cut the number of bets by 96%, and the bankroll no longer goes to ruin. But the loss per unit is no smaller than the parent's. So the smaller loss a year comes from betting less, not from betting better.

**What not to read into the splits.** The line called 341 of 479 promoted clubs lucky, because clubs go up on points. By division, the return ran from -11.2% (D1, 166 bets) to +5.3% (I1, 202 bets), with standard errors of 6% to 9% each. Bets on the promoted clubs on or below the line returned +10.7% in the first month, over 576 bets with a standard error of 9.8%. That is about one standard error, seen after the test, among more than ten splits.

## The family

The family `football-promoted-away-start` now has four trials, and all four records count 4. No verdict changed: the three earlier trials are still rejected. The trials have tried both sides of the promoted club, a price check, and the club's record in the tier below. None beat bills.

## What the unit did without

- **A better measure of luck than goal difference.** Expected goals would separate a club's chances from its finishing. No registered dataset has them for the second and third tiers.
- **The summer's transfers.** A lucky club that bought a stronger squad is bet against all the same.
- **E3, D2, I2, SP2, G1 and P1,** which the parent bet. No tier below them is registered, so their promoted clubs have no record to read.
- **The first seasons of I1 and SP1.** The bets there start in 2001/02, because the match files of I2 and SP2 give no promoted club before it.
- **Closing prices before 2012/13.** Only 738 of the 1,440 bets have one, so the closing line value covers about half of them.

## Datasets that would help

Recorded under `wanted` in the YAML: expected goals for the second and third tiers, and each club's squad value and transfer spend before the season.

## Literature issues

None opened. Heuer and Rubner (2009) has #1596, and Deutscher, Frick and Ötting (2018) has #1515.
