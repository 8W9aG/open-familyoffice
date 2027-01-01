# Back a named bookmaker's price at or under Max when it beats the consensus, in 22 divisions

Draw `draw-0101012656`: a revise draw for a daily strategy in the sports betting market, of `football-odds-dispersion`. That unit is the family's first member, so this spec names `family: football-odds-dispersion`. This is the family's sixth trial, after `football-odds-dispersion`, `football-odds-dispersion-all-divisions`, `football-odds-dispersion-named-books`, `football-odds-dispersion-22-divisions`, and `football-odds-dispersion-kalshi`. This thesis was committed before any code was written or any test was run.

## In brief

- **Claim:** Named bookmakers' prices at or under Max that beat the consensus by 0.05 still earn a positive return across 22 divisions.
- **Rule:** In 22 divisions, bet one unit at the best named price at or under Max when it beats 1 over the consensus less 0.05.
- **Result:** Sharpe +0.50 and +5.0% a year, against bills' +1.8% a year, from 2005 to 2026, with a drawdown of 11.9%; rejected.

## What failed before

The family's earlier trials left one main doubt unresolved:

- `football-odds-dispersion` (E0 to E3, anonymous `Max` vs `Avg`) lost 1.6% per unit staked over 598 bets and was rejected.
- `football-odds-dispersion-all-divisions` (12 divisions, anonymous `Max` vs `Avg`) had a 59% drawdown and was rejected.
- `football-odds-dispersion-named-books` (12 divisions, best named bookmaker vs `Avg`) reached `paper trade` (+22.0% per unit over 856 bets, Sharpe +0.96), **but** in 553 of its 856 bets the named bookmaker's price was strictly above the market's `Max` column. That means the named quote and `Avg` were scraped at different moments or from different feeds, so the rule may have used a later average to pick an earlier, stale price. The 303 bets at or under `Max` returned +11.6% with a standard error of 6.8% (1.7 standard errors from 0), too few to confirm.
- `football-odds-dispersion-22-divisions` (22 divisions, best named bookmaker vs `Avg`, without capping at `Max`) was rejected on its deflated Sharpe ratio (0.503 over 5 trials) and kept the same `price > Max` timestamp-mismatch exposure.
- `football-odds-dispersion-kalshi` (12 divisions, Kalshi ask with fee vs `Avg`) placed 24 bets at -31.7% per unit and was rejected.

This revision directly removes the suspected cross-feed timestamp mismatch by restricting named bookmaker quotes to prices at or under `Max`, and runs on all 22 registered divisions (`football-all-divisions`) to roughly double the sample size relative to the 12-division `price <= Max` subset.

## The claim

Across all 22 registered football divisions, when a named bookmaker's pre-match price is at or under the market's `Max` column and still beats the bookmakers' consensus (`Avg`) by more than the margin `alpha = 0.05`, backing that outcome at one unit earns a positive return per unit staked and beats Treasury bills.

## The mechanism

- **Contemporaneous slow bookmakers, not feed-timing artefacts.** Requiring `price <= Max` excludes named quotes that sit above the contemporaneous Betbrain or Oddsportal maximum and therefore could not have been available when `Avg` and `Max` were recorded. Any remaining price above `1 / (pcons - alpha)` is a genuine outlier inside the market's observed envelope, offered by a slow or promotional named bookmaker.
- **Who loses:** named bookmakers that leave an individual outcome priced far above the consensus while staying within the market's quoted maximum.
- **Why it may fail:**
  - **Most of the named-books edge may have been timestamp leakage.** In `football-odds-dispersion-named-books`, the 553 bets with `price > Max` returned +27.6% per unit, while the 303 bets with `price <= Max` returned +11.6% (1.7 standard errors). Removing `price > Max` removes roughly two-thirds of the bets, which may leave too little return or too little power to clear the deflated Sharpe ratio across 6 trials.
  - **Residual timing mismatch and account limits.** Even when `price <= Max`, football-data does not timestamp each bookmaker's quote, and real bookmakers limit winning accounts (as Kaunitz, Zhong and Kreiner 2017 reported).
  - **Scoring checks.** The consensus forecast `1 / Avg` scaled to sum to 1 is unchanged from the parent and scores worse than closing odds across the family.

  Because the family now has 6 trials and excluding `price > Max` cuts bet count sharply, the expected harness verdict is a rejection even if the return per unit staked stays positive.

