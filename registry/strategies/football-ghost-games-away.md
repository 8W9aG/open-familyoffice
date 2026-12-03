# Back the away team in ghost games

Draw `draw-1203032848`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The rule's clock is the day: it reads only each match's date and its prices.

## In brief

- **Claim:** Bookmakers were slow to price the fall of the home advantage in matches without spectators, so the away team was too long.
- **Rule:** Bet one unit on the away team at the best pre-match price in each league match from 1 May 2020 to 30 June 2021.
- **Result:** Sharpe +0.17 and +1.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 69%; rejected.

## The claim

When the COVID-19 pandemic shut the stadiums, the home advantage fell, because the crowd makes much of it. The bookmakers were slow to price that fall, so in matches without spectators ("ghost games") the home team was too short and the away team too long. So back the away team, one unit, at the best pre-match price among individual bookmakers, in each league match played from 1 May 2020 to 30 June 2021, the span of the ghost games. Over the ten registered divisions, the return per unit staked is above 0.

## The mechanism

The crowd's support lifts the home team, and its pressure moves the referee's decisions toward the home team. Without a crowd, both go. Bookmakers set odds from a model of past seasons, all played with crowds, so their home advantage term was too large until enough ghost games had been played to measure the new one. The ones who lose to the rule are the bettors who back the home team at a price that assumes a crowd, and the bookmakers who set it.

The market can learn. The ghost games lasted more than a full season in most leagues, and each round showed the smaller home advantage again. So the edge, if it existed, should be largest at the restart in May and June 2020 and should shrink in 2020/21.

## The sources

