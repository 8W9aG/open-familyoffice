# High-yield bond ETF above its 200-day average

## In brief

- **Claim:** A slow 200-day trend rule in a high-yield bond ETF should miss most of each credit fall and, unlike a fund, can be traded each day.
- **Rule:** Each day, hold HYG while its total return is above its 200-day average, else bills.
- **Result:** Sharpe +0.29 against HYG's +0.28 from 2008 to 2026, with a drawdown of 14% against 35%; rejected.

## The claim

The slow trend rule of `vwehx-200-day-trend` keeps its edge in a high-yield fund that can be traded each day. HYG (the iShares iBoxx $ High Yield Corporate Bond ETF), held on each trading day when its total-return level is above the mean of its last 200 daily levels, and three-month Treasury bills otherwise, earns a higher Sharpe ratio than HYG bought and held, with a smaller drawdown.

## What failed before, and what this changes

This is the fourth trial of the family `hyg-total-return-trend`. Each trial before it failed in a different way:

- **`hyg-total-return-trend`** held HYG, daily, while its total return was above its **20-day** average. Rejected: Sharpe +0.08 against HYG's +0.25. It switched so often that costs took 62% of its Sharpe ratio before costs, and it gave up the coupons of the days in bills.
- **`vwehx-200-day-trend`** held VWEHX, weekly, while its total return was above its **200-day** average. Candidate: Sharpe +0.47 against VWEHX's +0.43, and costs took only 3% of its Sharpe ratio. But Vanguard bars a purchase within 30 days of a redemption, and 29 of its 53 spells out of the fund were shorter than that. So it can't be traded in the fund that it tests.
- **`vwehx-200-day-trend-30-day-out`** added a 22-day wait before each return, to obey that policy. Rejected: Sharpe +0.38 against +0.43. The wait gave up the start of each recovery.

That write-up names this test as the next one: the 200-day rule in an ETF that can be traded without a wait. This unit changes two things from `hyg-total-return-trend` and one from `vwehx-200-day-trend`:

- **The window** is 200 days, not 20, as in `vwehx-200-day-trend`. That should cut the switches and the costs that sank the HYG trial.
- **The fund** is HYG, not VWEHX. An ETF has no rule against a fast return, so the rule can be traded as tested.
- **The horizon** is daily, as the draw asks, not weekly. A daily check leaves a fall up to four days sooner, and comes back sooner too.

## The mechanism

High-yield bonds trade over the counter and seldom, so the marks that dealers and pricing services give them follow news slowly (Choi, Kronlund and Oh 2022). HYG's creations and redemptions are priced against those marks. Credit losses also come in cycles: defaults, downgrades and fund outflows feed each other for months, as in 2008 and 2022. A rule that leaves early in such a fall misses the rest of it. Who loses: holders who sell late in a credit crisis.

HYG's monthly coupons lift its total-return level, so in calm times the level is a few percent above a 200-day average, and a small dip does not trigger a sale.

## The sources

- Counterpoint Mutual Funds (2017), "Trend Following in High Yield: Appearances Can Be Deceiving", published 2017-08-23, as `vwehx-200-day-trend` cites it, for the trailing 200-day simple average of total return. It gives its data as "the 2000-2017 period", with no exact last day, so the backtest is split at its publication. It sells a fund that follows trends, so it is not a neutral source.
- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317, for the slow marks of bond funds, as `hyg-total-return-trend` cites it.

## What the dependency graph says

HYG has no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into it. The rule reads only HYG's own total-return level, so it rests on no edge of the graph.

## The exact rule

- Ticker: HYG. Horizon: daily. Benchmark: HYG bought and held.
- Signal: each trading day, hold HYG when its last total-return level, with dividends reinvested, is above the mean of its last 200 daily levels.
- Parameter: `window: 200`, from the first source and from `vwehx-200-day-trend`. No other value is tried.
- Sizing: the whole book long HYG while the signal holds, else three-month bills.
- Family: `hyg-total-return-trend`.

## The result expected, and what refutes it

Expected: far fewer switches than `hyg-total-return-trend`, costs below a third of the Sharpe ratio before costs, a net Sharpe ratio above HYG's, and a maximum drawdown well below HYG's 35%.

Refuted if the net Sharpe ratio is at or below HYG's, or if the harness's checks reject it. An edge that only the years before 2017-08-23 give would also count against it.

