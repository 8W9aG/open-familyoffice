# Treasuries under hedging pressure and last-day relegation bets, under shrunk minimum variance

Draw `draw-1214082759`: an explore draw for a weekly portfolio in the bonds market. The draw suggested two strategies, `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, and the weighting `shrunk_min_variance`. They are taken as drawn. This thesis is committed before any test.

## In brief

- **Claim:** IEF under hedging pressure and last-day relegation bets, under shrunk minimum variance, beat the better of the two alone.
- **Rule:** Hold `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, with Ledoit-Wolf shrunk minimum-variance weights over 252 dates, set again each week.
- **Result:** Sharpe +0.16 and +2.4% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 9%; rejected.

## The claim

The two drawn rules, held as sleeves of one bankroll with long-only minimum-variance weights on the Ledoit and Wolf (2004) constant-correlation shrunk covariance of each sleeve's last 252 dates of returns less the bill rate, set again each week, give a Sharpe ratio over cash above that of the best member alone on the same calendar.

## The members

Each member is run alone, with its own parameters, as it is registered. Its recorded result alone:

| Member | Market | Horizon | Recorded result | Verdict |
| --- | --- | --- | --- | --- |
| `ief-treasury-hedging-pressure` | bonds | weekly | Sharpe +0.14 against IEF's +0.19, 2002 to 2026 | rejected |
| `football-relegation-sensitive-games` | sports betting | weekly | bankroll Sharpe +0.73, below cash's own; −6.0% per unit staked, 106 bets, 2000 to 2026 | rejected |

- `ief-treasury-hedging-pressure` holds IEF in the weeks when the speculators' net share of 10-year note futures' open interest (CFTC legacy report) is above its 52-report mean, and bills otherwise. It holds IEF about half the time.
- `football-relegation-sensitive-games` bets 1% of its bankroll on a team that can still be relegated, in its last match, against an opponent with nothing at stake (SP1, I1, E1, E2). It bets on about 1.2% of match dates, all in May and June. Its idle bankroll earns the bill rate.

The book holds a betting strategy and a price strategy, so the harness runs it as a mixed portfolio of sleeves (`mixed_portfolios.evaluate_mixed`, #1709).

## The mechanism

- **Two premia that cannot be correlated.** The IEF sleeve earns, if anything, a premium that hedgers in Treasury futures pay to speculators (de Roon, Nijman and Veld 2000). The football sleeve earns, if anything, from teams that need a result more than their opponents do (Elaad, Kantor and Krumer 2018). One is a rate risk, the other a set of match results. Their returns have no common cause, so a mix of them has less variance than either alone.
- **The weighting.** The long-only minimum variance uses no mean estimate, which DeMiguel, Garlappi and Uppal (2009) find is better than a noisy one. It puts most weight on the sleeve with the lower variance. The football sleeve stakes 1% of its bankroll a few times a year, so its variance is much lower than IEF's. So the book will hold mostly the football sleeve while that sleeve has bets in the window, and IEF only when it does not. The harness gives weight 0 to a sleeve with no spread in the window.
- **Who loses.** Hedgers of Treasury books who pay to sell futures, and bettors who price the last-day motive too low. Both members' own records say these losers did not pay enough here.

## The sources

- de Roon, F., Nijman, T. and Veld, C. (2000), "Hedging Pressure Effects in Futures Markets", *Journal of Finance* 55(3). Published 2000; the member's thesis states no sample end. Issue #1630.
- Elaad, G., Kantor, J. and Krumer, A. (2018), on sensitive football games: sample end 2013, published 2018, from the member's spec. Issue #1499.
- Ledoit, O. and Wolf, M. (2004), `docs/literature/honey-shrunk-covariance.md`.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), `docs/literature/optimal-versus-naive-diversification.md`.

No source tests this combination, so the portfolio's spec has no `source`, and the whole span is in sample for the combination. Each member's own after-source check stays in its own record.

## What the dependency graph says

IEF has no research report in `docs/tickers/`, and the 2020 build's suggested edges (`registry/graphs/suggested-edges.json`, `all-2020-01-01`) have no edge onto IEF. `docs/tickers/SP1.md` covers the La Liga match table, not a price. The rule uses no edge.

## The exact rule

