# Football favourite–longshot calibration in England, fitted at Pinnacle and bet at the second-best price

Draw `draw-1217160852`: a revise draw for a quarterly strategy in the sports betting market, of `football-flb-calibration-pinnacle-england`. This thesis was written before any test. It is a new trial in that unit's family (`family: football-flb-calibration`).

## In brief

- **Claim:** The favourite–longshot curve of each English division, fitted at Pinnacle, finds sides whose second-best bookmaker price earns more than zero.
- **Rule:** Bet 1% on a home or away team at the second-best of 14 bookmakers' prices when the 95% lower edge of the Pinnacle curve is above 1 / that price.
- **Result:** Sharpe −0.30 and +0.6% a year, against bills' +2.0% a year, from 2014 to 2026, with a drawdown of 15%; rejected.

## What failed before

`football-flb-calibration-pinnacle-england` fitted the favourite–longshot curve of each English division on Pinnacle's margin-free probabilities, and bet only at Pinnacle's price. It placed no bets from 2014 to 2026, and it was rejected. Its write-up found the cause:

- **Pinnacle's margin is larger than the bias.** Pinnacle's median booksum was 1.030. The curve's centre came above 1 / Pinnacle's odds only once, by 0.12 points, and the lower edge never did.
- **The bets of the trial before it needed the best price.** `football-flb-calibration-margin-free-england` bet at the best price of up to 14 bookmakers and placed 1,438 bets. Most of its return came from best prices with a booksum below 1, which are likely stale quotes at one bookmaker.

So the curve may find a bias, but no price at Pinnacle pays for it, and the best price may be one bookmaker's stale quote. This trial keeps the fit at Pinnacle, the sharp price, and changes only the price of the bet. It bets at the second-best price among the individual bookmakers. A second bookmaker must offer that price too, so one bookmaker's stale or wrong quote can't make a bet by itself. That is a common filter for outliers. It doesn't use the booksum, which is hindsight from the earlier trial.

## The claim

The favourite–longshot curve of each English division, fitted on Pinnacle's margin-free probabilities, finds sides whose second-best bookmaker price earns more than zero per unit staked.

## The mechanism

Bookmakers set wider margins on longshots, to guard against bettors with inside information (Shin 1991, 1993). So when the margin is removed in proportion, a favourite's probability stays a little too low. Pinnacle sets a thin margin and moves with the market, so its margin-free probability is the best estimate of the chance that this registry has, and the curve corrects what bias is left in it. A soft bookmaker sets its prices from the market, but it can be slow to move, or it can price a favourite generously to attract customers. When two soft bookmakers both offer more than the corrected chance pays for, the bet earns money, and the losers are the bookmakers that priced the side too long. The second bookmaker's price is a check that the price is a real offer and not one bookmaker's error.

## The sources

- Angelini, G. and De Angelis, L. (2019). Efficiency of online football betting markets. *International Journal of Forecasting* 35(2), 712–721. Reviewed in `docs/literature/football-betting-efficiency.md`. Its data end in February 2017 (sample end 2017); it was published in 2019. It bets at the best price and did not find a profitable bias in England, so it is a reason to doubt this claim.
- Shin, H. S. (1991, 1993), reviewed in `docs/literature/shin-betting-odds.md`.
- football-data.co.uk's notes, reviewed in `docs/literature/football-data.md`: Pinnacle's pre-match odds are in the files from 2012/13, and they are "systematically out of date" from 23 July 2025.
- `football-flb-calibration-pinnacle-england` and `football-flb-calibration-margin-free-england` (this registry): the fit, the divisions and the cause of their failure.

## The dependency graph

There is no ticker report for `E0`, `E1`, `E2` or `E3` in `docs/tickers/`, and the rule uses no edge of the graph.

## The exact rule

- Tickers: `E0`, `E1`, `E2`, `E3` (`football-data`).
- Fit: the same as `football-flb-calibration-pinnacle-england`. Pinnacle's pre-match home, draw and away odds (`PSH`, `PSD`, `PSA`) give p = 1 / odds. The margin-free probability of a side is q = p / S, where S is the sum of p over the three outcomes. For each division on its own, the weighted least-squares regression of y − q on q, with weights q(1 − q), over the home and away outcomes of every completed earlier match of that division with all three of Pinnacle's prices. Draws are not in the fit. The standard errors are clustered by match.
- Refit: every 90 calendar days (`refit_days: 90`). A division bets only when its fit has at least 1,000 matches (`min_matches: 1000`).
- Price of the bet: for the home team and for the away team, the second-highest pre-match odds among the individual bookmakers that quote all three outcomes of the match: `B365`, `1XB`, `BS`, `BW`, `GB`, `IW`, `LB`, `PS`, `SB`, `SJ`, `SO`, `SY`, `VC`, `WH` (`football_favourites_best_price.BOOKS`). The market summaries (`Avg`, `Max`) and the Betfair exchange (`BF`, `BFE`) are left out. When two bookmakers offer the same highest odds, the second-best price is that price. A side with fewer than two such bookmakers has no bet.
- Bet: one unit, 1% of the bankroll, on the home or the away team at the second-best price, with the bookmaker that offers it, when q + α + βq − 1.96 · SE(α + βq) > 1 / the second-best odds (`z_score: 1.96`). Draws are not bet. No bet on a match played on or after 23 July 2025, when Pinnacle's odds in the files, and so q, become stale. A match from that day still gets a forecast.
- Forecast for the scoring checks: q + α + βq for the home and the away team, the draw takes the remainder, and the three are scaled to sum to 1.
- Benchmark: `cash` (`DTB3`).
- Parameters: `min_matches: 1000`, `refit_days: 90`, `z_score: 1.96`, `unit_stake: 0.01`. All are the earlier trials'. None is tuned. The second-best price is the one new choice, and it is fixed before the test.

