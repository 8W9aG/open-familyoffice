# Back the low-scoring close draw only above the market's fair price

Draw `draw-1223084727`: a revise draw for a daily strategy in the sports betting market, on `football-low-scoring-close-draws`. This unit is the third trial in the `football-low-scoring-draws` family. I wrote this thesis before any test. A betting strategy replays match by match on match dates. The daily horizon is the rule's clock: before each match date it reads each team's recent league matches.

## In brief

- **Claim:** Betting low-scoring close draws only above the market's fair draw price removes the parent's margin drag and turns returns positive.
- **Rule:** Bet one unit on the draw at the best price when both teams averaged at most 2.0 goals over 10 matches, the gap is under 0.10, and `p_draw * best_odds > 1.0`.
- **Result:** Sharpe +0.26 and +2.3% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 2.0%; rejected.

## The claim

In `football-low-scoring-close-draws`, the draw rate beat the market's draw probability, yet the rule still lost money to the bookmakers' margin. This revision keeps the same low-scoring and close-match filters. It bets only when the best bookmaker's draw price beats the market's fair draw price, removing that margin drag. On the same five divisions (F2, D2, G1, E2 and I2), the return per unit staked is above 0.

## What failed in the unit it revises

`football-low-scoring-close-draws` bet the draw whenever both teams averaged at most 2.0 goals over their last 10 league matches. It also required the market's home and away probabilities to differ by less than 0.10. It placed 686 bets and lost 2.0% per unit staked (rejected).

Its bets still ended in a draw 32.7% of the time against a market draw probability of 31.6%, a gap of 1.1 percentage points. Its mean closing line value was +0.4%. That edge could not clear an 8.0% mean bookmaker margin.

The rule bet unconditionally on every qualifying match, even when the best draw price sat below the market's own fair draw price `1 / p_D`. Paying a positive effective overround turns a small probability edge into a negative return. This revision adds one price filter with no tuned threshold: bet only when the best individual bookmaker's draw odds beat the market's de-margined draw price (`p_D * best_draw_odds > 1.0`).

## The mechanism

Dixon and Coles (1997) show that 0-0 and 1-1 occur more often than independent Poisson goals predict. When two teams are evenly matched and both play low-scoring matches, that excess concentrates in the draw. In `football-low-scoring-close-draws`, the realized draw rate exceeded the market consensus by 1.1 percentage points, and closing odds moved slightly toward the draw.

Even with a real 1-point probability edge, a bettor loses money when the quoted price includes a 4% to 8% overround. Bookmakers disagree on the draw price across a match card. When one bookmaker posts draw odds strictly above the market's consensus fair price `1 / p_D`, the bettor pays zero or negative effective margin against consensus. Combining that price discount with the low-scoring, close-match selection lets a modest probability edge clear the cost of betting.

The counterparties who lose to the rule are slow or soft bookmakers that lag the consensus draw price on low-scoring, evenly matched fixtures. Bettors who push home or away prices short while leaving the draw long also lose to it.

The counter-claim is strong. First, the +1.1 percentage point excess draw rate over 686 bets had a standard error near 1.8 percentage points, so it may be noise. Second, filtering for `p_D * best_draw_odds > 1.0` shrinks an already small sample of 686 bets, which lowers statistical power. Third, the consensus probability comes from pre-match quotes across soft and sharp bookmakers. Beating that consensus slightly does not guarantee beating the true closing price. Fourth, a single bookmaker's high pre-match draw quote can be a stale or un-executable line rather than genuine value.

## The sources

No paper or post found by this unit tests this exact rule. The rule is this unit's own, so its spec has no `source`.

- Dixon, M. J. and Coles, S. G. (1997). "Modelling Association Football Scores and Inefficiencies in the Football Betting Market." *Journal of the Royal Statistical Society: Series C* 46(2), 265-280. Reviewed in `docs/literature/dixon-coles-football.md`.
- `football-low-scoring-close-draws`: the parent unit this revises, and its diagnostic table.
- `football-low-scoring-draws`: the root unit of the family.
- `football-close-match-draws`: the close-match filter (`max_gap: 0.10`).
- `docs/literature/football-data.md`: documents that football-data's Pinnacle odds are systematically out of date from 23 July 2025.

## What the dependency graph says

Nothing. The five divisions have no daily bars, and `registry/graphs/all.json` and `registry/graphs/suggested-edges.json` hold no edge into or out of them (`docs/tickers/D2.md`, section 4, records this for D2). The rule uses no graph edge.

## The exact rule