## Hindsight

This is not an independent test. The write-ups of the five earlier family members were read before writing this thesis, including the post-hoc split in `football-odds-dispersion-named-books.md` showing that the 303 bets with `price <= Max` in the 12 divisions returned +11.6% (SE 6.8%). The 10 additional divisions in `football-all-divisions` have never been tested under the `price <= Max` filter, and the harness counts all 6 trials in `family: football-odds-dispersion` in the deflated Sharpe ratio. No match prices or outcomes were queried for this thesis.

## The sources

- **Main source:** Lisandro Kaunitz, Shenjun Zhong, and Javier Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824 (`docs/literature/beating-the-bookies.md`). Its sample ends in `2015` (`sample_end: 2015`) and it was published in `2017` (`published: 2017`). The harness splits the sample at `2015-12-31` for the after-source check.

No source tests the `price <= Max` filter; it addresses the data-feed mismatch found in `football-odds-dispersion-named-books`.

## What the dependency graph says

The dependency graph has no football series and no node for the divisions in `football-all-divisions`. This thesis therefore uses no edge of the graph, and neither agrees nor disagrees with one.

## The exact rule

- **Matches:** the 22 divisions in `registry/baskets/football-all-divisions.yaml`, on football-data's pre-closing odds (`Avg`, `Max`, and the named bookmakers in `football_favourites_best_price.BOOKS`, excluding Pinnacle `PS` from `2025-07-23` onward via `named_books`).
- **Required quotes:** skip a match if `Avg` or `Max` is missing, or if no named bookmaker has all three pre-match prices.
- **Consensus:** for each outcome, `pcons = 1 / Avg`. The forecast for scoring checks is `1 / Avg` scaled to sum to 1, unchanged from the parent.
- **Within-Max named price:** for each outcome, consider only named bookmakers whose pre-match price for that outcome is at or under `Max` (`price <= best[outcome]`). If none qualifies for that outcome, place no bet on that outcome. Otherwise take the highest qualifying named price (breaking ties in `BOOKS` order, as `max` does).
- **Bet:** one unit (`unit_stake: 0.01`, 1% of the bankroll) on each outcome where `pcons > alpha` and the qualifying named price is strictly above `1 / (pcons - alpha)`, with `alpha: 0.05`, at that named bookmaker's price.
- **Benchmark:** cash, as three-month Treasury bills.

Every parameter (`alpha: 0.05`, `unit_stake: 0.01`, `BOOKS`, `football-all-divisions`) is taken unchanged from the earlier family members with no search.

## The result expected, and what refutes it

Expected, if the claim holds: a positive return per unit staked across the 22 divisions (and after 2015) above 0 by more than two standard errors, beating the random-bet and favourite benchmarks, and a passing harness verdict (`candidate` or `paper trade`).

Refuted if the return per unit staked is at or below 0, or if the harness's verdict is `rejected`.

## The test

`uv run python scripts/backtest.py football-odds-dispersion-named-within-max --family`, one trial, from 2005-07-29 to 2026-12-30 (5,626 match dates across all 22 divisions in `football-all-divisions`). The rule is `open_familyoffice/strategies/football/pricing/football_odds_dispersion_named_within_max.py`, with its tests in `tests/test_football_odds_dispersion_named_within_max.py`. It used the pre-test parameters above with no other parameter set tried. Football-data's `matches/` and `kalshi_matches/` were refreshed from the Modal Volume before the run. Because the family now has 6 trials, all five earlier members were rerun too; `football-odds-dispersion-named-books` moved from `paper trade` to `rejected` (DSR 0.438 over 6 trials), and a dated note was added to its write-up.

