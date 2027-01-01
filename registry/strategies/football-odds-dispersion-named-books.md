# Back a named bookmaker's price when it beats the bookmakers' consensus

Draw `draw-1218011400`: a revise draw for a daily strategy in the sports betting market, of `football-odds-dispersion`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-odds-dispersion`).

## In brief

- **Claim:** The average of many bookmakers' odds is a good forecast, so a named bookmaker's price far above it returns more than its cost.
- **Rule:** In twelve divisions, bet one unit at the best named bookmaker's odds when they are above 1 over the consensus probability, less 0.05.
- **Result:** Sharpe +0.94 and +10.7% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 14%; rejected.

## What failed before

The family has two members. Both use Kaunitz, Zhong and Kreiner's (2017) rule, and both bet at football-data's `Max` price: the best price across all the bookmakers that the site's source follows, with no bookmaker named.

- `football-odds-dispersion` (E0 to E3) placed 598 bets and lost 1.6% per unit staked. Rejected.
- `football-odds-dispersion-all-divisions` (twelve divisions) placed 1,962 bets and returned +4.9% per unit staked, with a standard error of 3.1%. Rejected: its deflated Sharpe ratio was 0.818, and its mean exposure was 0.39% of the bankroll. In the 2005/06 and 2006/07 seasons, 768 bets lost 10.1% per unit and caused a 59% drawdown. Betbrain's `BbMx` gave up to 14 bets a day in those seasons.

Both write-ups name the same weakness. The data do not say which bookmaker set each `Max`. So the test cannot remove a stale quote, a wrong quote, or a boosted offer from a small bookmaker. Those quotes are the most likely cause of the early losses. And a live trader may not get such a price. The second member put "historical pre-match odds of each bookmaker, with the bookmaker named" under `wanted`.

football-data's files do name some bookmakers: each match row has the prices of up to 14 large bookmakers, such as Bet365, Bet&Win, Interwetten, Pinnacle, William Hill and VC Bet. This revision uses those prices. It keeps the consensus, α = 0.05, the stake and the twelve divisions unchanged. It changes one thing: the bet price is the best price among the named bookmakers, not the anonymous `Max`. The early-season split of the parent was found after its test. This revision does not use it: it keeps every season.

## The claim

The average of the bookmakers' pre-match odds is a well-calibrated forecast of a football match. When a large, named bookmaker's price on an outcome is far above that forecast, a bet at that price has a positive expected return. Across the twelve registered divisions, the rule's return per unit staked is above 0, after the price paid, and above the random-bet and favourite benchmarks.

## The mechanism

The bookmakers' own prices hold the forecast, and the margin α absorbs its small bias. A large bookmaker that is slow to move, or that sets its price on its own book of bets, sometimes offers odds above the consensus. That bookmaker loses to the rule. An anonymous maximum over 30 to 50 bookmakers holds more such prices. But it also holds more quotes that are stale or wrong in the data, and prices from bookmakers that a trader can't use. A maximum over at most 14 named, large bookmakers gives fewer bets. Each of them is at a price that a trader can see and identify, and fewer of them come from wrong quotes. If the wrong quotes caused the family's losses, the return per unit staked goes up.

The risks are as before. The outlier price can be right, and the consensus wrong. And bookmakers limit the accounts of a winner, except Pinnacle, which says that it does not.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824, reviewed in `docs/literature/beating-the-bookies.md`. Its rule: the consensus probability is `pcons = 1/mean(Ω)`, and a bet is placed when the best odds `ω > 1/(pcons − α)`, with `α = 0.05`. Its data are closing odds of 479,440 games in 818 leagues from 2005 to 2015, and the strategy "yielded a 3.5% return over the analysis period". Sample end: 2015. Published: 2017. The review notes that α = 0.05 was tuned on the same data, and that the paper gives no results by bookmaker.
- `football-odds-dispersion` and `football-odds-dispersion-all-divisions`, rejected, with the results given above.
- `football-favourites-best-price`: the list of the named bookmakers in football-data's files (`BOOKS`). The Betfair exchange is not in it, because it charges commission on winnings.
- `football-favourites-pinnacle-value`: football-data says that Pinnacle's odds are out of date from 23 July 2025 (`PINNACLE_STALE_FROM`).

## What the dependency graph says

Nothing. The graph reads daily bars, and a football division has none. The reports `docs/tickers/D1.md`, `docs/tickers/I1.md` and `docs/tickers/SP1.md` have no numbers block for that reason, and the other nine divisions have no report. The rule reads only the day's prices. The thesis uses no edge of the graph.

## The exact rule

- Tickers: E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2 and G1 from football-data.co.uk, on pre-closing odds (Friday afternoon for a weekend match, Tuesday afternoon for a midweek match).
- Consensus: for each outcome, `pcons = 1 / Avg`, with `Avg` the mean pre-closing odds across the bookmakers that the site follows (Betbrain's `BbAv` before 2019/20), as in the parent.
- Best named price: for each outcome, the highest pre-closing price among the bookmakers in `football_favourites_best_price.BOOKS` that have all three prices. From 23 July 2025, Pinnacle (`PS`) is left out.
- Bet: one unit, 1% of the bankroll, on each outcome with `pcons > α` and a best named price above `1 / (pcons − α)`, with `α = 0.05`. The bet is at that price, with that bookmaker.
- No bet on a match without `Avg`, or with no named bookmaker that has all three prices.
- The forecast for the scoring checks is the consensus probabilities, `1 / Avg`, scaled to sum to 1, as in the parent.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: fewer bets than the parent's 1,962, perhaps 500 to 1,500, as the named bookmakers are a subset of those behind `Max`. A return per unit staked above the parent's +4.9%, above 0 by more than two standard errors, and above the random-bet and favourite benchmarks. A loss in 2005/06 and 2006/07 smaller than the parent's -10.1% per unit.

Refuted if the return per unit staked is at or below 0, or not above the parent's +4.9%. Then the wrong quotes in `Max` were not what cost the family its edge. The verdict can also fail on the deflated Sharpe ratio, which counts three trials, and on position: with fewer bets at 1% each, the mean exposure stays under 1%. The return per unit staked and its standard error then decide whether the thesis held.

## The result

Paper trade. Run with `scripts/backtest.py` on 2005-07-29 to 2026-05-31, 5,071 match dates in the twelve divisions. The thesis held on the numbers: the return per unit staked is above 0 by more than four standard errors, and above the parent's. But the bets that give most of the return are at prices that the data say may not have been on offer at the time of the consensus. So the result is less sure than its verdict says.

| Measure | Value | Reference |
| --- | --- | --- |
| Bets | 856 | The parent: 1,962 at `Max` |
| Return per unit staked | +22.0% (standard error 5.1%) | The parent: +4.9% (3.1%); price-matched random bets: -8.0%; the favourite: -5.0% |
| Mean closing line value | +10.0% | 88.0% of 341 bets with closing odds beat the closing line |
| Bankroll return a year | +10.9% | Bills: +1.8% |
| Sharpe ratio | +0.96 | — |
| Maximum drawdown | 14% | The parent: 59% |
| Deflated Sharpe ratio | 0.994 over 3 trials | Level: 0.95 |
| Mean gross exposure | 0.17% | — |
| Log loss of the consensus forecast | 1.0135 | Closing odds: 1.0095 |

- The checks that pass are the deflated Sharpe ratio, StepM, the excess over cash, the drawdown, the position (856 bets), the pool candidate check, the closing line value and the betting benchmarks. The checks that fail are the log and Brier scores against the closing odds. The forecast is the parent's consensus, unchanged, so those two fail for every member of the family.
- **The early seasons do not lose.** 2005/06 and 2006/07 give 238 bets at +20.8% (standard error 10.5%), where the parent lost 10.1% per unit on 768 bets. From 2007/08 on, 618 bets return +22.4% (5.8%). So the thesis's guess about the parent's early losses held: they came from prices in Betbrain's `BbMx` that no named bookmaker offered.
- **After the source.** Inside the paper's sample (to 2015-12-31), 625 bets return +22.4% (standard error 6.3%). After it, 231 bets return +20.8% (8.0%), and the Sharpe ratio is +1.02 over 2,595 periods. From 2018/19 on, the rule places only 136 bets in eight seasons.
- **By bookmaker.** Interwetten gives 275 bets at +11.6% (6.3%), Stan James (`SJ`) 117 at +51.0% (19.0%), Bet&Win 116 at +33.9% (14.6%) and William Hill 114 at +12.2% (12.3%). Pinnacle gives 12 bets at -66.7%. Every division and 14 of the 21 seasons return more than 0.
- **The price is often above the market's maximum.** `Max` is the best price over a set of bookmakers that should hold the named ones. But in 553 of the 856 bets, the named bookmaker's price is above `Max` for the same outcome. That is so in both eras of the data: in 15% of the matches before 2019/20 (Betbrain) and in 6% after (Oddsportal), a named bookmaker has some price above `Max`. So the named prices and the averages were not taken at the same moment, or not from the same feed. Those 553 bets return +27.6% (standard error 6.9%). The other 303, at a price at or under `Max`, return +11.6% (6.8%).
- **What that can mean.** On a bet, the named bookmaker's own fair probability is a median 5.7 points under the consensus, and its margin is a median 10%, well above Pinnacle's 2% to 3%. So the bookmaker is not offering a cheap price: its whole line is different from the market's. One cause is a slow bookmaker, which is the thesis. Another is that the named price was taken before the market moved, and the average after it. Then the rule uses the later average to find an earlier price, which a trader at the time of the average could not get. The data have no time for each quote, so the test cannot tell these two causes apart. The 303 bets at or under `Max` are the safer estimate: +11.6% is 1.7 standard errors from 0.
- The closing line value compares the price taken with the closing odds. The rule takes the best of many prices, so most of its bets beat a closing consensus partly by construction.
- The family's other members keep their verdicts after the rerun with three trials. `football-odds-dispersion-all-divisions` now has a deflated Sharpe ratio of 0.333, and `football-odds-dispersion` 0.009. Both stay rejected.

- **2026-12-19 (#3719):** `football-odds-dispersion-kalshi` is the family's fourth trial: this rule's consensus at Kalshi's asks. It placed 24 bets and is rejected. With four trials, this unit's deflated Sharpe ratio is 0.989, and its verdict stays "paper trade".
- **2026-12-20 (#3725):** the paper trade now reads Kalshi's order books just after it decides on a match. Its paper record gives the odds of its bets at the bookmaker and on Kalshi, and whether Kalshi had USD 1,000 on offer. The rule doesn't read these prices.
- **2027-01-01 (`draw-0101012656`):** `football-odds-dispersion-named-within-max` is the family's sixth trial. Rerun with 6 trials on football-data through 30 December 2026 (5,191 match dates, 859 bets at +21.8% per unit staked, Sharpe +0.94, +10.7% a year), this unit's deflated Sharpe ratio drops to 0.438 against the level of 0.95, and its verdict changes from `paper trade` to `rejected`. The figures under "In brief" are the current record's.

## What it did without

- The paper used closing odds. The harness gives a strategy only the pre-closing odds, because the closing odds are not known before kickoff.
- football-data's files do not give the time of each quote. So the test cannot check that a named price and the average were on offer at the same moment. This is the main doubt in the result, and a paper trade can answer it: it takes each price and the average at one time.
- Bookmakers limit the accounts of winners, and the paper's authors had theirs limited. Interwetten, Stan James and Bet&Win give most of the bets. A paper trade must record whether each of them still offers the price, and the stake.
- The paper used 818 leagues. The store has twelve divisions.

## Literature issues

None opened. Kaunitz, Zhong and Kreiner (2017) was #67, which is closed, and `docs/literature/beating-the-bookies.md` reviews it.
