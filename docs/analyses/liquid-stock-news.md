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

## Result of EQ1: nothing goes on

Two data faults were repaired after a first run that gave no net numbers: missing spreads, and 1,101 opening prices more than 50% from the last close. The rules didn't change. The years are 2009 to 2017.

| Rule | After costs | t | Before costs | t |
| --- | --- | --- | --- | --- |
| Q1 drift | -0.44 | -1.3 | +0.37 | 1.1 |
| **Q2 before the report** | **+0.37** | **1.1** | **+1.25** | **3.8** |
| Q3 quiet reversal | -1.00 | -3.0 | +0.34 | 1.0 |
| Q4 news goes on | -0.20 | -0.6 | +0.64 | 1.9 |
| Q5 peers lead | -0.13 | -0.4 | +0.18 | 0.5 |
| Q6 peers report first | -0.08 | -0.2 | +0.81 | 2.4 |
| Q7 four reports | -0.06 | -0.2 | +0.16 | 0.5 |
| Q8 apart from its peers | -0.90 | -2.7 | +0.81 | 2.4 |

The years from 2018 weren't read.

## EQ2, fixed before its test

Q2 has a gain before costs that is too large for chance. So its 26,840 expected reports were split six ways, in the years to 2017 only. The gain is in the seven sessions around the report, with nothing on the days before and after them. It is also a habit of the stock: stocks that rose before their own past reports rise again. The top two fifths gained 36 basis points a report, with t of 3.8 and 4.0. A stock that fell in the week before gained more too.

**This is a choice made after seeing the discovery years.** Only the years from 2018 can prove it.

- **Q9:** as Q2, but only stocks whose own **past gain** is in the top two fifths. The past gain is the mean hedged return over the seven sessions to the one after the filing's date, over the last 4 to 8 reports. The fifths are those of the past year's expected reports.
- **Q10:** as Q9, and the stock's return in sessions 11 to 7 before the expected report, over its volatility, is in the lower half of the past year's.
- **Discovery:** a t-statistic of 2 or more after costs, on 2009 to 2017.
- **Confirmation, from 2018, one time:** a monthly Sharpe ratio of +0.6 or more, a t-statistic of **2.3** or more, because there are two rules, and a ratio above 0 from 2023.

## Result of EQ2: it passes discovery, and fails the confirmation

| Rule | 2009 to 2017, after costs | t | From 2018, after costs | t | Before costs from 2018 | t | From 2023 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Q9** | +0.91 | 2.7 | **+0.20** | **0.6** | +0.68 | 2.0 | +0.48 |
| **Q10** | +0.82 | 2.5 | **+0.02** | **0.1** | +0.51 | 1.5 | +0.05 |

- **Both fail.** The bar was +0.6 with a t of 2.3.
- **The gain got smaller, and the risk got larger.** Before costs, Q9 made 11.2% a year to 2017 and 7.5% a year after that. Its volatility went from 6.3% to 11.1%.
- **Costs take about 5% a year,** because Q9 trades 58 times its capital in a year. About 5 of the 8 basis points of a typical trade are the commission that this page assumes.
- **It isn't linked to the pool.** The correlation is +0.01.
- **The years from 2018 are now used** for this idea. A new version of it can't be proved on them.
- **What it means for the search:** all ten rules made money before costs to 2017, and seven of them lost money after costs. The next rules on liquid stocks must trade seldom.
