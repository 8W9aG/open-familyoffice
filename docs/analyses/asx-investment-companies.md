# Australian investment companies, cheap for themselves (2026-12-31)

This is near idea A10 of `event-ideas-shanghai-asx.md`. This page fixes the rule before any return is read for it. Two of the 119 files were opened before, only to see their columns and discounts. The rule runs once.

## Why it should pay

A listed investment company owns a portfolio of shares, and its own price moves around the value of that portfolio. Private investors hold most of these companies, and they sell when a company falls out of favour. The gap tends to close. Our US rule on closed-end funds earns from the same effect.

## The data

The maintainer saved the ASX's monthly reports on investment products by hand, from January 2017 to November 2026. The terms of the ASX allow a person to save copies for private research. They forbid scripts, so no script took a file. The files stay private.

- **They list each company of that month,** so companies that closed later are in the test.
- **Each file gives** the discount to the asset value before tax, the date of that value, the traded value, the last price and the total return of the month.

## The rule LC1

- **Known in time:** the report of a month uses the asset value of the month before. The rule takes it as known at the end of the report's month. It trades then, and earns the return in the next month's report.
- **Companies:** all with a discount in the report, without the bond groups. The traded value is AUD 2 million or more in the month.
- **Score:** the discount less its own mean over the last 12 reports, divided by its standard deviation over them. It needs 12 reports, so trading starts in 2018.
- **Buy** the fifth with the lowest scores. **Sell** when a company's score rises above the median, or when it leaves the report or the limits.
- **Size:** equal parts, and at most 10% of the capital for each company.
- **Hedge:** a short equal to the long. It is the fund `STW` for the Australian groups and `VGS` for all the others, with the returns in the same reports.
- **Costs:** 50 basis points a trade for each company, because many trade little. The hedge pays 5 basis points a trade and 2% a year.
- **A company with no return in the next report** earns 0 for that month, and is counted.
- **Comparison:** all the companies that pass the limits, in equal parts, with the same hedge.

## A pass

All of these, on monthly returns after costs:

- a Sharpe ratio of +0.6 or more from 2018.
- a t-statistic of 3 or more, which needs a ratio of about 1.0 in so short a time.
- a ratio above 0 in 2018 to 2022, and above 0 from 2023.
- a mean month before costs of more than twice the comparison's.

The correlation with the portfolio and with our US fund rule is also reported. One more run waits a month longer before each trade, to show how much depends on the date.

## The result: LC1 fails

The rule ran once, on 107 months from January 2018 to November 2026. It held about 14 companies of the 42 that passed the limits in a mean month.

| Measure | Result | Bar |
| --- | --- | --- |
| Sharpe ratio from 2018, after costs | -0.79 | +0.6 |
| t-statistic | -2.3 | 3 |
| Sharpe ratio, 2018 to 2022 | -0.74 | above 0 |
| Sharpe ratio from 2023 | -0.86 | above 0 |
| Mean month before costs | -0.03% (standard error 0.22%) | |
| All the companies, mean month before costs | -0.32% (standard error 0.19%) | |

- **The signal ranks the companies well.** Before costs, the rule beats all the companies by 0.29% a month, with a t-statistic of 2.9.
- **The whole group lost against its hedge.** The median discount grew from 3.8% in December 2017 to 12.7% in November 2026. A buyer of cheap companies lost as they became cheaper.
- **Costs take what the signal earns.** The rule trades 62% of its capital a month, which costs about 0.31% at 50 basis points.
- **A short of the dear companies would remove the group's loss.** The other half of our US rule does that. The companies are small, so few of them are likely to be available to borrow.
- **Other costs don't change the verdict.** The ratio is -0.55 at 25 basis points and -1.25 at 100. A month's delay gives -0.76.
- **The overlap with what we hold is nil.** The correlation is 0.00 with the portfolio and 0.01 with our US fund rule.
- **Missing returns:** 18 company-months had no return in the next report, and they count as 0.
