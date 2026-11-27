# This project's edge cases

The `test-new-paths` skill reads this file. It lists the cases that this project's code meets.

Each of these that a change can meet needs a test:

- a project with no brand, and one with no X account.
- a project with no `papers/` or `posts/` folder.
- a project whose own templates take the place of the defaults.
- data with gaps, duplicate or out-of-order timestamps, and bars in different time zones. Also markets that never close, such as crypto, and markets with holidays.
- data that only point-in-time use makes correct: splits, dividends, delisted assets, revised economic series, and odds that move before an event starts.
- a strategy with no trades, one trade, only winning trades (no downside, so the Sortino ratio has no finite value), or only losing trades.
- returns in more than one currency, and a horizon that doesn't divide the data's period evenly, such as hourly data and a weekly evaluation.
- a negative or zero price, and an event that is void or cancelled, such as a postponed match.
- a tax regime whose rule changes with the holding period, or across a tax year.
