# Back strong favourites at the best bookmaker's price

Draw `draw-1202164018`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test. A betting strategy is replayed match by match, so the run is on match dates, not quarters.

## In brief

- **Claim:** Bookmakers shade longshots more than favourites, so a strong favourite at the best price returns more than its cost.
- **Rule:** Bet one unit on the home or away team when the best pre-match odds on it are 1.67 or less, in the four English divisions.
- **Result:** Sharpe -0.30 and -4.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 76%; rejected.

## The claim

Bookmakers shade the odds of longshots more than those of favourites: the favourite-longshot bias. So a strong favourite, bought at the best price any one bookmaker offers, can return more than its cost. Back the home or away team, one unit, whenever the best pre-match odds on it among individual bookmakers are 1.67 or less, an implied probability of 60% or more. Over the four English divisions, the return per unit staked is above 0.

## The mechanism

Bettors overpay for longshots, the small chance of a large payout, so bookmakers can take more margin there and less on favourites. At the best price across many bookmakers, the margin on a strong favourite may fall below the bias, leaving a profit. The ones who lose are the longshot bettors, who pay for it.

## The sources

- Angelini and De Angelis (2019), "Efficiency of online football betting markets", International Journal of Forecasting 35(2), reviewed in `docs/literature/football-betting-efficiency.md`. With the best odds across 41 bookmakers from 2006 to 2017, they find a profitable bias in Italy (odds of 1.67 or less: 896 bets, 2.09% mean return), Spain and Greece. For England the slope isn't significant: they find the English market efficient. The review notes that none of their mean returns is significant, with t-statistics of 0.2 to 1.4.
- `docs/literature/favourite-longshot-bias.md`: the bias in betting markets generally.
- `dixon-coles-football`: backing the favourite at the average price lost 5.21% per unit staked on the same English divisions.

So the source predicts that this rule fails in England. This draw tests that prediction, on more seasons than the paper had.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on pre-closing odds, taken on Friday afternoon for a weekend match.
- Best price: the highest home and away odds among the individual bookmakers in the file (Bet365, Pinnacle, William Hill, Bet&Win, Interwetten, Ladbrokes, VC Bet and the rest), not the `Avg` or `Max` summary columns and not the Betfair exchange, which charges commission on winnings. These columns exist from 2000, so the run covers 2000 to 2026.
- Bet: one unit, 1% of the bankroll, on the home or away team whose best odds are 1.67 or less, at those odds. Draws are not bet, as in the paper.
- Forecast for the scoring checks: the mean odds across those bookmakers, as probabilities scaled to sum to 1.
- Benchmark: cash.

## The result expected, and what refutes it

Expected, from the paper's result for England: a return per unit staked near or below 0.

The claim is refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level.

## The result

Rejected, as the paper's result for England predicts. Run on 2000-08-12 to 2026-05-24, 4,760 match dates, with 8,214 bets.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -1.8% | Random bets: -6.7%; the favourite at the average price: -5.2% |
| Mean closing line value | -0.9% | 42.6% of bets beat the closing line |
| Bankroll Sharpe ratio | -0.30 | Cash: +3.24 |
| Max drawdown | -76.3% | — |
| Deflated Sharpe ratio | 0.07 | Level 0.95 |

- **It loses, but less than the market's margin.** The bookmakers' mean margin is 6.1%, and random bets lose 6.7%. Strong favourites at the best price lose 1.8%. So there is a favourite-longshot bias in England, and shopping for the best price recovers most of the margin, but not all of it.
- With odds near 1.5, one unit bet has a standard deviation of about 0.7 units, so the standard error of the return over 8,214 bets is about 0.8 points. -1.8% is about 2 standard errors below 0.
- Its closing line value is -0.9%, and only 42.6% of its bets beat the closing odds: on average, the price taken on Friday was worse than the market's price at kickoff.
- After the paper's sample, which ends in 2017, its Sharpe ratio is +0.06, against -0.48 before. The losses are mostly before 2018. Whether the bias or the best prices changed after 2018 was not measured.
- The drawdown of -76.3% comes from staking 1% of the bankroll on each of 8,214 bets at a negative return.

Refuted. In England, strong favourites at the best individual bookmaker's price lose 1.8% per unit staked, so the market is close to efficient for them, as Angelini and De Angelis found. A test in Italy, Spain or Greece, where they found the bias large enough to profit from, needs those divisions registered as tickers.

**2026-12-02:** `football-favourites-southern-europe` is a second trial in this family. With two trials counted, this unit's deflated Sharpe ratio is 0.06. Its verdict doesn't change.
