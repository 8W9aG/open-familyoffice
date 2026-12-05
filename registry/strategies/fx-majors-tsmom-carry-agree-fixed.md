# Currency trend held when carry agrees, at a fixed share for each pair

Draw `draw-1205012513`: a revise draw for a weekly FX strategy. It revises `fx-majors-tsmom-carry-agree`, and it is trial 4 in the `fx-majors-tsmom` family. The earlier units stay published unchanged. This thesis is committed before any test.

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
