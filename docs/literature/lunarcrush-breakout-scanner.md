# LunarCrush Light-plan Altcoin Breakout Scanner

**Citation.** The GitHub user willjjonesjr-coder, "LunarCrush Light-plan Altcoin Breakout Scanner", [github.com/willjjonesjr-coder/lunarcrush-breakout-radar](https://github.com/willjjonesjr-coder/lunarcrush-breakout-radar), read at the state of 2026-12-30. The page shows no licence, and gives no other name. It is a hobby project, with no venue and no peer review.

**Status.** **Not applicable.** The published files show no gain over the project's own baseline, and they don't state their units, coins or dates. The page is kept because it is one of two public tests of LunarCrush's data.

**Read.** Read on 2026-12-30. A web-fetch subagent read the README, quoted parts of it and summarised the rest. `reports/backtest.csv` and `reports/backtest_tech_summary.csv` were downloaded and read in full. **Not seen:** the code, and the detail for each signal, which the project keeps for 30 days only.

## Summary

**Claim.** The scanner ranks small coins each day by social and price data, to find those about to rise. The README claims little: "The output is a ranking, not an automatic trade signal."

**Method.** A backtest reads saved daily data. It asks if a signal is followed by a rise of 10%, 20% or 50%. It tries three rules, five thresholds and three horizons (7, 14 and 30 days), which makes 45 combinations.

**Findings, as the source reports them.**

| File | Row | Signals | Hit rate | Median return |
| --- | --- | --- | --- | --- |
| `backtest.csv` | Best of 45: baseline rule, threshold 30, 7 days | 125,122 | 0.387 | not given |
| `backtest.csv` | Worst of 45: strict rule, threshold 35, 30 days | 80,939 | 0.354 | not given |
| `backtest_tech_summary.csv` | `A_baseline` | 4,645,137 | 0.371 | -0.043 |
| `backtest_tech_summary.csv` | `B_proximity_5pct` | 666,251 | 0.295 | -0.051 |
| `backtest_tech_summary.csv` | `F_anti_extension` | 4,403,341 | 0.374 | -0.041 |

Three more conditions in the second file have no signals at all.

## Where the claims go beyond the evidence

**No rule beats the baseline.** The best hit rate of the 45 belongs to the baseline rule. In the second file, one condition is worse than the baseline, and the other differs by 0.003. The README doesn't discuss this.

**The numbers can't be checked.** The files don't define the hit rate, or give the unit of the returns. The mean returns are as high as 86,943, which can't be a normal percentage. The coins and the dates aren't listed.

**Revised history and today's coins.** The README says so itself: "It uses currently selected coins and revised historical data, so selection and survivorship bias remain." Both faults make a backtest look better.

**No costs, and signals that overlap.** The README states this too. Millions of overlapping signals are far fewer independent events.

**Credit.** The README names nearly all of these limits, and it doesn't claim a profit.

## Use in this repo

**A second account of revised history.** With `lunarcrush-social-spikes.md`, two users of the API say that past values change. That supports the plan of #3711 to score only stored values.

**Nothing to build.** The rules mix price and social data with unstated weights, and the results show no gain. No issue is opened.

**Counting trials.** The 45 combinations would be 45 trials here (#7). The best of 45 is the baseline.
