# High-yield bonds above their 20-day average, tested only when the VIX is high

Draw `draw-1223092826`: a revise draw of `hyg-total-return-trend`, for a daily strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** High-yield bonds trend over days and weeks mostly in crises, so a 20-day trend rule should act only when the VIX is high.
- **Rule:** Each day, hold HYG, except hold bills when the VIX is above 20 and HYG's total return is at or below its 20-day average.
- **Result:** Sharpe +0.00 against HYG's +0.25 from 2007 to 2026, with a drawdown of 21% against 35%; rejected.

## The claim

The 20-day trend rule of `hyg-total-return-trend` failed because it traded in calm markets, where its source finds the least to earn. Use the trend only when the market is under stress, and the rule keeps HYG's coupons in calm markets and still leaves the crises. HYG (the iShares iBoxx $ High Yield Corporate Bond ETF) is held at all times, except when the VIX is above 20 and HYG's total-return level is at or below its 20-day average. Then three-month Treasury bills are held. This rule earns a higher Sharpe ratio than HYG bought and held, after costs.

## What failed before, and what this changes

This is the sixth trial of the family `hyg-total-return-trend`:

- **`hyg-total-return-trend`** (20-day average, daily): rejected, with a Sharpe ratio of +0.08 against HYG's +0.25. It held HYG on 64% of days, so it lost the coupons of the other days, and costs took 62% of its Sharpe ratio before costs.
- **`vwehx-200-day-trend`** (200-day average, VWEHX, weekly): candidate, but Vanguard's 30-day rule stops its trades.
- **`vwehx-200-day-trend-30-day-out`** (the same with a 22-day wait): rejected.
- **`hyg-200-day-trend`** (200-day average, daily): rejected.
- **`hyg-200-day-trend-band`** (the same with a 1% exit band): rejected. Its write-up says that its losing exits were "fast dips with no credit cycle behind them", and that a rule that tells a credit fall from a dip "needs a second input".

This unit gives the first member that second input, and changes nothing else in it. The 20-day average stays. An exit now also needs the VIX above 20.

## The mechanism

Most high-yield bonds trade seldom, so their marks follow news slowly. Choi, Kronlund and Oh (2022) find that bond "fund returns are predictable over several days and weeks, particularly during market crises". The first member used the first half of that sentence and left out the second. In a crisis, much news arrives and dealers have less capital, so the marks lag by more and a fall goes on for longer. In a calm market, little news arrives, and a cross of the 20-day average is mostly noise. An exit then pays two spreads and loses the coupon for nothing.

Who loses: holders who sell late in a crisis.

## The sources

- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317, as the family cites it. Published in 2022. No page that the family could read states its sample end, so the spec gives only the year of publication. Its subject is mutual funds' values, so HYG is a proxy.
- The VIX as the measure of a crisis is this unit's choice, not the paper's.
- The level of 20 is a round number near the VIX's long-run mean before HYG existed. From 1990-01-02 to 2007-04-10, FRED's `VIXCLS` has a mean of 19.0, and it is above 20 on 38% of days. No other level is tried.

## What the dependency graph says

HYG has no research report in `docs/tickers/`. The build as of 2020-01-01 in `registry/graphs/suggested-edges.json` has three edges into HYG: from two foreign interbank rates (sign −1) and from `VWEHX` at a lag of five days (sign +1). None comes from the VIX. The `VWEHX` edge agrees with slow marks. The rule uses none of these edges, and the spec names none.

## The exact rule

- Ticker: HYG. Horizon: daily. Benchmark: HYG bought and held.
- Level: HYG's close with dividends reinvested.
- Stress: the last public value of FRED's `VIXCLS` is above 20.
- Hold HYG, at the whole book, when the level is above the mean of its last 20 daily levels, or when there is no stress. Otherwise hold bills.
- The order fills at the close of the day on which the rule acts, one bar after the newest close that it reads.
- Parameters: `window: 20`, from the first member, and `stress: 20`.
- Family: `hyg-total-return-trend`.

## The result expected, and what refutes it

Expected: HYG held on more than 80% of days, a turnover well below the first member's, a net Sharpe ratio above HYG's, and a maximum drawdown below HYG's 35%.

Refuted if the net Sharpe ratio is at or below HYG's, or if the harness's checks reject the rule. An edge that only 2008 gives would also count against it.

I know some results in advance. The family's write-ups show that HYG's largest falls came in 2008 and 2020, when the VIX was far above 20. So a gain in those years is hindsight, not evidence. They also show that fast dips which HYG soon made up, as in 2011 and 2020, cost the slow rules. The VIX was high in those too, so this rule can lose there. The deep falls and the fast recoveries both come under stress, and the test shows which one matters more.

## The result

