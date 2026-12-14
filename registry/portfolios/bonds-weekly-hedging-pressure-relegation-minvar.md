# Treasuries under hedging pressure and last-day relegation bets, under shrunk minimum variance

Draw `draw-1214082759`: an explore draw for a weekly portfolio in the bonds market. The draw suggested two strategies, `ief-treasury-hedging-pressure` and `football-relegation-sensitive-games`, and the weighting `shrunk_min_variance`. They are taken as drawn. This thesis is committed before any test.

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
