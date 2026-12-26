# Currency trend held when carry agrees, at a fixed share for each pair

Draw `draw-1205012513`: a revise draw for a weekly FX strategy. It revises `fx-majors-tsmom-carry-agree`, and it is trial 4 in the `fx-majors-tsmom` family. The earlier units stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Trial 3's trend-and-carry rule trades less and beats bills when each held pair has a fixed share.
- **Rule:** Each week, hold a pair at 1/7 of the book long when its price is above its one-year average and its carry is positive, short when both are negative, else bills.
- **Result:** Sharpe -0.33 and +0.4% a year, against bills' +1.8% a year, from 2002 to 2026, with a drawdown of 23%; rejected.

## What failed in the family

- **`fx-majors-tsmom` (trial 1)** held all seven pairs every week, long or short by the sign of the 12-month return. Its net Sharpe ratio was −0.08, and costs took 60% of its Sharpe ratio before costs.
- **`fx-majors-tsmom-confirmed` (trial 2)** held a pair only when its 12-month and 3-month returns agreed. Its turnover was 5.8% a rebalance against 2.7%, and its net Sharpe ratio was −0.45.
- **`fx-majors-tsmom-carry-agree` (trial 3)** held a pair only when its trend (the price against its 252-bar mean) and its carry had the same sign. Its turnover was 5.4% a rebalance, costs took 167% of its Sharpe ratio before costs, and its net Sharpe ratio was −0.34.

Trial 3's write-up found the fault. Each gate gave equal weights to the pairs that it held, so the shares were 1 / (the number held). When one pair entered or left the set, the share of every other held pair changed, and each of those changes was a trade. So the gates added turnover instead of removing it. That write-up proposed this trial: keep each held pair at a fixed share, so that a pair entering or leaving the set doesn't move the others.

## The claim

Trial 3's rule, with each held pair at a fixed 1/7 of the book and the rest in bills, trades less than trial 3 and earns a positive mean return over bills after costs.

## The mechanism

The signal is trial 3's signal, from Bhansali, Davis, Dorsten and Rennison (2015): trend in a currency earns more when its carry points the same way. Trial 3 had a positive Sharpe ratio before costs, and costs took all of it and more. The change here is only to the sizing. With a fixed share, a pair's position changes only when its own gate changes, or when its price moves its weight away from 1/7. The other pairs' entries and exits don't trade it. So the turnover is about the turnover of the gates themselves, which is less than trial 3's.

A fixed share also holds less: when four pairs are held, the book is 4/7 long or short and 3/7 in bills. So the exposure falls when few pairs agree. Trial 3 scaled those few pairs up to the full book. Weeks when few pairs agree are weeks with a weaker signal, so holding less in them should not cost much return.

Who loses: as in trial 3, the holders of a trend against its carry, or of a carry against its trend.

## The sources

- **Main source:** Bhansali, Davis, Dorsten and Rennison (2015), "Carry and Trend in Lots of Places", *Journal of Portfolio Management*, Summer 2015. As trial 3 recorded, the paper says its sample runs "from 1960 to 2014" and that it "will appear in the Summer 2015 issue". So the sample end is 2014 and the publication is 2015.
- Trial 3's write-up (`registry/strategies/fx-majors-tsmom-carry-agree.md`), for the fault in the sizing.

The paper's own results are not evidence here. Only the harness's result is.

## The exact rule

- **Tickers:** EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD and USDCHF, as in trials 1 to 3.
- **Horizon:** weekly.
- **Score:** the price less its mean over the last 252 bars (`window: 252`). The sign of the score is the trend.
- **Gate:** hold the pair only when the score is above 0 and `carry` is above 0, or the score is below 0 and `carry` is below 0, as in trial 3.
- **Sizing:** `side: sign`, equal weights, and `cap: 0.142857` (1/7). Equal weights give each held pair 1 / (the number held), which is never below 1/7. So the cap sets each held pair's share to 1/7, and the rest stays in bills.
- **Benchmark:** `cash` (the three-month bill rate), as in trials 2 and 3.
- **Family:** `fx-majors-tsmom`. Source dates: sample end 2014, published 2015.

## The result expected, and what refutes it

Expected: turnover a rebalance below trial 3's 5.4%, and costs' share of the Sharpe ratio below trial 3's 167%. The mean gross exposure is below trial 3's 88%. A net Sharpe ratio above trial 3's −0.34, and a positive mean excess over bills after costs.

Refuted if the mean excess return over cash after costs is at or below 0, or the deflated Sharpe ratio over the four family trials is below 0.95. It is also refuted if the excess after the source's 2014 sample end is at or below 0. The mechanism is refuted if the turnover a rebalance isn't below trial 3's.

## The result

