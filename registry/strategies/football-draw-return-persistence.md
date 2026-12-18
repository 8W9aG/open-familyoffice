# Back a division's draws for a month after its draws paid over the last twelve months

Draw `draw-1218025807`: an explore draw for a monthly strategy in the sports betting market. Its suggestions put first the divisions P1, I1, D2, E3 and D1, the dataset football-data, and five ideas from the D1 and D2 research reports. This unit builds the second idea of D2's report, "The second-division draw". It is a revision in the `football-draws-other-divisions` family, as the report says. This thesis was written before any test. The signal changes once a month, at the first day of a calendar month, and it holds for the whole month. A betting strategy is replayed match by match, on match dates.

## In brief

- **Claim:** A division whose draws paid over the last twelve months keeps a draw priced too long, so its draws pay again in the next month.
- **Rule:** Bet one unit at the best individual pre-match price on every draw of a division in a month when its flat draw bets returned more than 0 over the twelve months before.
- **Result:** Sharpe -0.62 and -43.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 100%; rejected.

## The claim

The draw is not priced with the same error in every division and every year. When the draws of a division paid in the last twelve months at the best individual price, its draws pay again in the next month. So back the draw of every match of a division in a month when the flat draw bets of that division, over the twelve months before the month, returned more than 0 per unit staked. On the twelve registered divisions (E0 to E3, D1, D2, I1, I2, SP1, SP2, F2 and G1), the return per unit staked is above 0, and above the return of the draws that the rule does not back.

## The mechanism

A bookmaker sets the draw price mostly from the gap between the two teams, with a draw rate that it takes from history. The draw rate of a division moves with its style of play, its goal rate and the share of evenly matched teams. If the bookmakers move their draw rate slowly, a division whose draw rate went up stays priced too long on the draw for some time. D2's report found that its draws at Pinnacle's close returned +1.8% a bet from 2012 to 2025, and D1's report found +0.8% in D1, the only one of the three outcomes above zero in each. The ones who lose to the rule are the bettors who back the two teams in a division where draws are more common than the price says.

The counter-claim is strong. `football-draws-other-divisions` backed every draw in eleven divisions and lost: −91.8% a year. D2's report says its draw return came from 2012/13 to 2018/19 and is near zero since. A twelve-month draw return over about 300 to 550 matches has a standard error near 15% a bet, because the draw pays about 3.5 to 1. So most positive twelve-month returns are chance, and chance does not persist. The margin of the best price is paid on every bet.

## The sources

- D2's research report, `docs/tickers/D2.md`, section 8, the second idea ("The second-division draw"), with `data_through: 2026-05-17`. The report read the full history up to that day, so the idea carries hindsight: it is counted as a trial of the `football-draws-other-divisions` family, and the spec's `source` sets `sample_end: 2026-05-17`. The span after it is short.
- D1's research report, `docs/tickers/D1.md`, section 8, the second idea ("Draws at Pinnacle's close"), which `football-draws-other-divisions` built.
- `football-draws-other-divisions`, in this registry, which this unit revises.

## What the dependency graph says

D2's report, section 4: `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of D2. The graph reads daily series, and a match table is not one. The same holds for the other eleven divisions. So this thesis uses no edge, and it agrees or disagrees with none.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds.
- Price: the best draw price among the individual bookmakers in the file, not the `Avg` or `Max` summaries and not the Betfair exchange (the books of `football-favourites-best-price`). The same price is used for the signal and for the bet.
- Window: for a fixture played in calendar month M, the window is the twelve calendar months before M. For example, a fixture on 14 October 2015 has the window from 1 October 2014 to 30 September 2015. Every fixture of a division in one month has the same window, so the signal changes only at a month's start.
- Draw return: over the division's played matches in the window with a best draw price, the mean of (price − 1) when the match was drawn and −1 when it was not. This is the return per unit of a flat draw bet at the best price.
- Signal: the window must hold at least `min_matches: 100` such matches. When the draw return is above `min_return: 0`, the rule bets on the draw of each match of the division in month M.
- Bet: one unit on the draw. Home and away wins are never bet. Stake 1% of the bankroll a unit.
- Forecast for the scoring checks: the mean-odds probabilities, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `window_months: 12`, `min_matches: 100`, `min_return: 0.0`, `unit_stake: 0.01`. They are chosen before the test. No other value is run.