**Rejected.** `scripts/backtest.py hyg-20-day-trend-high-vix --family` ran the spec on HYG's daily bars from 2007-05-10 to 2026-12-22 (4,937 periods), net of spread and fees, before UK tax, with idle cash at the three-month bill rate (DTB3). It is the sixth trial of the family `hyg-total-return-trend`.

| Metric | Strategy, net | HYG bought and held | `hyg-total-return-trend`, net |
| --- | --- | --- | --- |
| A year | +1.5% | +3.7% | +1.9% |
| Volatility | 7.0% | 10.8% | 6.3% |
| Sharpe ratio | +0.02 | +0.25 | +0.08 |
| Max drawdown | -20.3% | -35.2% | -17.7% |
| Days in HYG | 82% | 100% | 63% |

- The deflated Sharpe ratio is 0.11 over 6 trials, against the level of 0.95.
- StepM does not reject a zero alpha. The mean excess over HYG is -0.014% a period.
- Its exposure is at the 1st percentile of the exposure null (p = 0.99). So nearly every random choice of the same number of days did better.
- Costs take 55% of its Sharpe ratio before costs, over Carver's limit of a third.

**After the source.** The edge was absent on both sides of the publication, taken as 2022-12-31. In the 997 periods after it, the Sharpe ratio is +0.70 against HYG's +1.13, with a mean excess of -0.011% a period. Before it, +0.18 against +0.32. These split figures don't subtract the bill rate.

**The family's rerun changed one verdict.** `vwehx-200-day-trend` goes from candidate to rejected. Its returns barely changed. Its deflated Sharpe ratio fell from 0.960 over 5 trials to 0.920 over 6, below the level of 0.95. The other four stay rejected.

## Where the rule lost

I computed these figures from the recorded returns after the test. They chose nothing in the rule. Each Sharpe ratio is over bills.

| Span | Strategy | `hyg-total-return-trend` | HYG |
| --- | --- | --- | --- |
| 2007 to 2009 | +0.00 | +0.38 | +0.07 |
| 2010 to 2019 | +0.28 | +0.31 | +0.66 |
| 2020 | +0.71 | +0.62 | +0.27 |
| 2021 and 2022 | -1.15 | -1.17 | -0.56 |
| 2023 to 2026 | -0.28 | -0.52 | +0.26 |

- **The signal did not find the bad days.** On the 889 days that the rule was out of HYG, HYG earned 0.8 bp a day more than bills, with a standard error of 4.1 bp. The rule needed that number to be well below zero.
- **It still switched too much.** It left HYG 155 times, against 268 times for the first member. Of those spells out, 104 lasted 5 trading days or less, and HYG did worse than bills in only 50 of the 155.
- **A few long spells helped, and the short ones gave it back.** The rule missed falls of 14.8% in September to November 2008 and 12.6% in February to April 2020. But it also missed rises, such as 4.3% in August and September 2009, 3.5% in four days of December 2014 and 2.5% in April 2025.
- **The calm days were not where the first member lost.** On the 915 days that the first member was out and this rule was in, HYG earned 1.9 bp a day less than bills, with a standard error of 1.4 bp. If anything, the trend was better in calm markets than under stress, which is the reverse of the thesis.
- **Costs matter, but they don't save the thesis.** Trading cost 2.1% a year. With no trading cost, the Sharpe ratio over bills is +0.33 against HYG's +0.25. That gap rests on falls that I knew of before the test. Most of the cost comes from spreads estimated from daily ranges, at about 15 bp a switch before 2024, against about 1 bp from 2024 on the quoted spread. The estimate may be too high. But from 2023 to 2026, mostly on the quoted spread, the rule still did worse than HYG.

## Did the thesis hold?

No. HYG was held on 82% of days and the turnover fell from 0.109 to 0.063 of the book a day, as expected. The drawdown was below HYG's, also as expected. But the net Sharpe ratio is below HYG's, and below the first member's, which refutes the thesis.

The error is in the claim that stress separates a real fall from noise. Under stress HYG's daily moves are larger both ways, and its strongest rebounds come there too. A 20-day average sells after the fall and buys after the rebound. The source's finding is about mutual funds' stale values. HYG trades on an exchange, and in a crisis its price moves before those values do, so the lag that the paper finds is mostly not in HYG's price.

This is the sixth trial of the family, and none now has a verdict above rejected. I would not spend another trial on a moving average of high-yield prices.

## What it had to do without

- **HYG's quoted spreads before 2024.** The `wanted` entry of `hyg-total-return-trend` already asks for them. They matter more here than in the slow rules, because this rule trades when the estimate is widest. They could raise the Sharpe ratio to at most +0.33, the figure with no trading cost.
- **The source's own subject.** The paper tests mutual funds' values, and a fund's rules bar such frequent trades.

## Literature issues opened

None. Issue #1623 covers Choi, Kronlund and Oh (2022).
