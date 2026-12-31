# Back the team in worse form before the winter break when a soft price beats Pinnacle's fair odds

Draw `draw-1231053333`: a revise draw for a quarterly strategy in the sports betting market, revising `football-winter-break-form` (family `football-winter-break-form`). This thesis was written before any test. It is trial 2 in the family `football-winter-break-form`; it does not replace the first trial, whose result stays published.

## In brief

- **Claim:** Backing the team in worse pre-break form after a winter break beats cash when a soft bookmaker's price exceeds Pinnacle's fair odds.
- **Rule:** Bet one unit on the team 0.5 or more points per match worse over its last 9 pre-break matches, in both teams' first 9 post-break matches, when the best soft price beats Pinnacle's fair odds.
- **Result:** Sharpe -0.08 and +0.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 64.1%; rejected.

## What failed before, and how this revision addresses it

`football-winter-break-form` backed the team with at least 0.5 fewer points per match over its last 9 matches before a division's winter break, in each team's first 9 matches after the break, at any price. It placed 6,654 bets and lost 3.63% per unit staked, with a mean closing line value of -2.82% and a maximum drawdown of 97.6% (rejected, DSR 0.060). Yet its bets beat the price-matched random-bet null (-9.04%, p = 0.001) and the favourite (-5.69%) by more than 5 percentage points. The mean bookmaker margin of 7.49%—compounding to 202.27% of starting capital in Shin margin across 6,654 unscreened bets—swamped that relative advantage.

This revision keeps the exact divisions, winter-break definition, form window, post-break quarter, and 0.5-point form gap, and fixes the price filter: it bets only when the best soft-bookmaker price exceeds Pinnacle's margin-free fair odds.

## The claim

In the first quarter of matches after a division's winter break, backing the team in worse pre-break form returns more than its cost when the best soft-bookmaker price is above Pinnacle's margin-free fair odds. Across the twelve registered divisions (`E0` to `E3`, `D1`, `D2`, `I1`, `I2`, `SP1`, `SP2`, `F2`, and `G1`), the return per unit staked and the mean closing line value are both above 0.

## The mechanism

Two mechanisms combine:

1. **Price discipline against bookmaker margin.** Pinnacle accepts large stakes from informed bettors at a low margin, so its pre-closing odds with the margin removed provide a sharp estimate of true win probabilities. Betting only when a soft bookmaker offers a price strictly above Pinnacle's fair odds avoids paying the 7.5% average bookmaker margin that sank the parent trial.
2. **Post-break overreaction to stale form.** Wheatcroft (2020) reports that football odds overreact to runs of results. Across a winter break of at least 14 days, injured players return, squads train, and the January window opens, making pre-break form less informative. Soft bookmakers that shade post-break prices too heavily toward pre-break form leave the worse-form side overpriced relative to Pinnacle's sharp line.

The losers are soft bookmakers posting slow or shaded prices after the break, and bettors who extrapolate pre-break form.

The counter-claim is strong. First, Pinnacle's odds already incorporate pre-break form and break resets, so filtering by form gap may add nothing beyond the Pinnacle value check itself. Second, in `football-winter-break-form`, the worse-form team was often the longer price, and proportional scaling of Pinnacle's odds slightly overstates longshot probabilities (Štrumbelj, 2014). Third, sibling revisions that added the same Pinnacle value check (`football-season-start-goal-difference-gap-pinnacle-value` and `football-promoted-club-fade-pinnacle-value`) improved closing line value into positive territory but still failed to pass the deflated Sharpe ratio check.

## The sources

No paper tests this winter-break betting rule, so the spec sets no `source`.

- **Wheatcroft, E. (2020).** "Profiting from overreaction in soccer betting odds." *Journal of Quantitative Analysis in Sports* 16(3), 193–209. Mechanism for overreaction to runs of results. Open literature issue #1467.
- **Štrumbelj, E. (2014).** Reviewed in `docs/literature/shin-betting-odds.md`. Scaling implied probabilities to sum to 1 slightly overestimates longshot probabilities relative to Shin's model.
- **football-data.co.uk.** Reviewed in `docs/literature/football-data.md`. Notes that Pinnacle's odds in the feed became systematically out of date from 23 July 2025.
- **`football-winter-break-form`** (this registry, rejected): the parent trial whose unscreened bets beat the price-matched null (-3.63% vs -9.04%) but lost to the 7.49% bookmaker margin.
- **`football-season-start-goal-difference-gap-pinnacle-value`** and **`football-promoted-club-fade-pinnacle-value`** (this registry, both rejected): sibling revisions applying the same Pinnacle fair-odds filter.

## What the dependency graph says

The dependency graph (`registry/graphs/all.json`) reads daily price and macro series and contains no football divisions. This thesis uses no dependency-graph edge.

## The exact rule

