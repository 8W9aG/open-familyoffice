# Treasuries under hedging pressure and last-day relegation bets, under inverse volatility over a year

Draw `draw-1217084642`: a revise draw for a weekly portfolio in the bonds market. It names `bonds-weekly-hedging-pressure-relegation-minvar`. This unit is a new trial in that unit's family, and the old unit's result stays published. This thesis is committed before any test.

## In brief

- **Claim:** The same Treasury and relegation sleeves under inverse-volatility weights over a year beat the better sleeve alone, with a DSR of at least 0.95.
- **Rule:** Hold `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, weighted by inverse volatility over 416 dates, set again each week.
- **Result:** Sharpe +0.25 and +2.5% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 5%; rejected.

## The claim

The same two sleeves, `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, held with weights in inverse proportion to the volatility of each sleeve's last 416 dates of returns less the bill rate (about one year of the book's calendar), set again each week, give a Sharpe ratio over cash above that of the best member alone on the same calendar, with a deflated Sharpe ratio of at least 0.95.

## What failed, and what this revision changes

The minimum-variance book had a Sharpe ratio over cash of +0.18, above both members' (+0.14 and −0.11). But its deflated Sharpe ratio was 0.816, below the level 0.95, so its thesis was refuted. Its write-up found two weaknesses in the weighting:

- **A covariance from few joint moves.** The football sleeve bets on about 1.2% of match dates, all in May and June. So in a 252-date window, the covariance between the sleeves rests on a few days, and the minimum-variance solution uses that noisy estimate.
- **A seasonal clock.** The book has about 416 dates a year, so a 252-date window is about seven months. For part of each year it holds no bets, the football sleeve's excess has no spread, and it gets weight 0. For the rest, it holds a May, and the football sleeve gets most of the book. So the weights move with the window's place in the season, not with risk.

This revision changes only the weighting:

- `inverse_volatility` in place of `shrunk_min_variance`. It reads each sleeve's volatility alone, and no covariance.
- `window: 416` in place of 252: one year of the book's calendar (10,944 periods from 2000-08-12 to 2026-12-11 in the old record, about 416 a year). So each window holds one season's last day, and the football sleeve's volatility is read in each window.

The members, their parameters and the weekly rebalance stay the same.

**This change uses hindsight.** Both weaknesses come from the old run's write-up. The revision counts as a second trial in the family for this reason, and the family's DSR counts both.

## The mechanism

- **The sleeves.** The IEF sleeve earns, if anything, a premium that hedgers in Treasury futures pay to speculators (de Roon, Nijman and Veld 2000). The football sleeve earns, if anything, from teams that need a result more than their opponents do (Elaad, Kantor and Krumer 2018). Their returns have no common cause.
- **The weighting.** With two sleeves that have no common cause, the correlation is near 0, and the minimum-variance weights are then the inverse-variance weights. An estimated correlation from a few joint days adds only noise. Inverse volatility (DeMiguel, Garlappi and Uppal 2009 class it with the rules that estimate no means) uses no correlation. With a window of one year, the weights change slowly, so the book does not jump between the sleeves through the year.
- **Who loses.** Hedgers of Treasury books who pay to sell futures, and bettors who price the last-day motive too low. Both members' records say these losers did not pay enough here.

## The sources

- de Roon, F., Nijman, T. and Veld, C. (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3). Published 2000. The member's thesis states no sample end. Issue #1630.
- Elaad, G., Kantor, J. and Krumer, A. (2018), on sensitive football games: sample end 2013, published 2018, from the member's spec. Issue #1499.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), `docs/literature/optimal-versus-naive-diversification.md`.
- The old unit's record, `backtests/portfolios/bonds-weekly-hedging-pressure-relegation-minvar.json`, and its write-up.

No source tests this combination, so the spec has no `source`, and the whole span is in sample for the combination. Each member's after-source check stays in its own record.

## What the dependency graph says

IEF has no research report in `docs/tickers/`, and the 2020 build's suggested edges (`registry/graphs/suggested-edges.json`, `all-2020-01-01`) have no edge onto IEF. `docs/tickers/SP1.md` covers the La Liga match table, not a price. The rule uses no edge.

## The exact rule

