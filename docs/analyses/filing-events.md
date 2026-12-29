# Which SEC filings do prices follow? (2026-12-30)

The search has tested one event at a time: rights offerings, new listings, reverse splits, tender offers, activists and insiders. Two of them pay, and both are sales of new shares. This page tests all kinds of filing at once. It finds effects in the years to 2017, and confirms them one time on the years from 2018.

## FE1, fixed before the test

No return after a filing of these kinds was computed before this section was committed, except for the events named above.

- **Companies:** each company in the SEC's insider data sets whose symbol has prices in the data of `shapes-that-predict.md`. That data holds stocks that later left the market.
- **Events:** each form type in the SEC's list of a company's filings, and each item of form 8-K as its own type. An amended form is its own type.
- **Stock on the day:** a price of USD 3 or more, a median dollar volume over 60 days of USD 1 million or more, and 60 sessions of history.
- **Trade:** at the close of the first session after the filing's date. The hold is 5, 21 or 63 sessions. A new event of the same type extends no hold and opens no second position.
- **Hedge:** IWM and SPY, with sizes from a regression on the last 252 sessions, set at each month's start, with none below zero.
- **Book:** each open position has 2% of the capital, or an equal share of 100% when more than 50 are open.
- **Costs:** half of the spread that `scripts/listing_spreads.py` fits, plus 5 basis points a trade for the commission. A short also pays 3% a year to borrow the stock in the first step.
- **Discovery, April 2008 to December 2017:** a type and a hold need 200 events in these years. The direction is the sign of the mean. It goes on only with a t-statistic of **3.5** or more after costs, because there may be a few hundred tests. For each type, only the hold with the highest t goes on, and at most the best five types.
- **Confirmation, from January 2018, one time:** a monthly Sharpe ratio of +0.6 or more, a t-statistic of 2 or more, and a ratio above 0 from 2023. The discovery's direction and hold are kept.
- **A short that passes** is then tested again with each stock's own fee, from its options, as LU3 was. It must still pass.
- **Then:** a pass joins the pool at a risk of 0.75% a year, and is built in the harness.

## Limits known before the test

- The filing's own reaction isn't earned, because the trade comes a session later.
- Many types are routine, such as quarterly reports. They show what the method gives with no news.