I know some results in advance. `vwehx-200-day-trend` found that one spell, mid-2008 to spring 2009, carried its edge, that the rule lost in the fast fall and recovery of 2020, and that its edge did not hold after 2017. HYG's prices start in 2007, so its sample holds the 2008 spell and few other credit cycles. The test can't remove that hindsight.

## The result

**Rejected.** `scripts/backtest.py hyg-200-day-trend` ran the spec on HYG's daily bars from 2008-01-28 to 2026-12-11 (4,750 periods), net of spread and fees, before UK tax, with idle cash at the three-month bill rate (DTB3). It is the fourth trial of the family `hyg-total-return-trend`.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | +3.1% | +3.9% |
| Volatility | 5.7% | 10.8% |
| Sharpe ratio | +0.29 | +0.28 |
| Max drawdown | -13.7% | -34.7% |

- The deflated Sharpe ratio is 0.47 over 4 trials, below the level of 0.95.
- StepM does not reject a zero alpha, and the mean excess over HYG is -0.000055 a period.
- It held HYG on 77% of days. Costs take 19% of its Sharpe ratio before costs, within Carver's limit of a third. In `hyg-total-return-trend` they took 62%.

**After the source.** The edge did not hold after 2017-08-23. In the 2,338 periods after it, the record gives a Sharpe ratio of +0.40 against HYG's +0.40, with a mean excess of -0.006% a period. Before it, +0.66 against +0.43. These split figures don't subtract the bill rate.

## Where the edge comes from

I computed these figures from the recorded returns after the test. They chose nothing in the rule. Each Sharpe ratio is over bills.

| Span | Strategy | HYG |
| --- | --- | --- |
| 2008 and 2009 | +1.44 | +0.19 |
| 2010 to 2019 | +0.30 | +0.66 |
| 2020 | -0.44 | +0.27 |
| 2021 and 2022 | -0.55 | -0.56 |
| 2023 to 2026 | +0.01 | +0.24 |
| All but 2008-06-18 to 2009-04-20 | +0.31 | +0.48 |

- **One spell carries the edge, as in VWEHX.** From 2008-06-18 to 2009-04-20 the rule was out of HYG, which lost 18.8%. Without that spell, the rule's Sharpe ratio is +0.31 against HYG's +0.48.
- **It was right in slow falls.** It was out from 2022-01-20 to 2022-12-01, while HYG lost 8.2%, and from 2015-07-22 to 2016-03-14, while HYG lost 3.9%.
- **It was wrong in fast ones.** It left on 2020-03-10 and came back on 2020-06-02. HYG rose 3.8% in that spell. From 2011-08-08 to 2011-10-24 HYG rose 5.1% while the rule was out.
- **A daily check whipsaws near the average.** It left HYG 70 times, and did better than HYG in 16 of them. 50 of the 70 spells out lasted 5 trading days or less. The weekly check of `vwehx-200-day-trend` left VWEHX 53 times in 46 years.

## Did the thesis hold?

No. The slow average did what the thesis said about costs: they fell from 62% to 19% of the Sharpe ratio before costs, and the Sharpe ratio rose from +0.08 to +0.29. The drawdown is less than half of HYG's. But the Sharpe ratio only matches HYG's, the mean excess is below zero, and every statistical check rejects it. As in VWEHX, the edge is the 2008 spell, and it was absent after the source's date. So the family now shows the same thing in two funds: a 200-day trend rule in high yield cuts the drawdown at the price of return, and does not earn a premium over holding the fund.

## What it had to do without

- **A long sample.** HYG's prices start in 2007, so the sample holds one deep credit crisis, 2008, and the 200-day average takes the first 200 days of it. VWEHX's 46 years can't be traded with this rule, as `vwehx-200-day-trend-30-day-out` found.
- **HYG's quoted spreads before 2024.** The harness estimates them from daily ranges, as `hyg-total-return-trend` says, and its `wanted` entry already asks for them. Costs here take 19% of the Sharpe ratio, so a better estimate would not change the verdict.

I know of no further dataset that would change this result, so the spec has no `wanted` entry.

## Literature issues opened

None. Issue #2286 covers Counterpoint Mutual Funds (2017), and #1623 covers Choi, Kronlund and Oh (2022).
