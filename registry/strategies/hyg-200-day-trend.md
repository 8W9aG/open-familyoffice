# High-yield bond ETF above its 200-day average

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