## The result expected, and what refutes it

Expected: a return per unit staked near the margin, from −5% to 0%, with about half of the division-months bet. The margin of the best draw price is near 2% to 5%, so the rule must find an error larger than that.

Refuted if the return per unit staked over all bets is not above 0. Also refuted, as D2's report says, if the draws that the rule backs (after a positive window) do no better per unit than the draws that it does not back (after a negative window). That second figure is measured on the same matches, prices and windows, by a check script that reads the store and places no bet.

## The test

`uv run python scripts/backtest.py football-draw-return-persistence`, run once with the parameters above, then `--family` to rerun both members. The record is `backtests/football-draw-return-persistence.json`.

- **Verdict:** rejected. From August 2000 to May 2026 (6,312 match dates), the bankroll returned −43.4% a year with a Sharpe of −0.62, and it lost all of it (drawdown 100%). Bills returned +1.9% a year. The deflated Sharpe ratio is 0.00 over the family's two trials.
- **Bets:** 39,117 draw bets, in about a third of the priced matches. The rule was in the market on 68% of the match dates.
- **Return per unit staked:** −2.54%. A price-matched random bet returned −9.04% (p = 0.001), and a bet on the favourite −5.69%. The mean margin paid was 7.49%. `football-draws-other-divisions`, which backed every draw in eleven divisions, returned −4.21% a unit over 117,723 bets.
- **Closing line value:** −1.93%, and 33.7% of bets beat the close. The draw price lengthened before kick-off more often than it shortened, so the market did not move toward the rule's view.
- **Scores:** the mean-odds forecast's log score (1.0136) and Brier score (0.6073) are worse than the close's (1.0095 and 0.6047). The forecast is the market's, not the rule's.
- **Backed against not backed.** A check script (it places no bet) read the same matches, prices and windows. The draws that the rule backed returned −2.54% a unit (standard error 0.81). The draws after a window with a draw return of 0 or less returned −4.97% (0.54) over 85,102 matches, and the 1,460 draws with too few matches in the window −4.69%. The gap of 2.4 points is mostly the mix of years. The margin fell after about 2012, and more of the later draws were backed. Within 2000 to 2012, backed draws returned −5.48% (1.39) against −7.32% (0.70). Within 2013 to 2026, they returned −1.25% (0.99) against −2.11% (0.85). Each gap is less than 1.3 of its standard error.
- **After the source:** only 8 match dates follow D2's report (17 May 2026), too few to judge. The store ends on 31 May 2026.

The thesis did not hold. Its first refutation test failed: the return per unit staked is −2.54%, not above 0. The second test is weak: the backed draws did better than the draws that were not backed, but within each era the gap is inside the noise. A positive twelve-month draw return says a little about the next month, and much less than the margin of about 7.5% at the best individual price. The result is inside the expected range (−5% to 0%).

## What the unit had to do without

- **A sharp price.** The rule reads and bets the best individual pre-match price, which pays a margin of about 7.5% a bet here. D2's report measured the draw at Pinnacle's close, which pays a smaller margin. Pinnacle's close starts in 2012/13, so a rule on it would have about half the history.
- **The new season.** The store has no match of 2026/27 yet, so the after-the-source check cannot judge the rule.
- **A cause.** The rule reads only the twelve-month draw return, which has a standard error of about 15% a bet over 300 to 550 matches. It cannot tell a change in a division's draw rate from chance.

## Datasets that would make it better

No dataset is recorded under `wanted`. The betfair-exchange-football-prices entry of `football-draws-other-divisions` already asks for exchange prices with no bookmaker margin, which is what this rule would need too.

## Literature

The thesis cites D1's and D2's research reports only. No new literature issue was opened.
