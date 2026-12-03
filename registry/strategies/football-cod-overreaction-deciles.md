# Back home teams in a bad month more widely than away teams, outside England

Draw `draw-1203064745`: a revise draw for a monthly strategy in the sports betting market, of `football-cod-overreaction-europe`. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The monthly horizon is the look-back: a team's last five league matches, about one month of fixtures.

## In brief

- **Claim:** Outside England, the paper's own cutoffs for a team after a bad run, wider for home teams than away teams, return more than their cost.
- **Rule:** Bet one unit at the best price on a home team whose five-match COD is below 0.3, or an away team whose COD is below 0.2.
- **Result:** Sharpe -0.46 and -24.7% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

`football-cod-overreaction-europe` used one cutoff, the lowest eighth, for both teams, and lost 3.5% per unit staked in six divisions outside England. Its home bets returned +0.4% and its away bets -7.4%. The paper's own betting rule does not treat the two sides the same. It bets the lowest three COD deciles of the home team and only the lowest two of the away team. The family has not yet run that rule. This revision runs it, with the five-match window of the family, on the drawn unit's six divisions: D1, I1, I2, SP1, SP2 and G1. The claim: there, backing the home team when its COD is below 0.3, and the away team when its COD is below 0.2, at the best price, returns more than 0 per unit staked.

The choice of the paper's cutoffs is not free of the last trial's result. The last trial showed that the home side did better, and the paper's rule also favours the home side. The deflated Sharpe ratio counts this trial with the family's three others.

## The mechanism

The mechanism is the family's. Bettors read a bad run as a bad team, when much of it is chance. They leave the team, and bookmakers lengthen its odds. Home teams draw more of the casual money at their own ground and in their own region, so a home team's bad run may move its price more than an away team's run does. The away team's bad run is also partly the cost of travel, which the market prices. So the overreaction should be wider at home, and a wider cutoff there should still find value. The bettors who chase form lose to the rule.

## The sources

- Wheatcroft (2020), "Profiting from overreaction in soccer betting odds", Journal of Quantitative Analysis in Sports 16(3), 193 to 209. Published online on 2020-05-04. Its data are the football-data.co.uk files for 20 European divisions from 2005/06 up to the end of the 2017/18 season. Its sample end is given as the end of the 2017/18 season, so the split is at 2018, as in the rest of the family. With the whole season so far as the window, betting the lowest three COD deciles at home and the lowest two away made a profit over its sample. For fixed windows from 4 to 20 matches, it found no robust difference from the whole-season window. The text of the paper is not open. This rule is as `football-cod-overreaction`'s thesis gives the paper.
- `football-cod-overreaction` (England, -1.4%), `football-cod-overreaction-europe` (six divisions, -3.5%; home +0.4%, away -7.4%) and `football-cod-overreaction-contrast` (ten divisions, -0.8%): the family's three trials.

## The exact rule

