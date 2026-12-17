# High-yield bond ETF above its 200-day average, with a 1% exit band

## The claim

The 200-day trend rule of `hyg-200-day-trend` lost its edge to whipsaws near the average, not to its signal. Give the rule two lines in place of one, and it keeps the long spells out of HYG in slow credit falls and drops most of the short ones. Each trading day, HYG (the iShares iBoxx $ High Yield Corporate Bond ETF), with dividends reinvested, is bought when its total-return level goes above the mean of its last 200 daily levels. It is sold only when that level is at or below 99% of the mean. Between the lines, the rule keeps what it holds. Three-month Treasury bills are held otherwise. This rule earns a higher Sharpe ratio than HYG bought and held, after costs.

## What failed before, and what this changes

This is the fifth trial of the family `hyg-total-return-trend`:

- **`hyg-total-return-trend`** (20-day average, HYG, daily): rejected. Costs took 62% of its Sharpe ratio before costs.
- **`vwehx-200-day-trend`** (200-day average, VWEHX, weekly): candidate, but it can't be traded in the fund, because Vanguard bars a purchase within 30 days of a redemption.
- **`vwehx-200-day-trend-30-day-out`** (the same with a 22-day wait): rejected. The wait gave up the start of each recovery.
- **`hyg-200-day-trend`** (200-day average, HYG, daily): rejected. Sharpe +0.29 against HYG's +0.28. It left HYG 70 times, and 50 of the 70 spells out lasted 5 trading days or less. It did better than HYG in only 16 of them. Each short spell paid two spreads and lost the coupon days, and the 2008 spell alone carried its edge.

This unit changes one thing from `hyg-200-day-trend`: the exit line. A sale needs the level to fall 1% below the 200-day mean, not only below it, and a purchase still needs the level above the mean. So a level that moves about the mean doesn't trade. Unlike the 22-day wait of `vwehx-200-day-trend-30-day-out`, the band doesn't hold the rule out of a recovery: the rule buys again on the first day above the mean.

## The mechanism

The mechanism is that of `hyg-200-day-trend`. High-yield bonds trade over the counter and seldom, so their marks follow news slowly (Choi, Kronlund and Oh 2022). Credit losses come in cycles of defaults, downgrades and outflows that go on for months. A rule that leaves early in such a fall misses the rest of it. Who loses: holders who sell late in a credit crisis.

The band adds one thing. HYG's daily volatility is about 0.7%, so a level near its mean crosses the mean on noise. A fall of 1% below the mean is about one and a half days of volatility, and noise seldom takes the level that far and back. A credit fall goes much further: HYG lost 19% in the 2008 spell and 8% in the 2022 spell. So the band should cut the short spells, and keep the long ones with a lag of about one day of volatility.

## The sources

- Counterpoint Mutual Funds (2017), "Trend Following in High Yield: Appearances Can Be Deceiving", published 2017-08-23, for the trailing 200-day simple average of total return, as the family cites it. It gives its data as "the 2000-2017 period", with no exact last day, so the backtest is split at its publication.
- Choi, Kronlund and Oh (2022), "Sitting bucks: Stale pricing in fixed income funds", *Journal of Financial Economics* 145(2), 296-317, for the slow marks of bond funds.
- The two lines come from this repo's `band` operator and its use in `bch-btc-trend-band-daily`, to cut a parent's turnover. No paper gives the 1% width. It is a round number near one and a half days of HYG's volatility, set before the test, and it is the only width tried.

## What the dependency graph says

HYG has no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into it. The rule reads only HYG's own total-return level, so it rests on no edge of the graph.

## The exact rule

- Ticker: HYG. Horizon: daily. Benchmark: HYG bought and held.
- Level: HYG's close with dividends reinvested. Ratio: the level over the mean of its last 200 daily levels.
- Signal: `band(ratio − 0.99, open 0.01, close 0, window 252)`. The long side opens when the ratio is above 1.00, and closes when it is at or below 0.99. The state is found from the last 252 bars. HYG is held while the band is long.
- Parameters: `window: 200` from the family, `floor: 0.99` and `open: 0.01` (the 1% band), `close: 0`, `hold: 252`. No other value is tried.
- Sizing: the whole book long HYG while the signal holds, else three-month bills.
- Family: `hyg-total-return-trend`.

## The result expected, and what refutes it

Expected: fewer than half of the 70 exits of `hyg-200-day-trend`, costs below 19% of the Sharpe ratio before costs, a net Sharpe ratio above HYG's, and a maximum drawdown well below HYG's 35%.

Refuted if the net Sharpe ratio is at or below HYG's, or if the harness's checks reject it. An edge that only the years before 2017-08-23 give would also count against it.

I know some results in advance from `hyg-200-day-trend`. One spell, 2008-06-18 to 2009-04-20, carried its edge, and the rule lost in the fast fall and recovery of 2020 and in 2011. The band does not help in a fast fall: it sells later. So the 2008 hindsight stays in this test too.
