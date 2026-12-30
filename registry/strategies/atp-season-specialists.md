# Back for a quarter the ATP players who beat their odds in that quarter of past years

Draw `draw-1230144524`: an explore draw for a quarterly strategy in the sports betting market. This thesis was written before any test on prices. The rule's clock is the calendar quarter: it makes one list of players at the start of each quarter, and the list holds until the next.

## In brief

- **Claim:** An ATP player who beat his odds more in one calendar quarter than in the rest of the year does so again when that quarter returns.
- **Rule:** Each quarter, back in every match each player in the best fifth by his tilt to that quarter over the last three years.
- **Result:** Sharpe -0.53 and -15.3% a year, against bills' +1.7% a year, from 2007 to 2026, with a drawdown of 97.3%; rejected.

## The claim

An ATP player who beat his closing odds more in one calendar quarter than in the rest of the year, over the last three years, does so again when that quarter returns. So a bet on each of his matches in that quarter returns more than 0 per unit staked.

## The mechanism

The tour's calendar gives each quarter its own courts. The first has hard courts and then the clay of South America. The second has clay and grass. The third is mostly hard courts, and the fourth is hard courts, many of them indoors. A player's game suits some courts better than others, and that changes slowly. Bettors may price him on his ranking and his latest results, which come from the courts of the quarter before. Then the price of a specialist lags each year when his season starts.

The bettors who lose to the rule are those who back the better-known or better-ranked opponent of a specialist in his own season.

The counter-claim is strong for three reasons:

- Everyone knows who the clay-court players are, and the closing price is the sharpest price of the match.
- Most of a player's tilt is luck. With 15 to 40 matches in a season's sample, luck alone gives his mean surprise a standard error of about 0.07 to 0.12 wins a match.
- The bookmaker's margin of 2% to 3% at Pinnacle, and about 5% to 7% at bet365, must be beaten.

## The sources

- `docs/literature/shin-betting-odds.md` (Štrumbelj, 2014): Shin's method takes the margin out of odds better than plain scaling. Plain scaling would favour the players who are often the favourite.
- `docs/literature/jkp-replication-crisis.md` (Jensen, Kelly and Pedersen): seasonality is one of the 3 themes of 13 in stock returns that did not replicate at 75% or more. The rule has the shape of a return seasonality, so this lowers its prior. It is an analogy, not evidence on sport.
- `docs/literature/betting-returns-accuracy.md` (Wunderlich and Memmert, 2020): returns on a small number of bets say little, so a rule that places many bets is easier to judge.
- The rule is this unit's own. No source gives it, so the spec has no `source`, and the backtest is not split at a date. The run was unattended, so no web search was made. The statements on courts and bettors are general knowledge, not cited findings.

**What was known before.** `atp-odds-momentum` backed the players with the best mean surprise over twelve months, whatever the season. It was rejected, with -4.1% per unit staked, and its best fifth did worse than its worst. This rule takes a player's all-year surprise out, so it doesn't rank on the same thing. But the same prices gave no lag there, so the prior is low. `docs/tickers/ATP.md` (`data_through: 2026-12-13`) has an idea near this one: a surface rating against the close. That idea rates players on each surface and bets on the gap to the price. This rule has no rating and reads no surface, because the replay's match carries none. The report gives no return by a player's season, so I saw no result that bears on the rule. It does say that Pinnacle's favourite lost money on every surface.

**The dependency graph.** The graph has no edge into or out of `ATP`, because a match table is not a price series. The thesis uses no graph edge.

## The exact rule

- Ticker: ATP. The results are ESPN's, and the prices are tennis-data.co.uk's.
- The surprise: 1 for a win or 0 for a loss, minus the player's chance in the closing odds after Shin's method. Only a completed match with prices counts.
- The tilt: a player's mean surprise in the same calendar quarter of the last three years (`years: 3`), minus his mean surprise in the other nine quarters of that window.
- The list: on the first match date of a calendar quarter, rank by tilt the players with at least 15 counted matches in each of the two parts (`min_matches: 15`). List the best fifth, rounded down (`share: 0.2`).
- Bet: in each match of the quarter with exactly one listed player, one unit, 1% of the bankroll, on him (`unit_stake: 0.01`). A match between two listed players gets no bet.
- Price: Pinnacle's closing price, or bet365's when Pinnacle has none. tennis-data has only closing prices, so the rule decides at the start of the match. A bet that the bookmaker voids gets its stake back.
- Benchmark: cash.
- No other value of any parameter is run on prices.

**How the values were chosen.** They were set by hand. I counted the players with at least 10, 15 and 20 matches, and the bets that the list selects, and read those bets' prices. I read no result or return of those bets.

