# Country fund value: the cheapest third against five years ago, held a quarter

## The claim

A country equity fund whose price is far below its level of five years ago tends to earn more over the next quarter than one whose price is far above it. So at the start of each quarter, rank the 39 registered single-country equity funds on Asness, Moskowitz and Pedersen's five-year value measure, hold the cheapest third long in equal shares, and beat 1/N of the same 39 funds after costs and tax.

## The mechanism

Investors extrapolate a country's long run of good or bad returns. They pay too much for markets that have risen for years and sell markets that have fallen for years too cheaply, so country index returns revert over horizons of three to five years. The value premium may also be pay for a risk that value strategies share across asset classes, which Asness, Moskowitz and Pedersen find. The losers are the investors who buy a country after a long rise and sell it after a long fall.

## The sources

- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. The sample ends in July 2011 (`sample_end: 2011-07-31`), and the paper was published in 2013. For country indices the paper measures value as the MSCI index's book to market. The review says that no free dataset gives a country's book to market. So this unit takes the paper's own measure for asset classes with no book value: the log of the average price 4.5 to 5.5 years ago over today's price, which the paper uses for commodities, and in a five-year form for currencies. Table I gives country index value a Sharpe ratio of 0.60, gross of costs, for the long-short factor.
- `commodity-value` applies the same measure to eight futures (rejected). It is a different universe, and so a different family.

## What the dependency graph says

The latest build has no usable edge for the country funds that have a report: `docs/tickers/EIDO.md`, `EWG.md` and `EWH.md`, section 4. The draw suggested edges from the build of 2020-01-01, such as `EWW -> EWO` at lag 1 and `TXN -> EWD` at lag 3, all daily. They predict days ahead, not a quarter, so the rule uses none of them.

## The exact rule

- Tickers: the 39 single-country equity funds of `country-etf-momentum-12-1`, from Yahoo.
- Horizon: quarterly.
- Score: `ratio(mean(lag(price, near), window), price)`, with `near: 1134` daily bars (4.5 years) and `window: 252` (1 year). That is the mean price from 5.5 to 4.5 years ago over today's. The paper takes the log, which doesn't change the ranking. A higher score is a cheaper fund.
- Sizing: the 13 best scores long, a third of the universe (`side: long`, `top: holdings`, `holdings: 13`), equal weights, gross 1. A fund with less than 5.5 years of history has no score and is not held.
- Benchmark: the default, 1/N of the 39 funds.

## The result expected, and what refutes it

Expected: a return a little above 1/N's, with a Sharpe ratio a little higher, because the cheapest third holds a share of the long-short premium. The paper's 0.60 is gross, long-short, and on book to market, so the long-only third should keep much less of it.

Refuted if the Sharpe ratio after costs and tax is at or below 1/N's, or if the deflated Sharpe ratio is below the harness's level. The span after 2011-07-31 is out of sample for the source. If the strategy beats 1/N only before that date, the source's edge did not hold after it.
