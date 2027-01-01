# Do companies that buy back a large part of themselves gain? (2027-01-02)

A company that buys back 8% of its shares in a year is a large and steady buyer. Ikenberry, Lakonishok and Vermaelen (1995) report that such shares gain for four years, most of all when they are cheap (`docs/literature/share-repurchase-underreaction.md`). `main` has two rules of this kind, `share-count-shrink-sp100` and `sp100-buyback-capex-discipline`. Both hold only the 100 largest companies. This page tests smaller ones.

It also suits an account of USD 100,000. It holds few shares, in large positions, for months. It sells no single share short.

We fix the rule here before any return.

## The rule, BB1

- **Accounts:** the last 10-K or 10-Q that the company filed before the day, and at most 200 days old.
- **Money spent:** the cash paid for its own common shares in the filing's longest period that ends on the latest date, as a rate for a year. The period has 80 days or more.
- **Shares:** the count on the cover of the filing, against the count on the cover of a filing 300 to 430 days older. We adjust both for splits.
- **Value:** the share's close times the shares on the cover.
- **Buy:** at each month's last session, when the money spent is 8% or more of the value and the count fell by 4% or more in the year. The trade is at the next close. A yield above 50% is an error in the data, and isn't bought.
- **Price and trading:** a price of USD 2 or more, and a median of USD 1 million or more traded a day over 60 sessions.
- **Sell:** when the yield is below 4%, when the accounts are older than 200 days, or after 12 months.
- **Size:** equal parts of 5% of an account of USD 100,000. At most 20 companies, with the highest yield first. The rest earns the bill rate.
- **Hedge:** a short sale of `IWM` for all of the money in shares. It costs 1.1% a year to borrow, and its cash earns nothing.
- **Costs:** half of the spread, from our estimate for each share and day, and USD 1 for each order at least.
- **A closed company:** a share that leaves the market after a large fall loses 30% more on its last day.

## A pass

- a monthly Sharpe ratio over bills of +0.6 or more from 2018, and above 0 both to 2017 and from 2023.
- a t-statistic of 2.5 or more over all months from 2011.
- a loss in the largest single month of less than 15%.

## Limits known before the test

- **The yield contains the price,** so the rule is in part a rule for cheap shares. A pass needs a check against cheap shares that don't buy back.
- **One gain can't reach 2.0.** The portfolio without the closed-end funds has about +1.5 at this size. A new rule with no correlation needs +1.3 or so to lift it to 2.0.

## Result: BB1 fails

It ran once, on 2 January 2027. Each ratio is a monthly Sharpe ratio over bills, after costs.

| Version | All months | t | To 2017 | From 2018 | From 2023 | Gain a year | Worst month |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **BB1, full hedge** | -0.15 | -0.6 | -0.42 | **-0.02** | -0.47 | -1.8% | -11.1% |
| Half hedge | +0.29 | 1.2 | +0.32 | +0.30 | +0.14 | +4.2% | -21.9% |
| No hedge | +0.49 | 2.0 | +0.70 | +0.43 | +0.47 | +10.4% | -31.7% |
| Twice the spread | -0.18 | -0.7 | -0.45 | -0.04 | -0.50 | -2.1% | -11.1% |

- **Only the worst month meets its bar.** The ratio from 2018, the two other periods and the t-statistic all fail.
- **Costs aren't the cause.** Before costs the ratio is -0.12. The rule made 383 trades in 16 years.
- **The gain is the market's.** The mean trade gains 10.6%, but the hedge takes all of it. Without the hedge, the rule is a risky holding of cheap shares.
- **The check against cheap shares wasn't run.** It was needed only after a pass.
