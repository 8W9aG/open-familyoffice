# Back the best price when it beats the bookmakers' consensus

Draw `draw-1202145747`: an explore draw for a daily strategy in the sports betting market. This thesis was written before any test.

## In brief

- **Claim:** The average of many bookmakers' odds is a well-calibrated forecast, so a price far above it returns more than its cost.
- **Rule:** Bet one unit on an outcome when the best odds are above 1 over the consensus probability, less a margin of 0.05.
- **Result:** Sharpe -0.06 and +1.0% a year, against bills' +1.7% a year, from 2005 to 2026, with a drawdown of 28%; rejected.

## The claim

The average of many bookmakers' odds is a well-calibrated forecast of a football match. So when one bookmaker's price on an outcome is far above what that forecast justifies, backing it at that price has a positive expected return. For each match in the four English divisions (E0 to E3), take the consensus probability of each outcome as 1 over the average pre-match odds, less a margin α = 0.05. Bet one fixed unit on an outcome when the best available odds are above 1 over that adjusted probability. The return per unit staked is above 0, after the price paid, while the `dixon-coles-football` model and random bets lose.

## The mechanism

No forecasting model is needed: the bookmakers' own prices hold the forecast. Their average is close to the true probability, with a small bias that the margin α absorbs. A single bookmaker that is slow to move, or that sets a promotional price, offers odds above the consensus. The ones who lose are those slow bookmakers. The risk to the claim is that the best price is the outlier because it is right, not slow, and that bookmakers limit the accounts of anyone who wins this way.

## The sources

- Kaunitz, Zhong and Kreiner (2017), "Beating the bookies with their own numbers - and how the online sports betting market is rigged", arXiv:1710.02824. Read from the arXiv PDF. Its rule: the consensus probability is `pcons = 1/mean(Ω)`, the mean over bookmakers of the odds on an outcome, and a bet is placed when the odds `ω > 1/(pcons − α)`, with `α = 0.05`. On closing odds of 479,440 games in 818 leagues from 2005 to 2015, "our betting strategy reached an accuracy of 44.4% and yielded a 3.5% return over the analysis period". With real money, they made "a profit of $2,086 in 672 bets, equivalent to a return of 6.2%", and then "bookmakers started to severely limit our accounts".
- `dixon-coles-football`, rejected: a score-based model that lost 7.74% per unit staked, against 6.74% for random bets and 5.21% for backing the favourite. The comparison here uses the same divisions and match replay.
- `docs/literature/football-betting-efficiency.md`, `docs/literature/shin-betting-odds.md`: earlier reviews of the betting market and its margins.

## The exact rule

- Tickers: E0, E1, E2 and E3 from football-data.co.uk, on its pre-closing odds, taken on Friday afternoon for a weekend match.
- Odds: the `Avg` and `Max` columns, the mean and the best price across the bookmakers the site follows. The parser reads these names only from 2019/20; earlier files call them `BbAv` and `BbMx`, which it does not read. So the test covers 2019/20 on, all after the paper's sample.
- Consensus: for each outcome, `pcons = 1 / Avg`, less `α = 0.05`.
- Bet: one unit, 1% of the bankroll, on each outcome with `Max > 1 / (pcons − α)`, at the `Max` price.
- The forecast for the scoring checks is the consensus probabilities, `1 / Avg`, scaled to sum to 1.
- Benchmark: cash, as for `dixon-coles-football`.

## The result expected, and what refutes it

Expected: a return per unit staked above 0, and above the random-bet and favourite benchmarks, with a positive closing line value.

Refuted if the return per unit staked is at or below 0, or the deflated Sharpe ratio is below the harness's level. Even if it is confirmed, the `Max` price is the best of many bookmakers, some of whom limit winning accounts, so a live trader may not get it.

## The result

Rejected, on too few bets to judge the claim. Run on 2019-08-02 to 2026-05-24, 1,371 match dates. Of 66,908 English matches in the store, 13,982 have the `Avg` and `Max` odds the rule needs, all from 2019/20 on (#1443).

| Measure | Value | Reference |
| --- | --- | --- |
| Bets | 35 | — |
| Return per unit staked | +32.2% | Random bets: -6.5%; the favourite: -3.4% |
| Bets won | 22 of 35 | — |
| Mean closing line value | +10.6% | 97.1% of bets beat the closing line |
| Bankroll Sharpe ratio | +1.31 | Cash: +4.00 |
| Log loss of the consensus forecast | 1.0224 | Shin closing odds: 1.0192 |

- The deflated Sharpe ratio is 1.00, StepM rejects zero alpha, and the excess over cash is above 0. It is rejected on position: 35 bets of 1% of the bankroll over 7 seasons is a mean exposure of 0.03%, so its returns are almost all the bill rate.
- **35 bets can't carry the claim.** With odds near 2, one unit bet has a standard deviation near 1 unit, so the standard error of the return over 35 bets is about 17 points. +32% is under 2 standard errors from 0.
- **14 of the 35 bets are in nine days, 2026-04-14 to 2026-04-22.** For 13 of those, the best closing price equals the best Friday price exactly, while the mean odds moved. That looks like one bookmaker's price that did not move, or a boosted offer, not a spread of slow prices over the seasons. Which bookmaker set each `Max` is not in the data.
- The closing line value compares the price taken with the closing odds. The rule takes the best price of many bookmakers, so most of its bets beat a closing consensus partly by construction.
- The consensus forecast scores worse than Shin's closing odds on log and Brier loss: the pre-closing average misses what the market learns by kickoff. The rule doesn't need it to beat closing odds; it is reported for the checks.
- No bet falls in the paper's 2005–2015 sample, so all of this is out of sample.

Not confirmed, not refuted. The return is positive, as the paper found, but on 35 bets, with 14 of them in nine days. A test on the 2005–2019 seasons, once the parser reads their `BbAv` and `BbMx` odds (#1443), would have many more bets. Whether a live account could get the `Max` price is a separate question that the data can't answer: the paper's authors had their accounts limited.

**2026-12-06 (#1443):** Rerun after `open_familyoffice/data/markets/football.py` mapped Betbrain's `BbAv`/`BbMx` columns (2005/06–2018/19) to `Avg`/`Max` pre-closing odds and the match files were re-pulled. Coverage in `E0`–`E3` grew from 13,982 to 42,484 matches (`2005-08-06` to `2026-05-24`, 3,859 match dates), placing **598 bets**. The claim is now refuted: return per unit staked falls to **−1.60%** (random-bet null −7.55%, favourite −5.02%), bankroll return is +23.1% (+1.0%/yr) vs bills' +43.4% (+1.7%/yr), Sharpe −0.06, max drawdown −28.3%, DSR 0.385, StepM fails, excess −0.000025/period, mean gross exposure 0.15%, and mean CLV +9.16% across 64 bets with closing odds (92.2% beat closing line). Inside Kaunitz, Zhong and Kreiner's own sample (to `2015-12-31`, 1,849 periods), net Sharpe is −0.10 (mean excess −0.012%/period); after it (2,010 periods), Sharpe is +1.15 (mean excess +0.007%/period). Verdict remains `rejected`.
