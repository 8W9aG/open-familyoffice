# Do companies that trade below their cash gain? (2027-01-01)

A drug company's trial fails, and its share falls below the cash it still holds. Holders sell, because their reason to own it is gone. Then the company returns the cash, sells itself, or merges. A buyer below the cash gains if the company stops its spending soon enough.

Graham's rule of net current assets is the old form of this. The funds of Tang Capital and others now buy such drug companies for cash in public offers. We know both facts from before, and we read no result for this page.

We fix the rule here before any return. We saw only the names of the fields in the accounts.

## The rule, NC1

- **Accounts:** the last 10-K or 10-Q that the company filed before the day, and at most 200 days old. The day of use is the session after the filing date.
- **Net cash:** cash, short-term investments and long-term marketable securities, less all liabilities.
- **Company:** no more than 10% of its assets in revenue over the last reported period, which shows a company that has not started to sell. Its cash and investments are at least 60% of its assets.
- **Value:** the share's close times the shares on the cover of the filing. We correct the count for a later split.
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