The test: `scripts/backtest.py fx-majors-tsmom-carry-agree-fixed`, on Yahoo's daily FX closes, weekly, from 2002-06-18 to 2026-12-04 (6,367 periods), the same span as trial 3. Each held pair earns or pays its carry (#1081), idle cash earns the three-month bill rate (`DTB3`), and fills pay each pair's spread and the `ibkr-fx` commission (#1189). Tax isn't applied, because the rules here don't cover shorts. `--family` reran trials 1 to 3, so all four records count 4 trials. No verdict changed.

**Verdict label: rejected.** The deflated Sharpe ratio is **0.011** against the level 0.95, over 4 family trials. StepM doesn't reject a zero alpha. The mean excess over cash after costs is **−0.000048** a period. The look-ahead oracle, position and crisis-window checks passed. The warnings: trading speed (costs take **69%** of the Sharpe ratio before costs, #391), tax on shorts, unregulated venues (#231), the default borrow fee (#554), a lower tail exponent of 2.37 ± 0.13 (#455), the competitor (cash, #961), bad ticks (#439, #441), and the source's sample end (below).

The table gives each record as rerun with 4 trials.

| Metric | `fx-majors-tsmom-carry-agree-fixed` (trial 4) | `fx-majors-tsmom-carry-agree` (trial 3) | `fx-majors-tsmom` (trial 1) | `fx-majors-tsmom-confirmed` (trial 2) |
| --- | --- | --- | --- | --- |
| Span | 2002-06-18 to 2026-12-04 | 2002-06-18 to 2026-12-04 | 1997-11-11 to 2026-12-04 | 1997-11-11 to 2026-12-04 |
| A year, net | +0.4% | −1.4% | +1.2% | −0.7% |
| Volatility | 3.8% | 8.4% | | |
| Sharpe ratio, net | −0.33 | −0.34 | −0.08 | −0.45 |
| Max drawdown | −22.9% | −52.4% | −40.3% | −56.6% |
| Turnover, a rebalance | 1.6% | 5.4% | 2.8% | 5.8% |
| Mean gross exposure | 44.7% | 88.1% | 100.0% | 70.4% |
| Costs, a share of capital | 29.3% | 66.4% | 66.4% | 97.9% |
| Costs' share of the Sharpe ratio | 69% | 153% | 51% | 122% |
| DSR (over 4 trials) | 0.011 | 0.008 | 0.092 | 0.000 |
| Sharpe before the source's date | +0.28 (to 2014-12-31) | +0.07 (to 2014-12-31) | +0.44 (to 2009-12-31) | +0.53 (to 2009-12-31) |
| Sharpe after the source's date | −0.03 | −0.35 | −0.14 | −0.57 |

**The mechanism held, and the thesis did not.** The fixed share did what trial 3's write-up said it would:

- The turnover a rebalance fell from 5.4% to 1.6%, under trial 1's 2.8%. So most of trial 3's turnover came from equal weights rescaling the other pairs, not from the gates.
- Costs' share of the Sharpe ratio before costs fell from 153% to 69%, and costs over the span fell from 66% to 29% of capital.
- The mean gross exposure fell from 88% to 45%, and the drawdown fell from 52% to 23%.

But the claim's return test failed. The unit earned +0.4% a year against bills' +1.8% a year, so its mean excess over cash after costs is below 0. The net Sharpe ratio, −0.33, is almost the same as trial 3's −0.34, because the volatility fell with the exposure. The DSR is far under the level. After the source's 2014 sample end the Sharpe ratio is −0.03, and the mean excess over cash is below 0 both before and after that date. So all three refutations of the claim apply.

Lower costs didn't make the unit profitable, because the signal earned too little before costs. With 45% of the book in pairs and the rest in bills, the bills alone gave about +1.0% a year, so the pairs lost about 0.6% a year of the book after costs. In this family, the trend-and-carry agreement of Bhansali, Davis, Dorsten and Rennison (2015) does not earn its carry and spread costs on seven spot dollar pairs from 2002, at a full or a part book.

Four trials of this family are now rejected. A fifth trial with the same 12-month trend signal on these seven pairs would add a trial to the DSR with little to gain. A better next step is a different signal or more markets: for example, the futures roll yield as carry (see below), or the paper's other asset classes.

## What it did without

- **Futures roll yield as carry.** As in trial 3, `carry` is the gap between OECD three-month interbank rates (#1415), which is monthly and revised, not the roll yield between the first two futures.
- **The paper's markets and span.** The paper tests five currencies' futures from 1972. Here there are seven spot dollar pairs from 2002.
- **Volatility scaling.** Each held pair has 1/7 of the book whatever its volatility, so a volatile pair such as AUDUSD carries more risk than USDCAD. The paper scales each position by its volatility. Inverse-volatility weights would bring back the rescaling of the other pairs that this trial removed, unless each pair's share were fixed by its own volatility. The grammar has no such sizing today.
- **Tax on shorts.** The tax rules don't cover short positions.

## Literature issues opened

None. The main source already has its review issue (#1523), and this trial cites no new source.
