# Do companies that trade below their cash gain? (2027-01-01)

A drug company's trial fails, and its share falls below the cash it still holds. Holders sell, because their reason to own it is gone. Then the company returns the cash, sells itself, or merges. A buyer below the cash gains if the company stops its spending soon enough.

Graham's rule of net current assets is the old form of this. The funds of Tang Capital and others now buy such drug companies for cash in public offers. We know both facts from before, and we read no result for this page.

We fix the rule here before any return. We saw only the names of the fields in the accounts.

## The rule, NC1

- **Accounts:** the last 10-K or 10-Q that the company filed before the day, and at most 200 days old. The day of use is the session after the filing date.
- **Net cash:** cash, short-term investments and long-term marketable securities, less all liabilities.
- **Company:** no more than 10% of its assets in revenue over the last reported period, which shows a company that has not started to sell. Its cash and investments are at least 60% of its assets.
- **Value:** the share's close times the shares on the cover of the filing. We adjust the count for a later split.
- **Buy:** net cash of at least 1.2 times the value, at the close of each month's last session. The trade is at the next close.
- **Price and trading:** a price of USD 0.50 or more, and a median of USD 100,000 or more traded a day over 60 sessions.
- **Sell:** when net cash is below 0.9 times the value, when the accounts are older than 200 days, or after 12 months.
- **Size:** equal parts, each at most 5% of the account of USD 100,000. At most 20 companies, with the highest ratio first. The rest earns the bill rate.
- **Hedge:** a short sale of `IWM` for half of the money in shares. It costs 1.1% a year to borrow, and its cash earns nothing.
- **Costs:** half of the spread, from our estimate for each share and day, and USD 1 for each order at least.
- **A closed company:** a share that leaves the market after a large fall loses 30% more on its last day.

## A pass

- a monthly Sharpe ratio over bills of +0.6 or more from 2018, and above 0 both to 2017 and from 2023.
- a t-statistic of 2.5 or more over all months from 2011.
- a loss in the largest single month of less than 15%.

If it passes, we add it to the portfolio with its true fees. It needs a ratio of about 0.76 with no correlation to lift the portfolio from 1.85 to 2.0. The portfolio's own number is now lower after #5170.

## Limits known before the test

- **The accounts are old.** A company can spend a quarter of its cash between two filings.
- **Few companies pass in a good market.** 2022 to 2024 probably has most of them, so the years are not equal.
- **Chinese companies** with a United States listing that file a 10-K can show cash that isn't there. We don't remove them.

## Result: NC1 fails

It ran once, on 1 January 2027. Each ratio is a monthly Sharpe ratio over bills, after costs.

| Version | All months | t | To 2017 | From 2018 | From 2023 | Gain a year | Worst month |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **NC1, half hedged** | +0.32 | 1.3 | +0.34 | **+0.34** | +0.05 | +6.2% | -17.3% |
| No hedge | +0.39 | 1.6 | +0.49 | +0.41 | +0.26 | +8.5% | -17.4% |
| Full hedge | +0.21 | 0.8 | +0.18 | +0.24 | -0.18 | +4.0% | -17.7% |
| Twice the spread | +0.26 | 1.0 | +0.31 | +0.27 | -0.03 | +5.1% | -17.5% |

- **It misses each bar.** The ratio, the t-statistic and the worst month all fail.
- **The gain comes from a few shares.** The mean trade gains 15.5%, but the median trade loses 2.9%. Five of 258 trades gained about 280% or more, and four lost more than 90%.
- **2026 lost 44.7%.** The loss is from many companies. Of 50 trades that closed or were open at the end, the median lost 19%, and eight lost more than 60%. We didn't find one cause.
- **Costs aren't the cause.** Before costs the ratio is only +0.38.

**A change before the run:** the first list of companies counted general long-term investments as cash. That let in a lender, `SLRC`. We removed that field before we computed any return. `SLRC` still passes on a few dates, because its filings put its loans in the field for cash and short-term investments. It is one of the 258 trades at most, so it doesn't change the result.

**What it means:** to trade below the cash isn't enough. The company must also stop its spending. A rule could wait for the announcement of a review of its options, or for a holder with more than 5% who asks for the cash. Those need the text of filings.