- Tickers: D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange.
- The COD statistic: as in the family, over the last `r = 5` league matches of the same season and division, by convolution of the matches' normalised best prices. A team without 5 priced matches has no COD and is not bet.
- Bet: one unit, 1% of the bankroll, on the home team when its COD is below `alpha_home = 0.3`, and on the away team when its COD is below `alpha_away = 0.2`, each at its best price. Draws are not bet. Both teams can be bet in one match.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window: 5`, `alpha_home: 0.3`, `alpha_away: 0.2`, `unit_stake: 0.01`. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0, before and after 2018, with the home bets above the away bets.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 only before 2018, or if the home bets are above 0 but the whole rule is not.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 4,820 match dates, with 23,083 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -2.3% | Random bets: -7.9%; the favourite at the average price: -4.6% |
| Mean closing line value | -2.1% | 40.0% of bets beat the closing line |
| Bankroll Sharpe ratio, over the bills | -0.46 | — |
| Max drawdown | -99.9% | — |
| Deflated Sharpe ratio | 0.001 | Level 0.95, over 4 trials in the family |
| Sharpe ratio to 2018 / after 2018 | -0.39 / -0.48 | Cash: +4.35 / +3.85 |
| Return per unit staked to 2018 / after 2018 | -2.1% / -2.8% | The single cutoff: -3.2% / -4.2% |

The return per unit staked by side and by division, with its standard error in points:

| Bets | Count | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| Home, COD below 0.3 | 14,072 | +0.3% | 1.1 |
| Away, COD below 0.2 | 9,011 | -6.2% | 2.0 |
| Home to 2018 / after 2018 | 9,971 / 4,101 | +0.8% / -1.0% | 1.3 / 2.1 |
| Away to 2018 / after 2018 | 6,362 / 2,649 | -6.5% / -5.6% | 2.4 / 3.6 |
| La Liga (SP1) | 4,064 | +2.4% | 2.6 |
| Bundesliga (D1) | 3,298 | +0.6% | 2.8 |
| Segunda División (SP2) | 4,990 | -0.6% | 2.1 |
| Greek Super League (G1) | 2,017 | -5.0% | 3.5 |
| Serie B (I2) | 4,704 | -5.2% | 2.2 |
| Serie A (I1) | 4,010 | -6.6% | 2.5 |

- **The paper's cutoffs lose less than one cutoff of 0.125, but they still lose.** The rule bets twice as often as `football-cod-overreaction-europe` on the same divisions, and loses 2.3% per unit staked against 3.5%. The standard error is 1.0 point, so the return is about two standard errors below 0.
- **The home side is at 0, not above it.** The 14,072 home bets return +0.3%, a quarter of a standard error from 0. The wider home cutoff did not find more value: the last trial's home bets, at 0.125, returned +0.4%. After 2018 the home bets return -1.0%.
- **The away side loses again.** The 9,011 away bets return -6.2%, three standard errors below 0, both before and after 2018. An away team in a bad run is not priced too long in these divisions. The paper's narrower away cutoff limits the loss but does not remove it.
- **Its gain over random bets is the best price.** The bookmakers' mean margin is 6.2% and random bets lose 7.9%. The median odds taken are 2.75 and the mean 3.69, shorter than the family's other trials, because the wider cutoffs take more teams that are only mildly out of form. The closing line value is -2.1%, and 40.0% of bets beat the closing odds: the price moves against the bet before kickoff.
- **No division is clear of chance.** La Liga is +2.4%, under one standard error from 0. Serie A, Serie B and the Greek league lose 5% to 7%, as in the family's other trials.
- **After the source's date it does not hold.** After 2018, 6,750 bets return -2.8%, and the Sharpe ratio is -0.48, far below cash at +3.85.
- The thesis did not hold. The return is not above 0, and the deflated Sharpe ratio is 0.001, below 0.95. The home bets beat the away bets, as the paper's rule expects, but the home bets only break even at the best price.

The family was rerun with this trial, so each record counts 4 trials. `football-cod-overreaction` now has a DSR of 0.046, `football-cod-overreaction-europe` 0.001 and `football-cod-overreaction-contrast` 0.111. No verdict changed.

## What it did without

- **The window.** The paper's rule reads the whole season so far. This unit reads the last five matches, for the monthly horizon. The whole-season window is still the family's untested trial, and it would not be a monthly unit.
- **The paper's text.** The paper is not open. Its home and away deciles are as `football-cod-overreaction`'s thesis gives them, not checked against the text here.
- **The divisions.** The paper pools 20 European divisions. Six of them outside England are registered. The Dutch, Belgian, Portuguese, Turkish, French and Scottish divisions, and the second German division, are not.
- **The prices.** The bet is at the pre-closing price, and its closing line value is negative. The files have closing prices for every bookmaker only from 2019/20.

## Literature

- Wheatcroft (2020) has an open literature issue, #1467. No new source is cited.
