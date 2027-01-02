# Does the odds-dispersion rule hold in divisions it never saw? (2026-12-27)

`football-odds-dispersion-named-books` is a paper trade on twelve divisions, with a Sharpe ratio of +0.96. It places about 40 bets a year, so more independent bets at the same edge would raise its Sharpe ratio. football-data.co.uk has 22 divisions. No odds-dispersion rule has read the other ten. This page was committed before any result on them was computed.

## The rules, fixed before the test

| Trial | Divisions | Rule |
| --- | --- | --- |
| H1 | The ten unseen: F1, N1, B1, P1, T1, SC0, SC1, SC2, SC3, EC | The live rule, with no change: consensus `1 / Avg` less 0.05, the best named bookmaker's pre-match price, 1% of the bankroll a bet |
| H2 | All 22 | The same consensus and margin on over and under 2.5 goals. The price is the best pre-match one of the named bookmakers whose columns the files hold (bet365, Pinnacle, Gamebookers) |
| H3 | ATP men's singles, 2007 to 2026 | The same margin on the match winner. The consensus is 1 over `Avg`, or over the mean of three or more named bookmakers when there is no `Avg`. The price is the best of bet365, Pinnacle, Expekt, Ladbrokes, Stan James, Unibet and Centrebet. Prices are closing ones, so the rule decides at the start |

- **Seasons for football:** 2005/06 to 2026/27, as for the live rule.
- **Runs:** one each. No other margin, bookmaker set or division set is tried.
- **Pinnacle:** its prices are not read from 23 July 2025, as in the live rule.
- **Measures:** the return per unit staked with its standard error, and the Sharpe ratio of daily bankroll returns over bills.
- **P1 is not blind:** other rules in the registry have read Portugal's odds. So H1 is also reported without it.

## What would refute it

- H1 fails when the return per unit staked is not above 0 by two standard errors.
- The goal needs a Sharpe ratio of 2.0. If the edge is the same, 22 divisions give about 0.96 times the square root of 22/12, or 1.3. So this step alone is not expected to reach it.

## Result

Each rule ran once, on 2026-12-27. The script first reproduced the live rule's record on its twelve divisions: 859 bets at +21.8% and a Sharpe ratio of +0.97, where the record gives 856, +22.0% and +0.96. The files were pulled again, which may explain the 3 more bets.

| Trial | Bets | Return per unit staked | Standard error | Sharpe ratio | Outcome |
| --- | --- | --- | --- | --- | --- |
| H1, ten unseen divisions | 799 | +11.8% | 4.8% | +0.51 | Holds |
| H1 without P1 | 733 | +12.0% | 5.1% | +0.49 | Holds |
| H2, goals | 43 | -15.0% | 12.6% | -0.43 | Fails |
| H3, tennis | 1,754 | +7.2% | 3.0% | +0.56 | See below |
| The live rule on all 22 divisions | 1,658 | +17.0% | 3.5% | +1.03 | |

- **The edge holds in divisions that the rule never saw.** It is about half of the edge in the first twelve. From 2019/20 it is +28.7% (11.1%) on 152 bets.
- **Many prices are above the recorded maximum.** That is so for 517 of the 799 bets. The other 282 return +10.8% (7.1%).
- **H2 reads only 2019/20 and later,** because the earlier files name no bookmaker's price for goals.
- **Tennis is mostly history.** Bets at or under the recorded maximum return +1.6% (3.3%). The 424 bets with no recorded maximum return +20.2% (6.8%). The rule placed 4 bets in 2025 and 4 in 2026.

A weekly model of the live portfolio, outside the harness and with sizes that read the whole record, gives these Sharpe ratios:

| Members | From 1990 | From 2016 | From July 2021 | From 2023 |
| --- | --- | --- | --- | --- |
| The live eight | 1.42 | 1.50 | 1.07 | 0.84 |
| Football on all 22 divisions | 1.41 | 1.57 | 1.18 | 0.96 |
| The same, with tennis | 1.46 | 1.55 | 1.26 | 1.03 |

## The next test: bets on every outcome, fixed before it runs

When the best named prices of all the outcomes have inverses that sum to less than 1, a bet on each outcome locks in a profit. This page's rules left the result of the match as the main risk, and this one removes it.

| Trial | Matches | Rule |
| --- | --- | --- |
| A1 | Football, all 22 divisions, pre-match prices | Take the best price of each outcome among the live rule's named bookmakers. Bet when the locked profit is from 1% to 5% of the stake |
| A2 | ATP tennis, closing prices | The same, among H3's bookmakers |

- **Only believable prices.** Each price must be at or under the recorded maximum of the market. A match with no recorded maximum is left out. A profit over 5% is taken as an error in the data and left out.
- **Stake:** 5% of the bankroll a match, shared so that each outcome pays the same. A day's stakes are at most 100% of the bankroll, and are scaled down above it.
- **Stress, fixed now:** in 10% of the matches, chosen at random with seed 0, one leg chosen at random is refused and the others stand.
- **What the test can't show:** whether the prices were on offer at the same minute, and how soon a bookmaker limits the account. So a pass here needs a live check of the prices before any claim.

## Result of the locked-profit test

**Rejected.** The backtest is far above the goal, but the live quotes hold no such chance.

| Trial | Matches with a locked profit | Sharpe ratio | With one leg refused in 10% of them |
| --- | --- | --- | --- |
| A1, football | 1,243 | +4.64 | +0.60 |
| A2, tennis | 1,251 | +3.77 | +1.07 |

- **The chances have gone.** Football had 259 of them in 2017, 5 in 2025 and 1 in 2026. The stressed Sharpe ratios from 2023 are -0.23 and -0.19.
- **The live check found none.** The Odds API's stored quotes hold 168 matches (526 quotes) to 26 December 2026. One quote shows a profit over 0 from bookmakers alone. It is 24%, on Aston Villa, so the 5% limit drops it as an error. The median quote loses 3.3%.
- **The live quotes name fewer bookmakers** than football-data's files, and lack bet365, bwin and Interwetten. So the live check can miss some chances.
- **Trials:** this page holds five: H1, H2, H3, A1 and A2.