## The result expected, and what refutes it

Expected: some bets, fewer than the 1,438 of `football-flb-calibration-margin-free-england`, mostly on favourites, and more of them before 2019, when the files list more bookmakers. A soft bookmaker's margin is wider than Pinnacle's, so the second-best price is often below Pinnacle's own. My prior is that the return per unit staked is near zero: Angelini and De Angelis (2019) found no profitable bias in England, and the earlier trial's return came from quotes that this rule removes.

Refuted if the return per unit staked is at or below zero, if the deflated Sharpe ratio is below 0.95, if StepM doesn't reject against `cash`, if the closing line value is negative, or if the return after 2017 is at or below zero. Too few bets to meet the 1% exposure gate also refutes it.

## The result

The test: `scripts/backtest.py football-flb-calibration-pinnacle-second-best --family`, on `E0`, `E1`, `E2` and `E3` (`football-data`). The unit forecast 22,936 matches with closing prices, from March 2014 to May 2026. The run also refreshed the records of the family's eight earlier trials, so each record counts nine trials.

**Verdict label: rejected.** It placed 99 bets, which lost 14.85% per unit staked. The bankroll earned +0.6% a year against bills' +2.0%, with a Sharpe ratio of −0.30 and a drawdown of 15.1%. The DSR is 0.000 over nine trials, and StepM doesn't reject.

| Measure | Value |
| --- | --- |
| Bets; return per unit staked | 99; −14.85% |
| Random bets at the same prices; the favourite, per unit staked | −7.33% (the rule's p = 0.70); −3.63% |
| Closing line value; share that beat the close | −1.84%; 42.4% |
| Bankroll, a year | +0.6% (bills +2.0%) |
| Sharpe; drawdown | −0.30; 15.1% |
| DSR (9 trials); StepM | 0.000; doesn't reject |
| Log score against closing | 1.0238 against 1.0205 (DM `z = +7.07`) |
| Brier score against closing | 0.6141 against 0.6119 (DM `z = +6.95`) |

The forecast is the same as `football-flb-calibration-pinnacle-england`'s, so its scores are the same. A replay of the rule outside the harness gave the same 99 bets, and showed where they came from:

- **Not favourites.** 73 bets were on the away team and 26 on the home team. The odds ran from 2.00 to 6.50, with a median of 3.0. 68 bets were in `E2` and 27 in `E3`; `E0` had one.
- **Soft prices above Pinnacle's.** Every bet's second-best price was above Pinnacle's own, by a median of 5.8%. The curves are near zero at these probabilities, so the bets came from soft bookmakers' prices that were longer than Pinnacle's, not from the curve. William Hill gave 44 of the prices, Bwin 18, Bet365 15 and BetVictor 13.
- **The bets stopped.** 80 bets came from 2014 to 2018, and 19 from 2019 to 2023. None came after 2023. The files list fewer bookmakers after 2019, as the earlier trials found.
- **After the source.** The 63 bets to the end of 2017 returned −7.3% per unit, and the 36 after it returned −28%. The harness's check gives a Sharpe ratio of +0.62 after 2017, but that is of the bankroll with its bills. Its mean excess over bills was below zero both before and after the source's sample end.

The thesis is refuted on every clause: the return per unit staked is below zero, the DSR is below 0.95, StepM doesn't reject, the CLV is negative, and the return after 2017 is below zero. When two soft bookmakers priced an outsider longer than Pinnacle did, the bet still lost, by twice as much as random bets at the same prices. But 99 bets are few. The standard error of the return per unit is about 14 points, so the loss doesn't show that the soft prices were wrong by much.

With nine trials, all rejected, the family's rule hasn't found a bias in English football that a price at two bookmakers pays for. The ninth trial also moves `football-flb-calibration-portugal` from "paper trade" to "rejected": with the same returns, its DSR over nine trials is 0.9495, just below 0.95. Its write-up and its paper have a dated note.

## What it did without

- **Pinnacle's prices before 2012/13.** The files have them only from August 2012, so the first fit came in March 2014.
- **Pinnacle's prices from 23 July 2025.** The files call them stale, so the rule bets nothing after that day.
- **Stakes and limits.** The second-best price is a check on stale quotes, but the files don't say whether a soft bookmaker would take the bet.
- **Exchange prices.** The files give Betfair's exchange prices only for 2024/25 and 2025/26, too few seasons to fit and test the rule. The `exchange-executable-odds` entry in `wanted` covers this.

## Literature issues opened

None. The thesis cites Angelini and De Angelis (2019), Shin (1991, 1993) and football-data.co.uk's notes, which `docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md` and `docs/literature/football-data.md` already review.