- Tickers: F2, D2, G1, E2 and I2 from football-data.co.uk, on pre-closing odds.
- Bookmakers: the individual bookmakers in `football_favourites_best_price.BOOKS` (excluding `Avg`, `Max` and the Betfair exchange). From 23 July 2025 (`PINNACLE_STALE_FROM`), the rule omits Pinnacle (`PS`) because football-data reports its odds as systematically out of date from that day.
- A team's recent matches: its last `window: 10` league matches in the same division before the match date, from this season or earlier seasons. The rule skips any team with fewer than 10 matches.
- Goals a match: the mean, over those 10 matches, of goals scored plus goals conceded.
- Market probabilities: for each outcome, the mean of `1 / odds` across the eligible bookmakers that quote all three outcomes, scaled to sum to 1. They also serve as the forecast for the scoring checks.
- Bet: place one unit, 1% of the bankroll, on the draw at the highest pre-match draw price among the eligible bookmakers. Three conditions must all hold:
  1. Both teams' goals a match are at or below `max_goals: 2.0`.
  2. The market's home and away probabilities differ by less than `max_gap: 0.10`.
  3. The best draw price strictly beats the market's fair draw price: `p_draw * best_draw_odds > 1.0`.
- The rule never bets home or away wins.
- Benchmark: cash.
- Parameters: `window: 10`, `max_goals: 2.0`, `max_gap: 0.10`, `unit_stake: 0.01`. Every parameter comes from the parent unit, and the test runs no other value.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, above `football-low-scoring-close-draws`'s -2.0%, and positive closing line value. The bets should still end in a draw more often than the market's draw probability.

A return per unit staked at or below 0, or a rejected verdict, refutes the claim. A small positive return that fails StepM or the 3-trial deflated Sharpe ratio does not support the claim either. A return better than -2.0% but at or below 0 shows only that removing high-overround quotes cut the parent's loss without creating an edge.

## The result

Rejected. The harness ran 2000-08-11 to 2026-05-21 across 5,280 match dates and placed 25 bets. The family rerun counts 3 trials: `football-low-scoring-draws` has DSR 0.018 and `football-low-scoring-close-draws` has DSR 0.073. Both earlier members stay rejected.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | +45.6% | Random null: -8.3% (p = 0.038), favourite: -6.2%, parent: -2.0% |
| Mean closing line value | +6.2% | 64.0% of bets beat the closing line |
| Bankroll Sharpe ratio | +0.26 | +2.3% a year, against bills' +1.9% a year |
| Max drawdown | -2.0% | — |
| Deflated Sharpe ratio | 0.63 | Level 0.95, over 3 trials |
| Mean bookmaker margin | 8.0% | — |

A read-only diagnostic outside the harness replayed the 25 bets. These rows are not trials and do not count in the ledger. Their return per unit matches the harness's +45.6%.

| The rule's bets | Bets | Draws | Draw rate | Market's draw probability | Return per unit |
| --- | --- | --- | --- | --- | --- |
| All | 25 | 11 | 44.0% | 30.7% | +45.6% |
| G1 | 10 | 5 | 50.0% | 31.6% | +63.7% |
| E2 | 9 | 4 | 44.4% | 29.2% | +51.4% |
| F2 | 2 | 1 | 50.0% | 32.4% | +55.0% |
| D2 | 2 | 1 | 50.0% | 30.7% | +65.0% |
| I2 | 2 | 0 | 0.0% | 31.1% | -100.0% |
| To 2012 | 0 | 0 | — | — | — |
| From 2013 | 25 | 11 | 44.0% | 30.7% | +45.6% |

- **The verdict refutes the claim.** The rule fails the 3-trial deflated Sharpe ratio (0.63 against 0.95) and StepM. It also misses the shared-pool bar (in-market PSR 0.946 against 0.95 over 25 in-market periods).
- **The price gate shrank the sample too far.** Requiring `p_draw * best_draw_odds > 1.0` cut the parent's 686 bets down to 25 bets in 26 years. Zero bets qualified before 2013, when margins in these files were wider.
- **The small-sample numbers look strong, yet carry wide noise.** Eleven draws in 25 bets (44.0% against 30.7% market probability) has a standard error near 9 percentage points. The rule passed excess after costs and tax (monthly Sharpe gap +0.0859, p = 0.0082) and closing line value (+6.21%, 64.0% beat close). It also passed betting benchmarks (+45.6% against the -8.3% random null, p = 0.038).
- **Bookmaker concentration.** Ten bets went to Bet365, seven to Pinnacle, three to Interwetten, two each to Bet&Win and VC Bet, and one to 1xBet. The pre-match consensus forecast scored worse than closing odds on log score (1.0286 vs 1.0233, DM z = +10.41). It also lost on Brier score (0.6181 vs 0.6147, DM z = +9.79).
- **No after-the-source check.** The rule is this unit's own and has no `source`.

## What it had to do without

- **Over/under 2.5 goals odds.** The parser keeps only home, draw and away prices, so the rule estimates scoring from ten past matches rather than the totals market.
- **Timestamped odds across more bookmakers.** Football-data records a single Friday or Tuesday snapshot for a small bookmaker set, leaving only 25 bets in 26 years. It also cannot prove that the best quote and consensus were live at the same minute.
- **All registered divisions.** Restricting to the parent's five divisions kept the revision apples-to-apples, at the cost of sample size.

## Literature issues

None opened. The only paper this unit cites, Dixon and Coles (1997), already has a review in `docs/literature/dixon-coles-football.md`.
