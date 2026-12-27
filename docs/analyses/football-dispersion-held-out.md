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
