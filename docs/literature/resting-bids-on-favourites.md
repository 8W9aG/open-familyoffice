# Resting Bids on Favourites a Week Before the End

**Citation.** Diego Domenig (independent researcher). "Resting Bids on Favourites a Week Before the End: A Simulated Edge in Kalshi Event Contracts". Working paper, December 2026, 9 pages ([page](https://www.diegodomenig.com/papers/resting-bids-on-favourites/), [PDF](https://www.diegodomenig.com/papers/resting-bids-on-favourites.pdf)). The longer report is "Price Level or Maker Role? Horizon, Mispricing and Who Earns in Event Contracts". It is in `papers/makers-horizon/` of [diegomdomenig/PredictionMarkets](https://github.com/diegomdomenig/PredictionMarkets), with the code and the result tables. The raw data are not released.

It has no venue and no peer review. It says that Anthropic's Claude assisted with the data collection, the analysis and the drafting.

**Status.** **Planned.** #3649 adds the paper's measure of adverse selection to our contract replay. #3650 dates Kalshi's maker fee. #3651 tests the rule on markets that end in 2027.

**Read.** Read on 19 December 2026 by a model (Claude). I read the 9 pages in full, from the PDF's text layer. At commit `61b39e3`, I also read the simulation's code, its tables, the analysis plan, the list of deviations and the notes. I read most of the referee report. I read only parts of the longer report and of the first report of 13 December. I did not see the figures as images, and I did not run the code.

## Summary

**Claim.** A week before a Kalshi market's scheduled end, a bid on the favourite returned +7.6% per dollar filled, in simulation. The author calls it a candidate edge, not proven alpha.

**Method.**

- **The data.** 7,914 settled markets in 2,462 events and twelve categories, with scheduled ends from January 2024 to December 2026. Sports game lines are left out. The simulation uses the 3,735 markets with downloaded trades.
- **The clock.** The scheduled end is Kalshi's `expected_expiration_time`, less the series' usual gap between close and expiry. The recorded close leaks the result.
- **The side.** The favourite is the side whose mid is at least 50c. It was the no side in 64% of the orders.
- **The bid.** One cent above the best bid if that is below the ask, or else the best bid. The quote is at most 2 hours old. An order that could have filled at once is dropped.
- **The life.** One contract, for half the horizon and at most 7 days. At one week that is 3.5 days. A fill is held to settlement.
- **The fill.** The optimistic rule needs a later trade at the bid or lower. The pessimistic rule needs a trade strictly through the bid.
- **The fee.** 0.0175·p(1 − p) where the series charged makers at that time, which is 50 of the 400 orders. It is not rounded up.
- **The intervals.** A bootstrap over events, with 500 draws.

**Findings, as the source reports them.** Returns are per dollar filled, after fees. The brackets are 95% intervals.

| Setting | Result |
| --- | --- |
| Favourite, 1 week, optimistic fill: 400 orders, 261 events, 75% filled | +7.6% [+3.8, +11.2] |
| The same, pessimistic fill: 60% filled | +7.8% [+3.2, +12.5] |
| The same, orders placed in 2024–25 | +4.4% [−1.0, +9.4] |
| The same, orders placed in 2026 | +11.9% [+6.2, +16.9] |
| Favourite, 1 day, 1 month and 3 months | +3.3%, +3.6% and +1.7%, each interval with zero in it |
| Longshot, 1 week | −35.3% [−57.0, −15.0] |
| One-week favourites that did not fill, had they filled | +21.1% |
| All one-week favourites, had they all filled | +10.9% |
| One-week bids at 70c to 85c | +18.6% [+11.0, +24.9] |
| One-week bids at 85c to 95c | +4.2% [−1.4, +8.4] |
| Bids at 95c or more, all horizons: 1 loss in 315 fills | +2.6% [+1.9, +3.0] |
| One-week fills, weighted by the volume through the bid, at most 1,000 contracts each | +3.4% |
| Economics, one week: 69 fills in 45 events | +4.1%, no interval given |

The author gives two reasons. Prices a week out are compressed toward 50%, with a calibration slope of 1.22 [1.09, 1.39]. A bid also avoids the spread and the taker's fee. Takers who buy the favourite at the ask lose at each horizon, by 0.5% to 4.3%.

## Where the claims go beyond the evidence

**The result passed its plan only after the method changed.** The paper says that its plan came after the data. It does not say that the first analysis failed the plan. The repository shows three versions, dated 13 and 14 December 2026:

| Version | One week, pooled | 2024–25 | Cells that pass the plan |
| --- | --- | --- | --- |
| The first report | +6.0% [+1.5, +9.6] | −1.4% | No favourite cell from 1 week to 3 months |
| The paper's first draft | +4.8% | +1.6% | 3 of 8 |
| The paper | +7.6% [+3.8, +11.2] | +4.4% | 2 of 8 |

The changes are sound in themselves. They include a fresher quote, a period split that doesn't leak and the fees of the time. A referee report asked for most of them. But they came after the results were known, and together they moved 2024–25 from a loss to a gain.

**The gain of 2026 is not a test.** The author had examined the 2026 markets first, and says so.

**The best of eight cells is the smaller problem.** I worked out a deflated score from the published intervals, with `metrics.expected_max`. It treats each cell's return over its standard error as that trial's Sharpe ratio. It assumes normal errors. It is not the harness's DSR, which needs the returns themselves.

| Trials counted | Spread of the trials' scores | Score, pooled | Score, 2024–25 alone |
| --- | --- | --- | --- |
| 1 | – | above 0.999 | 0.951 |
| 8 cells | 1, as with no skill | 0.995 | 0.579 |
| 8 cells | 4.5, as observed | 0.824 | – |
| 24, the cells in three versions | 1, as with no skill | 0.980 | 0.374 |
| 24 | 4.5, as observed | 0.431 | – |

Against our level of 0.95, the pooled result passes when the trials' spread is 1. It fails when the spread is the observed one. The large loss on longshots widens that spread, so the truth may lie between. The 2024–25 orders fail as soon as more than one trial counts.

**The filled bids are small.** A median of 403 contracts traded through a filled bid, about $292. The return falls as the fills grow. The text says that the caps lower it "from +7.6% to +8.1%, +6.9% and +3.4%", but the first of those is a rise.

**Most of the profit is far from our markets.** Mentions and entertainment give 46% of it. Economics gives 12%, and its return of +4.1% is only in the repository's `extras.json`.

**Bids at 95c or more show how little one sample says.** The first report had no loss in 548 orders. The paper's first draft had 2 in 495 fills, and the paper has 1 in 315. Break-even is a loss rate of 2.8%. The author states this risk.

**Credit.** The abstract itself says that the evidence is weaker than its headline. The paper gives both fill rules, the unfilled bids, the failures and a design for a live test.

## Use in this repo

**Our units test near relatives of this rule, not the rule.** All five are rejected.

| Unit | Window before the close | Price of the side bought | Order | DSR, against 0.95 |
| --- | --- | --- | --- | --- |
| `kalshi-fed-final-week-maker` | 7 days | 80c to 97c | maker | 0.151 |
| `kalshi-gdp-favourites-maker` | 21 days | 85c to 97c | maker | 0.281 |
| `kalshi-fed-favourites-maker` | 30 to 120 days | 75c to 95c | maker | 0.023 |
| `kalshi-fed-blackout-resting-favourites` | 11 days | 80c to 97c | taker that rests | 0.443 |
| `kalshi-fed-resting-far-favourites` | 30 to 120 days | 75c to 95c | taker that rests | 0.167 |

The differences matter:

- **The price.** The source gains most at 70c to 85c. `kalshi-fed-final-week-maker`, the closest unit, starts at 80c.
- **The bid.** Ours is at the last traded price, and the rule gives a new one each day. The source's is at the book, once, for 3.5 days. Our store has no bid or ask.
- **The market.** Ours are Fed and GDP contracts only. The source's economics orders are its weaker part.

So our rejections don't refute the source, and the source doesn't rescue our units.

**Our fill is the pessimistic one.** `open_familyoffice/betting/contract_fills.py` fills a maker only at a trade strictly through the limit, up to that trade's size. In the source, the two rules give almost the same return, and differ in how often they fill. The table below shows the same for our units. So this choice costs us fills, not a false verdict.

**Our makers have the same adverse selection.** The replay can't report it today, so I measured it by hand. I used the stored trades to 3 December 2026 and only settled contracts. I stopped at each market's first fill, as the replay does. The returns are per dollar, before fees, with intervals over events.

| Unit | Filled | Unfilled, had they filled | Gap, in points | Gap with a fill at the limit too |
| --- | --- | --- | --- | --- |
| `kalshi-fed-favourites-maker` | −1.7% | +7.1% | 8.9 [+3.5, +14.1] | 7.7 [+2.8, +12.6] |
| `kalshi-gdp-favourites-maker` | −3.0% | +3.0% | 6.1 [−0.6, +14.3] | 4.5 [−2.1, +12.5] |
| `kalshi-fed-final-week-maker` | +0.9% | +4.5% | 3.6 [−3.5, +12.5] | 2.6 [−3.7, +10.0] |

Each gap has the sign of the source's 13.5 points. Only the first interval excludes zero. The unfilled return is not money that a better order could have earned. A favourite that never trades lower is usually one that wins. #3649 puts the measure in the replay.

**Our maker's fee is wrong before July 2025.** `open_familyoffice/fees/rules.py` charges a maker 0.0175·p(1 − p) at every date. The longer report cites archived fee schedules. They show no maker fee in February 2025, a flat 0.25c on some series in May, and today's formula from 8 July. Our error is against the maker, and small: the three units paid 0.09% to 0.22% of their capital in fees. #3650 fixes it.

**A newer version of Bürgi, Deng and Whelan changes a number we cite.** The author's notes say that the January 2026 version gives makers −9.64%, not −11.99%. It also has makers paying no fee until after April 2025. `kalshi-makers-takers.md` reviews the older version. #3650 includes that correction.

**The clock is safe for our four series, not for this rule.** The previous review found no leak in our Fed, CPI, GDP and payrolls contracts (`finding-alpha-prediction-markets.md`). The rule needs politics, mentions and entertainment, where the close does leak. So #3643 comes first.

**Only new markets can test it.** The source asks for a live test on markets that end in 2027. It expects about 300 fills to give an interval of ±4 points. #3651 fixes the rule now and judges it on those markets. I don't propose a backtest on 2024 to 2026, because it would repeat the same sample.

**A queue needs a recorded book.** Neither fill rule sees the queue. #2648 would record Kalshi's book each hour, and the source's live test asks for the same record.
