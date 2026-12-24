# A high-yield mutual fund while above its 200-day average

Draw `draw-1208213751`: an explore draw for a weekly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** High-yield bond funds trend over months, so a slow trend rule should miss most of each credit crisis.
- **Rule:** Each week, hold VWEHX while its total return is above its 200-day average, else bills.
- **Result:** Sharpe +0.42 against VWEHX's +0.36 from 1980 to 2026, with a drawdown of 15% against 31%; rejected.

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

## The result

**Candidate.** `scripts/backtest.py vwehx-200-day-trend` ran the spec on 1980-10-21 to 2026-12-04, 11,624 daily periods, net of costs and before UK tax. It is the second trial of the family `hyg-total-return-trend`.

| Metric | Strategy, net | VWEHX bought and held |
| --- | --- | --- |
| A year | +5.9% | +6.3% |
| Volatility | 3.9% | 5.3% |
| Sharpe ratio | +0.47 | +0.43 |
| Max drawdown | -14.6% | -31.4% |

- The deflated Sharpe ratio is 0.988 over 2 trials, above the level of 0.95.
- Two checks fail, so the verdict isn't "paper trade". StepM doesn't reject zero alpha, and the mean excess over VWEHX is -0.000006 a period.
- It holds VWEHX 81% of the time. Costs take 3% of its Sharpe ratio before costs, so the slow average did cure the costs that sank `hyg-total-return-trend`.

**After the source.** The edge did not hold after 2017-08-23. In the 2,333 periods after it, the record gives a Sharpe ratio of +0.51 against VWEHX's +0.65, with a mean excess of -0.006% a period. Before it, the record gives +1.73 against +1.32. These split figures don't subtract the bill rate, so they are higher than those in the table. Over bills, the Sharpe ratio after the source is -0.21 against +0.15.

## Where the edge comes from

I computed these figures from the recorded returns after the test. They chose nothing in the rule. Each Sharpe ratio is over bills.

| Span | Strategy | VWEHX |
| --- | --- | --- |
| 1980 to 1986 | +0.34 | +0.39 |
| 1987 to 1992 | +0.61 | +0.05 |
| 1993 to 1999 | +0.93 | +0.82 |
| 2000 to 2006 | -0.18 | +0.28 |
| 2007 to 2009 | +1.77 | +0.10 |
| 2010 to 2019 | +1.21 | +1.42 |
| 2020 | -1.09 | +0.43 |
| 2021 and 2022 | -0.39 | -0.81 |
| 2023 to 2026 | -0.10 | +0.29 |
| All but 2008-06-24 to 2009-04-21 | +0.48 | +0.52 |

- **One spell carries the edge.** From 2008-06-24 to 2009-04-21 the rule was out of the fund, which lost 14.0%. Without that one spell, the rule's Sharpe ratio is below the fund's.
- **It was right in slow falls.** It also gained in 1989 to 1991 and in 2022, when the fund lost 7.2% while the rule was out.
- **It was wrong in fast ones.** In 2020 it left on 17 March, after most of the fall, and came back on 9 June. The fund rose 9.9% in between. In 2001 it left after September and missed a rise of 4.4%.
- **Most exits lost.** It left the fund 53 times, and did better than the fund in 15 of them.

## Did the thesis hold?

Only in part. The Sharpe ratio is above VWEHX's, and the drawdown is less than half, as expected. But the margin of 0.03 is small, and one spell gives it. The thesis also said that an edge found only before the source's publication would count against it, and that is what the split shows. So I read this as a rule that cuts drawdown at the price of return, not as evidence of a premium. The verdict label is the harness's, and this reading doesn't change it.

## What it had to do without

- **Daily prices before 1985.** From 1980 to 1984, the fund's return is 0 on 92% to 95% of days each year, so Yahoo's close changes about once a month. The rule's fills in those years are at stale prices. From 1985 on, the Sharpe ratio is +0.63 against +0.55, and without the 2008 spell it is +0.64 against +0.67. So the early years don't change the reading.
- **A fund's trading rules.** `vwehx-stale-nav-equity-lead` describes Vanguard's policy: no purchase within 30 days of a redemption. Of the 53 spells out of the fund, 29 lasted 30 calendar days or less, so the policy would have blocked the return. The rule can't be traded in this fund as tested.
- **A fund's cost model.** The harness charges VWEHX as a US stock, with a fee a share and an estimated spread. A no-load fund has no spread.

I know of no dataset that would change this result, so the spec has no `wanted` entry. A longer sample of credit crises would help most, and VWEHX's is already 46 years.

## Literature issues opened

- Issue #2285: Bektić and Regele (2018), on moving-average timing in corporate bonds.
- Issue #2286: Counterpoint Mutual Funds (2017), on trend following in high yield.
- Issue #1623, already open, covers Choi, Kronlund and Oh (2022).

**Note, 2026-12-23.** `hyg-20-day-trend-high-vix` is the sixth trial in this family, so this unit was run again, to 2026-12-21. Its verdict changed from candidate to **rejected**. Its deflated Sharpe ratio is 0.920 over 6 trials, against 0.960 over 5, and the level is 0.95. Its returns barely changed: the Sharpe ratio is +0.42 against VWEHX's +0.36. The text above describes the first run.
