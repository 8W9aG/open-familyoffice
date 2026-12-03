# Back the side that a goal-based Elo rating rates well above its odds

Draw `draw-1203185504`: an explore draw for a daily strategy in the sports betting market. Its suggestions put first the divisions that no strategy uses much yet: F2, D2, G1, SP2 and D1. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates, which is the daily horizon.

## In brief

- **Claim:** Where a goal-based Elo rating and the odds disagree by 0.10 in the home team's expected score, the side that Elo favours is too long.
- **Rule:** Bet one unit at the best pre-match price on that side, in D1, D2, SP1, SP2, F2 and G1, once each team has 20 rated matches.
- **Result:** Sharpe -0.78 and -19.8% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 99.8%; rejected.

## The claim

A goal-based Elo rating, built only from each division's past results, gives a home team an expected score. Where that expected score is at least 0.10 above or below the expected score of the bookmakers' odds, the side that Elo favours wins more often than its odds say. So back that side, one unit, at the best pre-match price among individual bookmakers. On the Bundesliga and the 2. Bundesliga (D1, D2), La Liga and the Segunda División (SP1, SP2), Ligue 2 (F2) and the Greek Super League (G1), the return per unit staked is above 0.

## The mechanism

Odds move with news, form and the money that bettors place. A rating that reads only results and goal margins is slow, but it does not chase a short run of results or a big name. Where the two disagree by much, one of them is wrong. The claim is that in second divisions and smaller leagues the bookmakers spend less effort on each match, so the odds take more of their shape from the bettors' money. Then a large gap between the rating and the odds is more often the odds' error. The ones who lose to the rule are the bettors whose money moved the odds away from the teams' record.

The counter-claim is strong. `dixon-coles-football`, a score model of the English divisions, lost 57% a year with bets on every outcome where its probability was 1.1 times the odds'. The odds hold the team news and the line-ups that results don't. So a gap can be the rating's error: a team sold its best player, or a new coach changed the team.

## The sources

- Hvattum, L. M. and Arntzen, H. (2010), "Using ELO ratings for match result prediction in association football", International Journal of Forecasting 26(3), 460 to 470, doi:10.1016/j.ijforecast.2009.10.002. It builds Elo ratings of football teams, one form of them with a k that grows with the goal margin, and compares their forecasts with the bookmakers' odds and other methods, by statistical and economic measures. The paper is behind Elsevier's paywall, and no open copy was found, so this thesis has read only its listing on IDEAS/RePEc. Its published year, 2010, is from that listing. Its sample end is not known here, so the spec gives none. The Elo constants below are this unit's own choices, not values read from the paper. A literature issue asks for the paper.
- `dixon-coles-football`: the counter-claim, a rating-model rule that lost against the odds in England.

## The exact rule

- Tickers: D1, D2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds. All six are bet.
- Pools: a team's rating is kept within its pool. D1 and D2 are one pool and SP1 and SP2 are one pool, so a relegated or promoted team keeps its rating. F2 and G1 are each a pool of their own.
- Rating: every team starts at 1500. A team new to its pool starts at the mean of the three lowest ratings among the teams that played in the pool's last completed season, as a team that comes in from below replaces the weakest. In a pool's first season, a new team starts at 1500.
- Home advantage: `H` rating points, from the pool's mean home score `s` over all its completed matches before the date (a win is 1, a draw 0.5): `H = 400 log10(s / (1 - s))`. With no earlier match, `H` is 0.
- Expected home score: `E = 1 / (1 + 10^(-(R_home - R_away + H) / 400))`.
- Update after each match: the home team's rating moves by `k (S - E)`, and the away team's by the opposite, with `S` the home score and `k = k0 (1 + |goal difference|)`, `k0: 10`. Each match updates the ratings once, after its date.
- Market expected home score: `E_m = p_home + 0.5 p_draw`, with the probabilities from the mean odds across the individual bookmakers, scaled to sum to 1.
- Bet: if `E - E_m >= threshold`, one unit on the home team; if `E_m - E >= threshold`, one unit on the away team; `threshold: 0.10`. The draw is never bet.
- Burn-in: a match is bet only when each team has at least `min_matches: 20` rated matches in its pool.
- Price: the best price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities.
- Benchmark: cash.
- Parameters: `k0: 10`, `threshold: 0.10`, `min_matches: 20`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and a mean closing line value above 0, as the odds move toward the rating before kick-off.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened, but not refuted, if the bets lose less than random bets at the average price and the closing line value is above 0.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 5,053 match dates, with 12,748 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.1% | Random bets: -7.5%; the favourite at the average price: -4.8% |
| Mean closing line value | -1.9% | 38.5% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.78 | -19.8% a year, against bills' +1.9% a year |
| Max drawdown | -99.8% | — |
| Deflated Sharpe ratio | 0.00 | Level 0.95 |
| Mean gross exposure | 2.5% | — |

The claim is refuted. The return per unit staked is below 0, and the bets lost on the closing line, so the odds moved away from the rating before kick-off, not toward it. Where the rating and the odds disagree, the odds are more often right. The weak form fails too: the bets lose less than random bets, but random bets are at the average price, and the favourite at the average price loses about the same.

**After the source.** The spec gives only the published year, so the harness splits at 2010-12-31. The Sharpe ratio per match date is -0.60 before and -0.77 after, so the rule did not earn after the source either.

**What the unit did without.**

- The paper itself. It is behind Elsevier's paywall, so the Elo constants (`k0`, the goal-margin form, the entry rating of a new team) are this unit's own, chosen before the test. #1778 asks for the paper.
- The paper's mapping from a rating gap to probabilities. This unit compares expected scores, so a draw counts as half a win in both, and the draw is never bet.
- Team news. The odds know of injuries, transfers and new coaches, and a rating from results does not. That is the likely cause of the losses.

**Datasets that would make it better** are under `wanted` in the spec: point-in-time line-ups and injuries, so a gap that comes from team news is not bet.

**Literature issues opened:** #1778 (Hvattum and Arntzen 2010).
