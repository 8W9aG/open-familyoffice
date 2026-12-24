# Country fund value: the cheapest third against five years ago, held a quarter

## In brief

- **Claim:** Country funds that are cheap against their price of five years ago beat the other country funds.
- **Rule:** At the start of each quarter, hold the 13 of the 39 country funds whose price is lowest against its mean of 5.5 to 4.5 years ago, in equal shares.
- **Result:** Sharpe +0.38 against buy and hold's +0.43 from 2001 to 2026, with a drawdown of 62% against 62%; candidate.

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

## The result

The test: `scripts/backtest.py country-etf-five-year-value`, on Yahoo's daily bars of the 39 funds from 2001-10-02 to 2026-12-18 (6,345 periods). The first scores need 5.5 years of history, so the run starts in 2001, with the 17 funds that are old enough to rank. Each of the other 22 funds joins the ranking 5.5 years after it lists. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | This unit, net | Buy and hold of the 39 | 1/N of the 39 |
| --- | --- | --- | --- |
| A year | +7.2% | +8.2% | +6.2% |
| Sharpe ratio | +0.38 | +0.43 | +0.33 |
| Largest drawdown | 62.1% | 61.9% | 62.8% |

**The verdict is candidate,** as the record gives it. The deflated Sharpe ratio is 0.971 over 1 trial, against the level of 0.95. But StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.009% a period, and the Sharpe ratio over bills is below the benchmark's. The drawdown of 62.1% is over the cap of 50%.

**The thesis is refuted.** The refutation was a Sharpe ratio at or below the benchmark's after costs and tax, and that is what the run shows. The cheapest third beat the 1/N reset each quarter (+0.38 against +0.33), but lost to buy and hold of the same funds (+0.43). Buy and hold lets the winners grow in the book, which is the opposite bet to value. So the run gives no evidence that cheap country funds beat dear ones on these funds.

- **After the source.** The split is the paper's sample end, 2011-07-31. Before it, the unit's Sharpe ratio was 0.57 against the benchmark's 0.68. After it, 0.40 against 0.39, with a mean excess of +0.002% a period. So the value bet lost in the span that the paper covered and was flat in the span after it. The paper's country value is book to market, so neither span tests the paper's own rule.
- **Costs are small.** The rule trades four times a year, and costs take 3% of the Sharpe ratio before costs.
- **Warnings.** The lower tail exponent is 2.44, so the kurtosis-based errors may not hold. The run covers the financial crisis and the Covid crash, but not LTCM and Russia. The benchmark's 22 later funds join it at their listings, not at the dates when the unit can first rank them, so the two books hold different sets for the first 5.5 years of each fund. The excess over `SPY` is negative.

## What it had to do without

- **Book to market.** The paper ranks country indices on the MSCI index's book to market. No registered dataset gives it, so the unit uses the five-year price ratio, which the paper uses only for commodities and, with prices, for currencies (`wanted`).
- **A short side.** The paper's factor is long-short. The unit holds only the cheapest third, so it keeps only part of the spread and all of the market's drawdown.
- **History before 1996.** The iShares country funds start in 1996. The paper's country sample starts in 1978.

## Literature issues opened

None. The source, [value-momentum-everywhere](../../docs/literature/value-momentum-everywhere.md), has a page in `docs/literature/`, and this run read no other source.