## The result

**Rejected.** The figures below are net of costs and before UK tax (`backtests/football-odds-dispersion-named-within-max.json`).

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +181.6% | +47.0% |
| Return a year | +5.0% | +1.8% |
| Volatility | 6.5% | 0.4% |
| Sharpe ratio | +0.50 | — |
| Sortino ratio | +0.90 | — |
| Max drawdown | -11.9% | 0.0% |

| Betting measure | Value | Reference |
| --- | --- | --- |
| Bets | 616 | Uncapped 22-division sibling: 1,655 |
| Return per unit staked (ROI) | +11.28% | Random null: -8.38% (p = 0.001); favourite: -4.96% |
| Mean closing line value | +8.06% | 87.3% of 355 bets with closing odds beat the closing line |
| In-market periods | 487 (8.7% time in market) | In-market PSR: 0.989; null p = 0.001 |
| Log score of consensus | 1.0035 | Closing odds: 0.9993 (DM z = +16.64, p = 0.000) |
| Brier score of consensus | 0.6002 | Closing odds: 0.5975 (DM z = +15.79, p = 0.000) |

- **It failed the deflated Sharpe ratio and forecast-scoring checks.** The deflated Sharpe ratio is 0.005 against the level of 0.95 over 6 trials, and the consensus forecast (`1 / Avg` scaled to sum to 1) scores worse than closing odds on log and Brier loss, as in every member of the family.
- **It passed every return, drawdown, and betting-benchmark check.** StepM rejects zero alpha at a 10% family-wise error rate, monthly excess over bills passes (`p = 0.0060` over 253 months, mean excess +0.0123% a period), maximum drawdown is 11.9% (well under the 50% cap), it qualifies as a pool candidate (`in-market PSR 0.989`, `null p = 0.001`), and its +11.28% ROI beats both the price-matched random-bet null (-8.38%, `p = 0.001`) and backing the favourite (-4.96%).
- **After the source.** Inside Kaunitz, Zhong and Kreiner's sample (to 2015-12-31, 2,725 periods), net Sharpe is +0.43 (mean excess +0.008% a period). After it (2,901 periods), net Sharpe rises to +1.30 (mean excess +0.017% a period), passing the after-source check.
- **What the `price <= Max` filter showed.** Removing every quote above `Max` cut the 22-division bet count from 1,655 to 616 (removing 63% of bets) and lowered ROI from +17.0% to +11.28%. That confirms two things: roughly half of the uncapped named-books return came from `price > Max` quotes, yet a statistically significant +11.28% ROI (`p = 0.001`, +1.30 after-source Sharpe) still remains inside the contemporaneous `Max` envelope.

**Did the thesis hold?** On the harness verdict, no: the verdict is `rejected` on the 6-trial deflated Sharpe ratio, which refutes the pre-test criterion. On the underlying betting claim, the edge did not disappear when `price > Max` quotes were removed (+11.28% ROI across 616 bets, `p = 0.001`), but with 63% fewer bets it no longer clears the multiple-testing bar of a 6-trial family.

## What it had to do without

- **No per-bookmaker quote timestamps.** Even among quotes with `price <= Max`, football-data does not timestamp individual bookmakers' odds against `Avg`.
- **No live account-limit model.** Bookmakers limit winning accounts, as Kaunitz, Zhong and Kreiner (2017) documented.

Timestamped per-bookmaker pre-match odds are recorded under `wanted` in `registry/strategies/football-odds-dispersion-named-within-max.yaml`.

## Literature

The thesis cites one source, Kaunitz, Zhong and Kreiner (2017), which `docs/literature/beating-the-bookies.md` already covers. No new literature issue was opened.
