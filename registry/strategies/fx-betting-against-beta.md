# Betting against beta in G10 currencies, quarterly

## The claim

Among seven currencies priced in US dollars, those with a low beta to the group's average move earn more for their risk than those with a high beta. A book that is long the low betas and short the high betas, with each side sized to the same beta, earns more than cash.

## The mechanism

Frazzini and Pedersen (2010, [review](../../docs/literature/betting-against-beta.md)) start from investors who can't borrow, or who face margin limits. An investor of that kind who wants more risk buys assets with a high beta. That demand raises the price of high-beta assets, and lowers their later return for each unit of risk. An investor who can borrow takes the other side.

For currencies, the shared risk is the dollar: all seven tend to rise together when the dollar falls. A manager who expects a weaker dollar, and who has a limit on position size, buys the currency that moves most with it. That manager loses to this book. The book's own risk is a funding squeeze, when betas move toward 1 and the hedge fails.

The mechanism is weaker here than in stocks. Currency forwards need little margin, so few currency traders are short of leverage.

## The sources

- **The main source.** Frazzini and Pedersen, "Betting against beta", NBER working paper 16601, December 2010. Its sample ends in 2009. The spec sets `sample_end: 2009` and `published: 2010`. Its currency factor has a Sharpe ratio of 0.31 before costs (Table IX), far below its 0.75 for US stocks.
- **What argues against it.** Novy-Marx and Velikov ([review](../../docs/literature/betting-against-betting-against-beta.md)) trace much of the stock result to small stocks and to the way it is built.
- **A related unit, known before this test.** `fx-illiquid-minus-liquid` holds the two most volatile of these seven currencies long and the two calmest short, each week. It earned slightly more than cash and was rejected. Volatility and beta are related, so that result counts against this thesis.

## What the dependency graph says

The reports on `CADUSD`, `USDCAD`, `USDCHF` and `EURUSD` say that the latest build has no usable edge into those pairs. The draw suggested five edges into `CHFUSD` and `JPYUSD` from the build as of 2020-01-01. Each says that one series leads one pair. This rule ranks pairs on how they move together, so it uses none of them. They neither support nor oppose it.

## The rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. A long position is long the foreign currency.
- **The market:** the equal-weighted average of the seven currencies' daily returns. The spec builds it as the product of the seven prices, whose daily return is about seven times that average.
- **Beta:** each currency's beta to that market over the last `window: 252` daily bars, the paper's one year. The grammar has no covariance, so the rule uses an identity. With `x` a currency's return and `P` the product's return, the variance of `x + P` less the variance of `x − P` is four times their covariance. So beta is 7/4 of that difference, over the variance of `P`. The seven betas average 1.
- **Weights:** at the start of each quarter, each currency is weighted by its beta rank's distance from the mean rank, as in the paper. The three lowest betas are long and the three highest short, with half of the book on each side. The middle rank gets nothing.
- **Beta hedge:** each position is then multiplied by 1 / (1 + beta). That is half of the inverse of the paper's shrunk beta, 0.5 + 0.5 × beta. So the two sides have the same shrunk beta, at about half the size of the paper's unit-beta sides.
- **Carry, costs and benchmark:** each pair earns or pays its three-month rate gap, and pays its spread and commission. The benchmark is cash.

This is one trial. The window, the shrinkage and the rank weights are the paper's. The quarterly step is the draw's: the paper rebalances each month. The paper adds five lagged days to its beta for assets that trade at different times. The seven pairs close at the same time, so this rule leaves the lags out.

## The result expected, and what refutes it

I expect a Sharpe ratio from −0.1 to 0.3 after costs, and a low volatility, because the beta hedge takes out most of the dollar's moves. The thesis is refuted if the mean return isn't above cash's over the full sample, or if it isn't above cash's after 2009.
