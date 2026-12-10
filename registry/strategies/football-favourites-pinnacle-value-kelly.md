# Back the favourite at a price above Pinnacle's fair odds, staked by half Kelly

Draw `draw-1210034216`: a revise draw for a daily strategy in the sports betting market, of `football-favourites-pinnacle-value`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-favourites-best-price`).

## In brief

- **Claim:** Staking each Pinnacle-value favourite by half Kelly lifts the bankroll's Sharpe ratio above a flat stake's.
- **Rule:** Back the favourite in twelve divisions above Pinnacle's fair odds, staking half Kelly, at most 5% of the bankroll.
- **Result:** Sharpe +0.84 and +19.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 43%; rejected.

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

## The result

Rejected, on one check: the deflated Sharpe ratio. The test was `uv run python scripts/backtest.py football-favourites-pinnacle-value-kelly --family`, run on 2000-08-11 to 2026-05-31, 6,312 match dates. The rule placed the same 8,284 bets as `football-favourites-pinnacle-value-all-divisions`, from 2012 to May 2025. Only the stakes differ. The rerun of the family changed no earlier verdict. All six trials are rejected.

| Measure | Value | Reference |
| --- | --- | --- |
| Return per unit staked, by stake | +6.69% (t +4.21) | The flat stake on the same bets: +2.70% (t +2.30). Random bets at the same prices: -7.16% (p 0.001) |
| Mean stake | 0.88 units, 0.88% of the bankroll | 89 bets at the cap of 5% |
| Mean closing line value | +2.08% | 63.5% of 8,281 bets beat the closing line, as with the flat stake |
| Bankroll return, a year | +19.9% | The flat stake: +9.2%. Bills: +1.9% |
| Bankroll Sharpe ratio | +0.84 | The flat stake: +0.47 |
| Max drawdown | -42.7% | The flat stake: -47.1% |
| Mean gross exposure | 1.15% | Gate floor: 1%. Time in market: 28.2% |
| Deflated Sharpe ratio | 0.822 | Level 0.95, over 6 trials. **Failed**. The flat stake's: 0.415 over 5 trials, 0.156 over 6 |
| StepM, at a family-wise error of 10% | rejects 0 | Passed |
| Log score and Brier score | 1.0128 and 0.6068 | Pinnacle's closing price: 1.0095 and 0.6047. Failed, as expected for a pre-closing forecast |

A replay of the rule on the same matches gives the same 8,284 bets and the same +6.69%. The return per unit staked, weighted by stake, with the t-statistic of the mean stake-weighted return, against the flat stake's return on the same bets:

| Split | Bets | Share of the stakes | Mean stake, units | By stake | Flat |
| --- | --- | --- | --- | --- | --- |
| Above fair odds by 1% or less | 3,620 | 12.5% | 0.25 | +2.47% (t +1.37) | +0.57% |
| By 1% to 3% | 3,182 | 41.2% | 0.94 | +4.00% (t +2.23) | +3.24% |
| By 3% to 6% | 1,137 | 30.4% | 1.94 | +4.49% (t +1.47) | +3.47% |
| By more than 6% | 345 | 16.0% | 3.36 | +21.08% (t +3.31) | +17.55% |
| At the cap of 5 units | 89 | 6.1% | 5.00 | +40.35% (t +4.51) | +40.35% |
| To 2017 | 6,418 | 75.2% | 0.85 | +5.74% (t +3.38) | +2.23% |
| After 2017 | 1,866 | 24.8% | 0.96 | +9.55% (t +2.51) | +4.32% |

By division, 11 of the 12 return more than 0 by stake. Only E3 loses, -1.11% (1,056 bets, t -0.24). SP1, which lost in every earlier trial of the family, returns +0.31%. By bookmaker, Interwetten (IW) takes 56.9% of the stakes, against 38% of the bets, and returns +7.19% (t +3.31). Every other bookmaker but Sporting (SJ, 1.3% of the stakes, -4.46%) returns more than 0 by stake.

- **The stakes did what the thesis said.** On the same bets, the Kelly stakes double the bankroll's Sharpe ratio, from +0.47 to +0.84, and the return per unit staked, from +2.70% to +6.69%. The drawdown is smaller. Within each band of edge, the return by stake is above the flat return. So the larger stakes went to the better bets inside each band too, not only across the bands.
- **It still fails the deflated Sharpe ratio,** at 0.822 against 0.95. The Sharpe ratio per match date, +0.059, is small, because the rule holds cash on 72% of the dates. The family's six trials also raise the bar. The DSR of the flat stake fell from 0.415 to 0.156 when this trial joined the family.
- **The result leans on few bets.** The 89 bets at the cap take 6.1% of the stakes and return +40.35%. The 345 bets more than 6% above the fair odds take 16% of the stakes. A price that far above Pinnacle's is often a stale quote. A soft bookmaker may void such a bet, or not take the full stake. The test assumes that it takes every bet at its price.
- **The pattern by edge was seen first in the flat-stake trial,** so this test is not independent of it. The stake rule was not fitted to it: half Kelly and the 5% cap were set before the test, and the DSR counts this as a sixth trial.
- **Few bets after 2017,** as with the flat stake: the files hold fewer soft bookmakers' prices in later seasons. The return after 2017 is not lower than before.
- **No `after the source` check.** No source date is known, so the backtest has no split.

Refuted on its own terms, by the deflated Sharpe ratio only. The Sharpe ratio is above the flat stake's, and the return per unit staked is above 0, as the thesis expected.

## What it did without

- **Stake limits and voided bets.** The test assumes that each soft bookmaker takes each bet at its quoted price, at up to 5% of the bankroll. Soft bookmakers limit or close the accounts of bettors who beat the closing line, and Interwetten takes 57% of the stakes. The Betfair exchange's prices, under `wanted`, would test the rule at prices that do not limit winners.
- **Fewer bookmakers.** The best price comes from football-data's 7 to 9 individual bookmakers, not the 30 to 40 in the market.
- **No Pinnacle after 22 July 2025.** The 2025/26 season has no bets.
- **Pinnacle's pre-closing price as the fair probability.** The Kelly stake trusts that price. A bet placed on Friday or Tuesday cannot use the sharper closing price.
- **No source dates.** Kelly (1956) and Thorp (2006) are methods, and Buchdahl's articles give no sample end, so the backtest has no out-of-sample split.

## Literature issues

None opened. Kelly's stake and its fractional form are covered by `docs/literature/kelly-criterion.md` (MacLean, Thorp and Ziemba, 2010), the error in the estimated probability by `docs/literature/kelly-parameter-uncertainty.md` (Baker and McHale, 2013), and Thorp's practice by `docs/literature/thorp-man-for-all-markets.md`. Buchdahl's articles are covered by the open issue #682.
