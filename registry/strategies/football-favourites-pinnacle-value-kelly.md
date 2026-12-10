# Back the favourite at a price above Pinnacle's fair odds, staked by half Kelly

Draw `draw-1210034216`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-pinnacle-value`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## What failed before

`football-favourites-pinnacle-value` backed a favourite in I1, SP1 or G1 when its best soft price fell in Angelini and De Angelis's (2019) range for its league and was above Pinnacle's fair odds. Its closing line value was +2.4%, but its 1,152 bets returned -0.8% per unit staked, with a standard error of about 2.8%. Spain lost, and the deflated Sharpe ratio was 0.46.

Its successor in the family, `football-favourites-pinnacle-value-all-divisions`, has already addressed the small sample. It dropped the league ranges and bet in all twelve divisions: 8,284 bets returned +2.70% per unit staked (t +2.30), and the closing line value was +2.08%. It failed only one check, the deflated Sharpe ratio: 0.415 against 0.95, over 5 trials. Its write-up gives two causes:

- **Each bet has the same stake, whatever its edge.** Bets 1% or less above the fair odds (3,620 bets, 44%) returned +0.57%. Bets more than 6% above (345 bets) returned +17.55%. A flat stake gives the bets with almost no edge the same weight as the bets with a large edge. So the noise of the first group dilutes the return of the second.
- **The bankroll is in cash on 72% of the dates,** so the Sharpe ratio per match date is small.

A revision of the three-league unit alone would repeat the small sample that the successor fixed. So this revision keeps the successor's bets and changes only the stakes. Each bet's stake is the Kelly stake from Pinnacle's fair probability, at half its size, so a bet with a larger edge has a larger stake.

The pattern by edge was seen in the successor's result. So this trial is not independent of that result, and the family's deflated Sharpe ratio counts it as a sixth trial. The stake rule is not fitted to that pattern: it is the textbook stake for a known probability, with the usual half fraction, and its cap is the one that `dixon-coles-football` already uses.

## The claim

In the twelve registered divisions, a favourite whose best soft price is above Pinnacle's fair odds, staked in proportion to its Kelly stake, gives the bankroll a higher Sharpe ratio than the same bets at a flat stake. The return per unit staked is above 0. The deflated Sharpe ratio, over the family's trials, is above the harness's level of 0.95.

## The mechanism

Pinnacle takes large stakes from informed bettors at a low margin, and it moves its price when they bet. So its price, with the margin taken out, is a good estimate of the true probability. A soft bookmaker that serves recreational bettors moves its price more slowly, or shades its price on popular teams. When its price is above Pinnacle's fair odds, the bet has positive expected value, and that bookmaker loses to it.

If Pinnacle's probability p is right, a bet at decimal odds o has an expected return of p × o - 1 per unit staked. The Kelly stake, the fraction of the bankroll that maximises the bankroll's expected log growth, is (p × o - 1) / (o - 1). A bet with twice the edge gets about twice the stake. If the edge is real and its size is in proportion to p × o - 1, the stakes put more of the bankroll where the expected return is higher. Then the bankroll's mean return rises more than its variance, and its Sharpe ratio rises. Pinnacle's pre-closing price is not exact, so the full Kelly stake would be too large. Half of it is the usual hedge for an error in p (Thorp, 2006).

## The sources

- **Kelly (1956),** "A New Interpretation of Information Rate", *Bell System Technical Journal* 35(4), pp. 917–926: the stake that maximises the expected log growth of a bankroll. A method, not a backtest, so it gives no sample end.
- **Thorp (2006),** "The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market", in *Handbook of Asset and Liability Management*, vol. 1: fractional Kelly stakes as a hedge for an error in the estimated probability.
- **Joseph Buchdahl's articles on football-data.co.uk,** which use Pinnacle's margin-free odds as the fair price and test bets at other bookmakers' prices above it. The open issue #682 covers them. They state no sample end or publication date that this thesis can use, so the backtest has no `after the source` split.
- **football-data.co.uk** (`docs/literature/football-data.md`): Pinnacle's odds are in the files from 2012/13, and are "systematically out of date" from 23 July 2025.

## What the dependency graph says

The graph's edges join series of prices, rates and indicators. The football divisions are match files, not price series, so the graph has no edge into or out of them. This thesis uses no edge.

## The exact rule

- Tickers: the twelve divisions of `football-favourites-pinnacle-value-all-divisions` (E0, E1, E2, E3, D1, D2, I1, I2, SP1, SP2, F2, G1) from football-data.co.uk, on pre-closing odds.
- Bets: the same bets as `football-favourites-pinnacle-value-all-divisions`. Pinnacle's (`PS`) pre-closing home, draw and away odds, as probabilities scaled to sum to 1, give the fair probabilities p. The favourite is the outcome with the highest p. When it is the home or the away team, the bet is at its best price o among the individual bookmakers other than Pinnacle, when p × o > 1 + `min_edge`, with `min_edge: 0`. Draws are not bet. There is no bet without Pinnacle's prices, or from 23 July 2025.
- Stake: `kelly_fraction` × (p × o - 1) / (o - 1) of the bankroll, with `kelly_fraction: 0.5`, and at most 5% of the bankroll. With `unit_stake: 0.01`, that is the Kelly fraction divided by 0.01 units, at most 5 units.
- Forecast for the scoring checks: as in `football-favourites-pinnacle-value-all-divisions`.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: the same 8,284 bets, the same return per unit of the flat stake, and a higher bankroll Sharpe ratio than the flat stake's +0.47. A typical bet, 1.85% above its fair odds at a price near 2, gets a half-Kelly stake near 0.9% of the bankroll, about the flat stake. So the mean exposure should stay near the 1% gate floor. The bets far above the fair odds get stakes of 3 to 5%.

The claim is refuted if the bankroll Sharpe ratio is not above the flat stake's, if the stake-weighted return per unit staked is at or below 0, or if the deflated Sharpe ratio is below 0.95. A larger drawdown than the flat stake's 47.1% would not refute it on its own. It would show that the large-edge bets are less certain than Pinnacle's price says.