- Holdings: `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, each run by its own spec.
- Weighting: `shrunk_min_variance`, `window: 252` dates, the window of the registry's other weekly bond portfolio (`bonds-weekly-six-rules-invvol`), fixed before the test. A sleeve with no spread in the window gets weight 0.
- Horizon: weekly, the members' own. The weights are set again at the first date of each ISO week.
- The harness's defaults for the venue, the tax regime and the bill rate. The benchmark is cash.

## The result expected, and what refutes it

Expected: a book that holds mostly the football sleeve, since its variance is the lower, so the book's return is near the bill rate with a small loss from the bets. Its Sharpe ratio over cash will be near 0 or below it, and below the IEF sleeve's. Both members are rejected and the book adds no new signal, so I expect the book to be rejected.

Refuted if the book's Sharpe ratio over cash is not above the best member's on the same calendar, or if the deflated Sharpe ratio is below 0.95.

## The result

The test: `scripts/backtest_portfolios.py --betting bonds-weekly-hedging-pressure-relegation-minvar`, one run, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed`). The store was a scratch folder with the IEF member's stored series (Yahoo's IEF, the CFTC legacy report for 10-year notes, FRED's `DTB3`) and football-data's match tables for SP1, I1, E1 and E2. The run has 10,944 periods from 2000-08-12 to 2026-12-11: the union of the members' times, about 416 a year. Before IEF's first bar in 2002, the IEF sleeve is in bills. It placed 106 bets and 310 trades. The benchmark is cash.

**Verdict label: rejected.** The thesis did not hold, by its second test.

| | Book (net) | `ief-treasury-hedging-pressure` | `football-relegation-sensitive-games` | Bills (`DTB3`) |
| --- | --- | --- | --- | --- |
| A year | +2.4% | +2.4% | +1.6% | +1.9% |
| Volatility | 2.9% | 4.0% | 2.2% | |
| Sharpe ratio over cash | +0.18 | +0.14 | −0.11 | |
| Max drawdown | −9.1% | | | 0% |

The members' columns are their sleeves on the book's calendar, from the record's `members` series, with the Sharpe ratio a period times the square root of 416. The record gives a Sharpe ratio over cash a period of +0.0087 for the book, +0.0068 for the IEF sleeve and −0.0056 for the football sleeve.

- **Against the best member.** The book's Sharpe ratio over cash is above both members', so the first refutation did not happen. Its return a year is the IEF sleeve's, at 2.9% volatility in place of 4.0%.
- **The deflated Sharpe ratio** is 0.816 against the level 0.95, over 1 trial. This is the second refutation that the thesis named, so the thesis is refuted. StepM does not reject zero alpha.
- **The weights were not what I expected.** I expected the book to hold mostly the football sleeve. The mean weights are 0.43 on the football sleeve and 0.57 on the IEF sleeve. The IEF sleeve's excess over bills has no spread while it holds bills, so it gets weight 0 then, and the football sleeve gets the whole book. While the IEF sleeve holds IEF, the football sleeve's variance is lower and it gets most of the book. So the weighting acts in part as a clock, as in `bonds-hourly-events-credit-minvar`. The IEF sleeve carries 85% of the book's risk and 56% of its return.
- **Other checks.** The look-ahead oracle and the position check pass (mean gross exposure 13.9%). The excess over cash after costs and tax is above 0 (0.000012 a period). The football sleeve's own checks fail as in its record: its log and Brier scores are worse than the closing odds', and its closing line value is −6.9%. Its return per unit staked is −6.0%, against −8.3% for price-matched random bets.
- **After the source.** The spec has no `source`, because no source tests this combination. Each member's after-source check is in its own record.

## What it had to do without

- IEF starts in 2002, so the first two seasons of the football sleeve are held with the IEF sleeve in bills.
- The football sleeve bets on only about 1.2% of match dates, so most of its variance in a 252-date window comes from a few days each May. The covariance between the sleeves is estimated from very few joint moves.
- The members were taken as drawn, and their records were read before the thesis was written, so the book is not a blind test of them.

## Literature

Each source that the thesis cites already has a page in `docs/literature/` or an open issue: de Roon, Nijman and Veld (2000) #1630, Elaad, Kantor and Krumer (2018) #1499, and Ledoit and Wolf (2004) and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/`. No new literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.0508 to −0.0228, so the excess after costs and tax is now below 0. The check failed before too. The verdict is still "rejected". The returns in the record and in the text above stay before tax.
