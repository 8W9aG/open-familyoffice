# Back the home team when the away team is on a consecutive away match

Draw: `draw-1222055153` (explore, sports betting, weekly).

## In brief

- **Claim:** Odds understate the drag of a second straight away league match, so backing the home team beats the margin.
- **Rule:** Bet one unit at the best pre-match price on the home team whenever the away team also played away in its previous league match.
- **Result:** Sharpe -0.84 and -14.2% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 98.9%; rejected.

## The claim

In European league football, bookmakers price a team on a second consecutive away match too short. They therefore price its home opponent too long. Suppose the away team also played away in its previous league match of the season. A bet on the home team at the best pre-match price earns more than the bookmaker margin costs.

## The mechanism

Round-robin football leagues try to alternate each club's home and away matches. When fixture constraints force a team to play two away matches in a row, scheduling researchers call it an away break. Goossens and Spieksma (2012) show that European leagues treat consecutive away matches as a handicap and work to keep them rare.

The cost of an away break is both physical and routine. The travelling squad spends two straight rounds on the road, with extra travel and less recovery at its own training ground. It also plays twice in a row without home support. If bookmakers price each match from team strength and a fixed home advantage, they may understate the extra drag of a second straight away trip. The bettors who lose to this rule price the away team from its season record alone. The bookmakers who lose do not widen the home advantage for an away break.

The counter-claim is strong. Bookmakers set prices on every league fixture, and the schedule is public weeks in advance. In this registry, `football-rest-advantage`, `football-rest-match-load`, and `football-midweek-away` tested other schedule effects and were all rejected. Their bets lost about the bookmaker margin. A second consecutive away trip may lower the away team's win rate slightly. Even so, the effect may be smaller than the 3% to 7% margin in pre-closing odds.

## The sources

No paper or post read by this unit tests a betting rule on consecutive away matches. The rule is this unit's own, so its spec has no `source` field.

- Goossens, D. and Spieksma, F. C. R. (2012). "Soccer schedules in Europe: an overview." *Journal of Scheduling* 15(5), 641–651. The mechanism: why European football schedules minimise consecutive away breaks.
- `docs/literature/football-betting-efficiency.md`: Angelini and De Angelis (2019) on the efficiency of European football betting odds.
- `football-rest-advantage` and `football-midweek-away`: the nearest schedule-based rules in this registry.

## What the dependency graph says

The ticker reports for `I1`, `D2`, and `E3` (`docs/tickers/I1.md`, `docs/tickers/D2.md`, `docs/tickers/E3.md`) state that `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` have no edge into or out of these divisions. The graph reads daily price series, and a match table is not one. `P1` has no ticker report. The thesis uses no graph edge.

## The exact rule

- Tickers: the four football divisions in the draw's suggestions: `P1` (Primeira Liga), `I1` (Serie A), `D2` (2. Bundesliga), and `E3` (English League Two), from `football-data`. The fifth suggested ticker, `AFL`, has no odds in `afl-tables`, so the rule omits it.
- Previous match: each team's most recent played league match in the same division and season before the match date, in date order.
- Away break: the away team of the fixture played away in each of its last `min_away_run: 1` played league matches in the same division and season. This means the fixture is at least its second consecutive away league match.
- Bet: when the away team is on an away break, bet one unit on the home team to win. When the away team has no prior league match in the season, or played at home in its previous league match, place no bet. Draws and away wins are never bet.
- Price: the best pre-match price among the individual bookmakers in `football-data`'s files, not the `Avg` or `Max` summaries and not the Betfair exchange. Stake 1% of the bankroll per unit (`unit_stake: 0.01`).
- Forecast for the scoring checks: the mean-odds probabilities across the same individual bookmakers, scaled to sum to 1.
- Benchmark: cash.
- Parameters: `min_away_run: 1`, `unit_stake: 0.01`. I choose both before any test and run no other value.

## The result expected, and what refutes it

Expected: a return per unit staked above 0 after the best-price margin, a positive mean closing line value, and a verdict of at least `candidate`.

Refuted: a return per unit staked at or below 0, or a `rejected` verdict. A loss near the bookmaker margin with a negative closing line value would show that the market already prices consecutive away trips.

## The result

Rejected. The harness ran the rule from 2000-08-11 to 2026-05-24 over 4,987 match dates, placing 5,967 bets across 2,318 in-market dates.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -6.69% | Random bets: -9.39%, the favourite: -5.05% |
| Mean closing line value | -1.86% | 38.6% of the 3,220 bets with closing odds beat the closing line |
| Bankroll Sharpe ratio | -0.84 | -14.2% a year, against bills' +1.9% a year |
| Max drawdown | -98.9% | Cap 50% |
| Deflated Sharpe ratio | 0.000 | Level 0.95 (1 trial) |
| Mean gross exposure | 1.20% | 5,967 bets placed |

The backtest refutes the claim. The bets lost 6.69% per unit staked across 5,967 wagers, paying 205.72% of starting capital in Shin bookmaker margin. That loss is smaller than the mean pre-closing margin of 7.61% and better than price-matched random bets (-9.39%, p = 0.061). It is still worse than flat bets on the favourite (-5.05%) and far below zero.

Compounded at 1% per bet, the bankroll fell 98.1% in total (-14.2% a year, volatility 18.1%, Sortino -1.18, max drawdown -98.9%). Monthly Sharpe trailed bills by -0.2574 (one-sided p = 1.0000 over 274 months), and StepM does not reject zero alpha. The rule also missed the shared-pool screen (in-market return -0.172%, PSR 0.000). The lower tail exponent is 2.51 +/- 0.16, a warning that kurtosis-based standard errors may understate tail risk.

The closing line shows the market prices consecutive away trips before kick-off. Mean closing line value was -1.86%, and only 38.6% of bets beat the closing price. The pre-closing mean-odds forecast also trailed the closing odds on log score (1.0033 vs 0.9995, p = 0.000) and Brier score (0.6002 vs 0.5979, p = 0.000). Like `football-rest-advantage`, `football-rest-match-load`, and `football-midweek-away`, this schedule signal pays the bookmaker margin without finding a mispricing larger than it.

## What the unit had to do without

- League matches only. Domestic cup ties and European away fixtures do not appear in `football-data`, so the rule misses cross-competition away trips.
- No travel distance. A short local derby away counts the same as a long flight or coach trip.
- Pre-closing soft bookmaker odds, which carry a 7.61% mean margin and no limit or liquidity data.
- One fixed parameter set (`min_away_run: 1`, `unit_stake: 0.01`), chosen before any test.

## Datasets that would help

Recorded under `wanted` in `registry/strategies/football-away-break-fade.yaml`:

- All-competition match schedules (domestic cups and European tournaments) to capture real consecutive road trips across every competition.
- Club stadium coordinates to separate long-distance consecutive away trips from short local fixtures.

## Literature

The thesis cites Goossens and Spieksma (2012), which had no literature issue. I opened #3820 for that review. The other cited work, Angelini and De Angelis (2019), already has `docs/literature/football-betting-efficiency.md`.