- Holdings: `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, each run by its own spec.
- Weighting: `inverse_volatility`, `window: 416` dates. A sleeve with no spread in the window gets weight 0.
- Horizon: weekly, the members' own. The weights are set again at the first date of each ISO week.
- The harness's defaults for the venue, the tax regime and the bill rate. The benchmark is cash.
- `family: bonds-weekly-hedging-pressure-relegation-minvar`.

## The result expected, and what refutes it

Expected: The football sleeve's volatility over a year is lower than the IEF sleeve's, so it gets most of the weight in most weeks. The book's return is then near the bill rate, with a small part of the IEF sleeve's premium and a small loss from the bets. Its Sharpe ratio over cash will be near the IEF sleeve's, and could be lower than the old book's +0.18, because the old book's weights moved IEF's exposure up in the months with no bets in the window. Neither member has an edge on its own record, and the family now counts two trials. So I expect the book to be rejected.

Refuted if the book's Sharpe ratio over cash is not above the best member's on the same calendar, or if the deflated Sharpe ratio is below 0.95.

## The result

The test: `scripts/backtest_portfolios.py --betting bonds-weekly-hedging-pressure-relegation-invvol`, one run, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed`). The store was a scratch folder with the IEF member's stored series (Yahoo's IEF, the CFTC legacy report for 10-year notes, FRED's `DTB3`) and football-data's match tables for SP1, I1, E1 and E2, staged on 2026-12-08. The run has 10,946 periods from 2000-08-12 to 2026-12-15, the same calendar as the old unit's record. It placed 106 bets and 310 trades, as the old book did. The benchmark is cash.

**Verdict label: rejected.** The thesis did not hold, by its second test.

| | Book (net) | Old book (minimum variance) | `ief-treasury-hedging-pressure` | `football-relegation-sensitive-games` | Bills (`DTB3`) |
| --- | --- | --- | --- | --- | --- |
| A year | +2.5% | +2.4% | +2.4% | +1.6% | +1.9% |
| Volatility | 2.2% | 2.9% | 4.0% | 2.2% | |
| Sharpe ratio over cash | +0.27 | +0.18 | +0.14 | −0.11 | |
| Max drawdown | −5.3% | −9.1% | | | 0% |
| Deflated Sharpe ratio | 0.914 | 0.817 | | | |

The Sharpe ratios are the record's values a period (+0.0132 for the book, +0.0070 for the IEF sleeve and −0.0056 for the football sleeve) times the square root of 416. The members' columns are their sleeves on the book's calendar, from the record's `members` series.

- **Against the best member.** The book's Sharpe ratio over cash, +0.27, is above the IEF sleeve's +0.14, so the first refutation did not happen. It is also above the old book's +0.18.
- **The deflated Sharpe ratio** is 0.914 against the level 0.95. This is the second refutation that the thesis named, so the thesis is refuted. StepM now rejects zero alpha at a family-wise error of 10%, which the old book did not.
- **The weights.** As expected, the football sleeve got the larger mean weight: 0.61, against 0.39 for the IEF sleeve (0.43 and 0.57 in the old book). The IEF sleeve carries 66% of the book's risk and about half of its return over the bills' path. The book holds less IEF than the old book did, at less volatility and about the same return a year. So my expectation that the Sharpe ratio would fall below the old book's was wrong.
- **Other checks.** The look-ahead oracle and the position check pass (mean gross exposure 9.7%). The excess over cash after costs and tax is above 0 (0.000014 a period). The football sleeve's own checks fail as in its record: its log and Brier scores are worse than the closing odds', and its closing line value is −6.9%. Its return per unit staked is −6.0%, against −8.3% for price-matched random bets.
- **After the source.** The spec has no `source`, because no source tests this combination. Each member's after-source check is in its own record.

## What it had to do without

- **The family's trial count.** The thesis said that the family's DSR counts both trials. A portfolio's spec has no `family` field (`units.py` refuses it), and the mixed-portfolio harness counts 1 trial. So the DSR of 0.914 counts this unit alone. With the old unit's trial counted too, the DSR would be lower again, so the verdict would not change. The family is named only in the description, as in `kalshi-weekly-favourites-invvol`.
- **Hindsight.** The window and the weighting were chosen after reading the old book's write-up. The gain over the old book is in part a fitted one.
- IEF starts in 2002, so for the first two seasons the IEF sleeve holds bills.
- The football tables were staged on 2026-12-08. The bets are all in May and June, so the later rows add no bets.

## Literature

Each source that the thesis cites already has a page in `docs/literature/` or an open issue: de Roon, Nijman and Veld (2000) #1630, Elaad, Kantor and Krumer (2018) #1499, and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/`. No new literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.0772 to 0.0067, and its one-sided p-value rises from 0.087 to 0.458. So the check "excess after costs and tax" now fails. The verdict is still "rejected". The returns in the record and in the text above stay before tax.
