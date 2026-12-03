# Back the away team in ghost games

Draw `draw-1203032848`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates. The rule's clock is the day: it reads only each match's date and its prices.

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
