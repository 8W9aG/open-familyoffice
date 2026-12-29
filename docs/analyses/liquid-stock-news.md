# Do earnings, news and peers move liquid stocks slowly? (2026-12-30)

The maintainer asked for ideas on stocks that anyone can trade. The search has tested unusual events, chart shapes and five price effects on such stocks. It hasn't used the dates of earnings reports, except on the S&P 100. The data of `filing-events.md` holds 173,000 of them.

## EQ1, fixed before the test

No return of these eight rules was computed before this section was committed. `filing-events.md` tested reports of all kinds with no regard to the price reaction, and found nothing.

- **Stocks:** each day, the 1,000 with the highest median dollar volume over 60 days, at a price of USD 5 or more. Stocks that later left the market are included.
- **Report:** a form 8-K with item 2.02. Its **reaction** is the stock's hedged return over three sessions: the filing's date, the session before and the session after. It is divided by the stock's own volatility over the 60 sessions before.
- **Expected report:** the date of a report plus 364 days. The rules never read the actual date in advance.
- **Peers:** the 20 stocks whose hedged returns had the highest correlation with the stock's over the last 252 sessions, set at each month's start.
- **Trade:** decided at a close, and made at the next open.
- **Hedge:** IWM and SPY, as in `filing-events.md`.
- **Book:** equal weights, 100% of the capital on each side. One stock has at most 5%.
- **Costs:** half of the fitted spread plus 5 basis points a trade, and 1% a year to borrow each short.

| Rule | Buys | Sells short | Holds |
| --- | --- | --- | --- |
| **Q1** drift | reactions in the top fifth of the past year's | the bottom fifth | 50 sessions |
| **Q2** before the report | each stock 5 sessions before its expected report | nothing but the hedge | to 1 session after it |
| **Q3** quiet reversal | the 5% that fell most in 5 sessions, with no 8-K in 7 | the 5% that rose most, with none | 5 sessions |
| **Q4** news goes on | the 5% that rose most in 5 sessions, with an 8-K in them | the 5% that fell most, with one | 21 sessions |
| **Q5** peers lead | the tenth whose peers rose most in 21 sessions | the tenth whose peers fell most | a month |
| **Q6** peers report first | expected to report within 15 sessions, and at least 3 peers' reports in the last 20 are in the top fifth on average | the bottom fifth | to 2 sessions after the expected date |
| **Q7** four reports | the tenth with the highest sum of its last 4 reactions | the lowest tenth | a month |
| **Q8** apart from its peers | the 5% that fell most against their peers in 5 sessions, with no 8-K in 7 | the 5% that rose most | 5 sessions |

- **Discovery, 2009 to 2017:** a rule goes on with a t-statistic of 2 or more after costs. The direction can't be turned round.
- **Confirmation, from 2018, one time:** a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023.
- **Then:** a pass joins the pool at a risk of 0.75% a year, and is built in the harness.

## Limits known before the test

- Most of these effects are published for older years, and may be weaker now.
- Eight rules at a t of 2 can give a false pass in discovery. The confirmation is there for that.
- The spreads are fitted and not quoted.
- The peers' reports are matched by returns and not by industry.
