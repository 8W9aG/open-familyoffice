# Back the opponents of lucky promoted clubs in the first month of the season

Draw `draw-1227002047`: a revise draw for a monthly strategy in the sports betting market, of `football-promoted-club-fade`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-promoted-away-start`), the fourth.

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
