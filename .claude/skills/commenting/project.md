# This project's names

The `commenting` skill reads this file. It lists the project's technical names.

## Technical names

Use them exactly, with the meaning that the README and the docstrings give:

- The template's names: `project`, `config`, `page`, `section`, `paper`, `post`, `review`, `fragment`, `skill`, `brand`, `accent`.
- The research units:
  - `dataset`: a source of prices, odds or other data, used point in time.
  - `strategy`: a rule that turns data into positions or bets.
  - `portfolio`: a weighted pool of strategies.
  - `evaluation`: the record of how a strategy or a portfolio performed, and how far to trust it.
  - `paper trade`: a forward run with no real money.
  - `prelive`, `live` and `retired`: the status of a strategy or a portfolio. A prelive one is worked on, a live one is paper traded, and a retired one has stopped.
- The terms of an evaluation:
  - `market`: such as equities or prediction markets.
  - `venue`: an exchange, a bookmaker or a market operator.
  - `horizon`: quarterly, monthly, weekly, daily or hourly.
  - `fold`: one train and test split of a walk-forward test.
  - `cost model` and `tax regime`.
  - `tick`: one hourly run of the paper trader.

A metric keeps its usual name, such as `sortino`, `sharpe`, `max_drawdown` or `cvar`. Its docstring says which estimator it uses and over which period.
