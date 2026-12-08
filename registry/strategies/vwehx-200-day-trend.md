# A high-yield mutual fund while above its 200-day average

Draw `draw-1208213751`: an explore draw for a weekly strategy in the bond market. This thesis was written before any test.

## The claim

High-yield bond funds trend over months. VWEHX, the Vanguard High-Yield Corporate Fund, held only while its total-return level is above its own 200-day average and swapped for three-month bills otherwise, earns a higher Sharpe ratio than VWEHX bought and held, with a smaller drawdown.

## The mechanism

High-yield bonds trade over the counter and seldom, so a fund's net asset value (NAV) follows news slowly, and one fall tends to be followed by another. Credit losses also come in cycles: defaults, downgrades and fund redemptions feed each other for months, as in 1990, 2002 and 2008. A rule that leaves early in such a fall misses the rest of it. Who loses: the fund's holders who redeem late in a crisis, and the holders who stay, who carry the cost of the others' redemptions.

A fund's coupons lift its total-return level each month. So in calm times the level is above its 200-day average by a few percent, and a small fall doesn't trigger a sale. That should keep the number of switches small.

## What it changes from the units before it

`hyg-total-return-trend` held HYG, daily, while its total return was above its 20-day average. It was rejected: its Sharpe ratio was +0.08 against HYG's +0.25, because it switched often and gave up the coupons of the days in bills. This unit has the same shape of rule, and I read that result before I chose this one. So it counts as a trial in that family, though the draw is an explore draw. Three things change:

- **The window** is 200 days, not 20, so it answers to credit cycles and not to weeks.
- **The horizon** is weekly, not daily.
- **The fund** is VWEHX, whose prices start in 1980, not HYG, whose prices start in 2007. So the test holds more credit cycles.

`vwehx-stale-nav-equity-lead` read SPY's last week, not the fund's own trend, and was rejected.

## The sources

- Counterpoint Mutual Funds (2017), "Trend Following in High Yield: Appearances Can Be Deceiving", published 2017-08-23 (<https://counterpointfunds.com/trend-following-in-high-yield-appearances-can-be-deceiving/>). It illustrates trend following in high yield with a trailing 200-day simple moving average of total return: below it, the model sells. Its credit-spread data cover "the 2000-2017 period", with no exact last day, so the backtest is split at its publication. It sells a fund that follows trends, so it isn't a neutral source, and it says that its fund doesn't use this simple rule.
- Bektić and Regele (2018), "Exploiting uncertainty with market timing in corporate bond markets", Journal of Asset Management 19(2), 79–92, published online 2017-09-27. I read the method and the baseline results of its draft of January 2017. Its data run from December 1996 to November 2016. It holds a portfolio of corporate bonds when last month's excess return is above its mean of the three months before, and cash otherwise. The gain is largest in the high-yield bonds with the widest spreads. Its rule compares returns, not levels, so this unit tests the same idea with another rule.
- Choi, Kronlund and Oh (2022), on stale prices in bond funds' NAVs, as `hyg-total-return-trend` cites it.

## The exact rule

- Ticker: VWEHX. Horizon: weekly.
- Signal: at the start of each week, hold VWEHX when its last total-return level, with dividends reinvested, is above the mean of its last 200 daily levels.
- Parameter: `window: 200`, from the first source. No other value is tried.
- Sizing: the whole book long VWEHX while the signal holds, else three-month bills.
- Benchmark: VWEHX bought and held.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above VWEHX's, a maximum drawdown well below VWEHX's 31% (`vwehx-stale-nav-equity-lead` measured it from 1993), and an edge that is present in more than one credit cycle.

Refuted if the net Sharpe ratio is at or below VWEHX's, or if the harness's checks reject it. An edge that only the years before the source's publication give would also count against it.

I know in advance that high-yield bonds fell for months in 2008, and that a slow trend rule leaves such a fall. The test can't remove that hindsight.
