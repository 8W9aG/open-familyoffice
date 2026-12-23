# Nasdaq-100 futures against S&P 500 futures, by last year's winner

## The claim

Of the Nasdaq-100 and S&P 500 futures, the one with the higher return over the past 12 months, with the most recent month left out, earns more than the other in the next week. So a book that is long the winner and short the loser, at equal value, earns more than bills after costs.

## The mechanism

The two indexes share most of their large companies, so a long and a short position cancel most of the market. What is left is mainly technology and growth companies against banks, energy and other sectors. News on that split arrives slowly: earnings, spending on new technology and the discount rate move over quarters. Investors who react slowly to it, and funds that move money between growth and value after the returns, push the ratio of the two indexes the same way for months. Who loses: investors who rebalance from the winner to the loser too early, and those who hold the lagging index and update late.

The trade can also fail for a known reason. Momentum loses when a long trend turns sharply, as at the end of the dot-com bubble. The `NQ` contract also has a beta above 1 to the market, so the book is long the market while `NQ` leads, and short it while `ES` leads.

## The sources

- **Main source:** Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere" (`docs/literature/value-momentum-everywhere.md`). Its data end in July 2011, and it was published in June 2013. It ranks 18 developed countries' index futures on the past 12 months' return with the most recent month skipped, and reports a gross Sharpe ratio of 0.63 for that factor. This unit moves the rule to two indexes of one country, which the paper did not test.
- **Also:** Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum" (`docs/literature/time-series-momentum.md`), whose persistence lasts from 1 to 12 months.
- **Related units:** the `time-series-momentum-futures-*` units hold each future on its own trend, and the `futures-risk-parity-*` units hold both long. `nasdaq-futures-after-oil-falls` and `nasdaq-futures-leveraged-funds-short` trade `NQ` alone. No unit trades `NQ` against `ES`.
- `docs/tickers/NQ.md` (`data_through: 2026-12-10`) was read before this thesis. Its section 4 gives the yearly returns of `NQ` and `SPY`, which show that `NQ` led in most years after 2008. So this thesis carries some hindsight. The rule and its window come from the paper, not from the report.
- This unattended run read no outside page.

## What the dependency graph says

The thesis rests on no graph edge. The report on `NQ` says that the latest build has no usable edge for it, and `ES` has no report. The draw's suggested edges go into `6E`, `MGC` and `HE`, so they do not bear on this rule.

## The exact rule

- Tickers: `NQ` and `ES`, Yahoo's continuous front months, back-adjusted by ratio at each roll.
- Each week, score each future by its return over 231 weekday bars, read 21 bars back: `lag(return(price(weekdays), formation), skip)`. That is the past 252 bars less the last 21.
- Hold the future with the higher score long and the other short, each at half of the book.
- Parameters: `formation: 231`, `skip: 21`, `one: 1`. They are the paper's 12 months less one, in trading days. No value was searched.
- Benchmark: cash (the three-month bill rate), because the book is long-short.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills between 0 and 0.3, with few trades, because a 12-month rank of two indexes changes rarely. One pair has no breadth, so the paper's 0.63 from 18 indexes is out of reach, and the deflated Sharpe ratio is likely to fail.

Refuted if the net Sharpe ratio is not above zero, or if the rule fails the deflated Sharpe ratio. The span after July 2011 is out of the source's sample. If the mean excess over bills is not above zero there, the edge did not last.