- **Tickers:** the `football-divisions` basket (`E0`, `E1`, `E2`, `E3`, `D1`, `D2`, `I1`, `I2`, `SP1`, `SP2`, `F2`, and `G1`) from `football-data.co.uk`, on pre-closing odds, identical to `football-winter-break-form`.
- **Winter break:** in a division and season, the first gap of at least `min_break_days: 14` days between two consecutive match dates where the later date falls in December, January, or February.
- **Form before the break:** each team's points per match (3 for a win, 1 for a draw) over its last `form_matches: 9` matches in the division and season before the break's end. A team with fewer than 9 pre-break matches has no form and is not bet.
- **First quarter after the break:** a match qualifies when both teams have played fewer than `after_matches: 9` matches in the division since the break's end.
- **Side:** the team whose pre-break form is at least `min_gap: 0.5` points per match below its opponent's (home or away). Draws and the stronger-form team are never bet.
- **Fair odds and soft-book price check:** Pinnacle's (`PS`) pre-closing home, draw, and away odds, converted to implied probabilities and scaled to sum to 1, give the fair probabilities. The rule takes the best pre-closing price on the selected side among the individual soft bookmakers (`SOFT_BOOKS`, all books in `football_favourites_best_price.BOOKS` other than Pinnacle). It bets one unit (`unit_stake: 0.01`, 1% of bankroll) on that side only when `best_price * fair_prob > 1.0 + min_edge` (`min_edge: 0.0`).
- **No bet** when Pinnacle has no full three-way pre-closing quote, when no soft bookmaker has a full quote, or on or after 23 July 2025 (`PINNACLE_STALE_FROM`).
- **Forecast for the scoring checks:** Pinnacle's scaled probabilities when available, else the mean-odds forecast across `BOOKS`.
- **Benchmark:** cash. **Horizon:** quarterly, as drawn.
- **Parameters:** `min_break_days: 14`, `form_matches: 9`, `after_matches: 9`, `min_gap: 0.5`, `unit_stake: 0.01` from the parent, and `min_edge: 0.0` from the sibling Pinnacle-value units. No parameter is tuned.

## The result expected, and what refutes it

- **Expected:** far fewer bets than the parent's 6,654 (all from 2012/13 to 2024/25), a maximum drawdown well under the 50% cap, a mean closing line value above 0, and a positive return per unit staked. Because the bet count is much smaller and DSR counts 2 trials, the deflated Sharpe ratio may still fail 0.95.
- **Refuted if any of these holds:**
  - The return per unit staked is at or below 0.
  - The mean closing line value is at or below 0.
  - The verdict is `rejected`.

## The test

`uv run python scripts/backtest.py football-winter-break-form-pinnacle-value --family`, on 2026-12-31 UTC. It ran on `2000-08-11` to `2026-05-31` (`6,312` match dates) across the twelve registered divisions (`football-divisions`). This is trial 2 in the `football-winter-break-form` family; rerunning the family updated `backtests/football-winter-break-form.json` to count both trials (its DSR fell from `0.060` to `0.024`, verdict unchanged: `rejected`). Nothing in the rule changed after the thesis.

## The result

**Verdict: `rejected`.** Filtering for soft-bookmaker prices above Pinnacle's margin-free fair odds cut bet count from `6,654` to `577` and narrowed closing line value from `-2.82%` to `-0.80%`, but the strategy still lost money on its bets (`-4.42%` ROI) and failed every statistical and risk check:

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked | -4.42% | Price-matched random null: -8.84% (p = 0.244); favourite: -5.69%; parent: -3.63% |
| Mean closing line value | -0.80% | 46.8% of 577 bets beat the closing line (parent: -2.82%, 38.2%) |
| Bankroll return a year | +0.1% (+3.8% total) | Bills: +1.9% (+61.2% total); parent: -11.9% |
| Bankroll Sharpe ratio | -0.08 | Volatility 12.4%, Sortino -0.18 (parent: -0.31) |
| Max drawdown | -64.1% | Cap: 50% (parent: -97.6%) |
| Deflated Sharpe ratio | 0.198 | Level 0.95, over 2 trials |
| Shin margin paid | 56.27% of starting capital | Parent: 202.27% |

All three pre-test refutation tests fired:

- **Return per unit staked:** `-4.42%`, below `0` and even worse than the parent's `-3.63%`.
- **Mean closing line value:** `-0.80%` (`46.8%` beat closing line), still below `0`.
- **Verdict:** `rejected` — failed DSR (`0.198`), `StepM`, `excess after costs and tax` (monthly Sharpe over bills `-0.0237`, one-sided `p = 0.6418` over `298` months), `maximum drawdown` (`64.1% > 50%`), `pool candidate` (`319` in-market periods, `null p = 0.244`, `in-market PSR 0.330`), and both closing-odds scoring checks (`log score 1.0128 vs 1.0095`, `DM z = +11.54`; `Brier score 0.6068 vs 0.6047`, `DM z = +11.24`).

**Why the price filter did not rescue the family.** Backing the team in worse pre-break form predominantly selects underdogs and longshots (odds ranged from `1.50` to `51.00`). As noted in the pre-test mechanism, proportional scaling of Pinnacle's three-way odds overstates longshot win probabilities relative to Shin's model (Štrumbelj, 2014), letting negative-EV longshots pass the fair-odds threshold. Meanwhile, the negative closing line value (`-0.80%`) confirms that late money still moves away from the worse-form side after the winter break rather than toward it.

## What it had to do without

- **Exchange prices and post-July 2025 Pinnacle data.** Pinnacle's prices in `football-data.co.uk` start in 2012/13 and become stale from 23 July 2025; exchange data (`betfair-exchange-historical-odds`) is recorded under `wanted`.
- **January transfer window arrivals and departures.** Recorded under `wanted` (`football-january-transfers`), which would isolate clubs that genuinely strengthened during the break.

## Literature

Wheatcroft (2020) already has open literature issue #1467. Štrumbelj (2014) (`docs/literature/shin-betting-odds.md`) and `football-data.co.uk` (`docs/literature/football-data.md`) are already reviewed in `docs/literature/`. No new literature issues were opened.