## The result expected, and what refutes it

Expected: about 8,800 bets from 2008 to 2026, on about 20 listed players a quarter and 10 in the fourth, at a median price of 1.8. The standard error of the return should be about 1.4 points, so a true edge of 4% would show.

The claim is refuted if the return per unit staked is at or below 0, or if the deflated Sharpe ratio is below the harness's level. If the listed players win more often than their margin-free odds say, but the return is still negative, then the prices do leave out part of the season, by less than the margin.

**One check fixed now.** Whatever the result, the rule is run once more outside the harness on the worst fifth: the players with the lowest tilt. If the prices lag behind a player's season, the best fifth must return more than the worst fifth.

## The result

Rejected. Run on 2007-01-01 to 2026-12-13, 5,692 match dates, with 8,836 bets. The returns, the Sharpe ratio and the drawdown are net of the bookmaker's margin and before UK tax.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -3.3%, standard error 1.4 points | Harness's random bets: -7.4%, p = 0.001; the favourite: -3.8% |
| Bankroll Sharpe ratio | -0.53 | — |
| Return a year | -15.3% | Bills: +1.7% |
| Max drawdown | -97.3% | Cap: 50% |
| Deflated Sharpe ratio | 0.01 | Level 0.95, over 1 trial |
| Monthly Sharpe ratio over bills, against the benchmark's | -0.17, p = 0.99 | Level 0.10 |

- **The claim is refuted by the test set before the run.** The return per unit staked is below 0 by more than two standard errors.
- **There is no clear edge under the margin.** The listed players won 0.2 points more often than their odds said, with the margin removed by Shin's method. The standard error is 0.5 points, so this could be chance. Even if it is real, it is far below the margin.
- **The harness's random bets flatter the rule.** They come from every price between the rule's lowest and highest (1.00 to 76), so they hold more longshots than the rule does. Against random bets at the rule's own prices (below), it did no better than chance.
- **There is no closing line value.** The bets are at the closing price, so that measure isn't available.

The harness's scores of the forecast (log loss 0.5726 against 0.5723) say nothing about the rule. The forecast is the closing price itself, with the margin removed in a simpler way.

**The check on the worst fifth.** The thesis fixed this before the test. It ran outside the harness. Each random bet is drawn from at least 200 outcomes nearest in price at the same bookmaker, with every outcome of a tied price in the draw, 2,000 times.

| The list | Bets | Return per unit staked | Random bets at the same prices | Won, less priced |
| --- | --- | --- | --- | --- |
| Best fifth (the rule) | 8,836 | -3.3% ± 1.4 | -4.1%, p = 0.25 | +0.2 ± 0.5 points |
| Worst fifth | 9,976 | -3.9% ± 1.2 | -3.8%, p = 0.55 | -0.4 ± 0.5 points |

The best fifth returned 0.6 points more than the worst, with a standard error of about 1.8. The order is the one that the thesis expects, but the gap is well inside chance. So a player's past season tells little that the closing price doesn't.

**Splits read after the test.** No rule was changed for them, and each is a hint at most.

| Bets | Number | Return per unit staked | Random bets at the same prices |
| --- | --- | --- | --- |
| 2008 to 2016 | 4,297 | -2.1% ± 2.2 | -4.3% |
| 2017 to 2026 | 4,539 | -4.4% ± 1.7 | -3.8% |
| First quarter | 2,946 | -3.0% ± 2.2 | -4.0% |
| Second quarter | 2,514 | -4.4% ± 3.1 | -4.6% |
| Third quarter | 2,306 | -3.8% ± 2.7 | -3.9% |
| Fourth quarter | 1,070 | -0.3% ± 3.4 | -3.6% |
| At Pinnacle | 7,898 | -2.5% ± 1.5 | -3.7% |
| At bet365 | 938 | -9.7% ± 3.4 | -7.7% |

Every split lost money. The second quarter has the clay season, where the story of specialists is best known, and the rule did the same as random bets there. The thesis did not hold.

## What it did without

- **The surface of each match.** The match rows have it, but the replay's match doesn't carry it. The quarter stands in for the surface, and it is a rough proxy: the first and the second quarters each mix two surfaces.
- **An early price.** tennis-data has closing prices only, so the rule bets at the sharpest price of the match. If a lag exists, it is more likely in the first quotes. Timed quotes are under `wanted` in the spec.
- **Pinnacle in every year.** It has no prices in 2009 and few in 2026, so 938 bets are at bet365's price, with a wider margin.

## Literature

No new issue was opened. The pages in `docs/literature/` that this thesis cites are already reviewed, and the unattended run made no search.