- Winkelmann, D., Deutscher, C. and Ötting, M. (2021), "Bookmakers' mispricing of the disappeared home advantage in the German Bundesliga after the COVID-19 break", Applied Economics 53(26), 3054 to 3064, doi:10.1080/00036846.2021.1873234. The preprint is arXiv:2008.05417, submitted on 12 August 2020. Its sample is the 83 Bundesliga matches of 2019/20 played without spectators, the last on 27 June 2020. It uses football-data.co.uk's pre-game odds. Flat bets on the away team in those matches returned 14.71% (its Table 6), and bets on the home team -33.84%. So the sample end is 2020-06-27, and the publication date is 2020-08-12, the preprint's.
- Fischer, K. and Haucap, J. (2022), "Home advantage in professional soccer and betting market efficiency: The role of spectator crowds", Kyklos 75(2), 294 to 316, doi:10.1111/kykl.12291. With German matches to 2020/21, it finds that the odds did not price the loss of the home advantage in the first matches without spectators, but did price it in the long run. That is the refutation's mechanism: the edge is short-lived.
- `football-midweek-away`: the same best-price rule on the away team, in matches with smaller crowds. It lost 4.7% per unit staked.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, I1, I2, SP1, SP2 and G1 from football-data.co.uk, on pre-closing odds. That is every registered division.
- Ghost games: a match whose date is from `start: 2020-05-01` to `end: 2021-06-30`, both included. Every top European league stopped in March 2020 and restarted, without spectators, from 16 May 2020 (D1) to late June. The 2020/21 seasons were played mostly without spectators and ended by 30 June 2021. E2 and E3 did not restart in 2019/20, so their ghost games are 2020/21 only. The window is one span for every division, chosen before the test.
- Best price: the highest odds among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange, as in the sibling units.
- Bet: one unit, 1% of the bankroll, on the away team of every match in the window, at its best price. Home teams and draws are not bet. Matches outside the window are not bet.
- Forecast for the scoring checks: the mean odds across the same bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.
- Parameters: `start`, `end` and `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected, from the paper: a return per unit staked above 0 on the away bets, largest before the source's date (May to August 2020) and smaller after it.

The claim is refuted if the return per unit staked over the window is at or below 0, or the deflated Sharpe ratio is below the harness's level. It is weakened if the return is above 0 before 12 August 2020 but not after it: then the market priced the change within a few months, as Fischer and Haucap find, and no one could have traded the edge once it was published.

## The result

Rejected. Run on 2000-08-11 to 2026-05-31, 6,024 match dates, with 4,971 bets, all in the window.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +1.2% | Random bets: -7.3%; the favourite at the average price: -4.9% |
| Mean closing line value | -1.7% | 41.7% of bets beat the closing line |
| Bankroll Sharpe ratio | +0.17 | Cash: +4.48 |
| Max drawdown | -68.6% | — |
| Deflated Sharpe ratio | 0.81 | Level 0.95 |
| Sharpe ratio to the sample end / after | +0.30 / +0.24 | Cash: +4.88 / +4.50 |

It fails the deflated Sharpe ratio, StepM, the closing-line checks and the least exposure. It bets in only 14 months of 26 years, so its bankroll is mostly cash.

A diagnostic outside the harness took every match with a best price and found the return per unit staked of each side, with its standard error. The ghost-game away bets are the unit's 4,971 bets.

| Bet at the best price | Away | Home |
| --- | --- | --- |
| 2018/19 and 2019/20 before the break | -5.7% (7,242) | -1.5% |
| Ghost games, all | **+1.2%** ± 2.5 (4,971) | -5.0% ± 1.9 |
| 2021/22 and 2022/23 | -5.6% (8,366) | -1.6% |
| D1 to 27 June 2020 (the paper's span) | +21.6% ± 20.0 (82) | -33.1% ± 12.7 |
| All divisions to 27 June 2020 | +1.5% ± 9.5 (283) | -23.0% ± 7.0 |
| 28 June to 12 August 2020 | -1.5% ± 7.9 (508) | +4.3% ± 6.5 |
| August to December 2020 | +3.0% ± 4.1 (1,745) | -8.6% ± 3.0 |
| 2021 | +0.5% ± 3.6 (2,435) | -2.2% ± 2.7 |

By division, the ghost-game away bets made +22.8% in E0, +8.9% in E2 and +5.5% in E1, and lost in the other seven, -7.4% in D1 among them. The home team won 40.5% of the ghost games, against 44.2% in the two seasons before.

- **The paper replicates on its own span.** On the Bundesliga's 82 ghost games to 27 June 2020, away bets at the best price made +21.6% and home bets -33.1%, near the paper's +14.71% and -33.84%. But the standard error of the away return is 20 points: 82 bets can't tell an edge from luck.
- **The home advantage did fall, and the market priced most of it.** The home win rate fell by 3.7 points. Over the window the away side gained about 6.8 points against its usual return (-5.7% to +1.2%), and the home side lost about 3.5 points. That is the paper's effect in direction. But the gain is only a little more than the bookmakers' margin, and the return of +1.2% is half of one standard error.
- **It did not hold after the source.** Between the sample end and the preprint's date, away bets lost 1.5%. After it, they made +3.0% to December 2020 and +0.5% in 2021: the gap shrank as the market learned, as Fischer and Haucap find. The Sharpe ratio after the sample end is +0.24, against +4.50 for cash.
- **The closing line goes against it.** Its mean closing line value is -1.7%, and only 41.7% of its bets beat the closing odds. On most bets the away price was longer at kickoff than when the rule bet, so the late market did not agree with the rule.
- **The divisions disagree.** The gain is all in England, mostly in E0. D1, the paper's league, lost 7.4% over the full window. One division of ten with a large return, from 472 bets, is the noise that a pooled test expects.
- The thesis did not hold. The return is above 0, but the deflated Sharpe ratio is 0.81, below 0.95, and the edge did not survive after the source's date.

## What it did without

- **Attendance.** The window is one span for every division. Some matches in it had a limited crowd: parts of the Bundesliga in September and October 2020, some Serie A matches in September 2020, and some English matches in December 2020 and May 2021. Without each match's attendance, the rule bets on these as ghost games, and it doesn't bet on the one Bundesliga match without spectators before the break (11 March 2020).
- **The paper's odds.** The paper's returns are on the average odds. The rule bets at the best individual price, as the sibling units do, so the two returns differ by the margin.
- **One window, chosen before the test.** No other start or end was run, and no division was dropped after the test.

## Literature issues

- Issue #1565: Winkelmann, Deutscher and Ötting (2021), the source.
- Issue #1476 (already open): Fischer and Haucap (2022), the evidence that the market priced the change in the long run.
