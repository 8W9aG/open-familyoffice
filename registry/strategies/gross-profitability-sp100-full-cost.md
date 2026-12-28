# Hold the ten S&P 100 stocks with the highest gross profits, after their full cost of sales

A revision of [`gross-profitability-sp100`](gross-profitability-sp100.md), from #1886. The measure was fixed, and its plan was posted on the issue, before the one test.

## In brief

- **Claim:** S&P 100 stocks with the highest gross profits over total assets beat the whole universe, when the gross profit is after the full cost of sales.
- **Rule:** Each quarter, hold in equal shares the ten S&P 100 members with the highest annual gross profit over total assets, as filed by then.
- **Result:** Sharpe +0.72 against 1/N's +0.81 and buy-and-hold's +0.98 from 2009 to 2026, with a drawdown of 31% against buy-and-hold's 36%. The claim fails, and the verdict is candidate.

## Why a revision

The first strategy takes revenue less the `sec-xbrl` field `cogs`, which is the first cost concept that a company tags. For some companies that is only a part of the cost. UnitedHealth's `cogs` for 2025 is 50.7B, its products. Its medical costs of 314.0B have another tag. So its gross profit was 396.9B by the first measure, and it is 82.9B after the full cost. The first strategy held UNH in 67 of 68 quarters because of this error.

## The measure

The field `gross_profit` takes both of its parts from one filing and one fiscal year ([`gross_profit.py`](../../open_familyoffice/data/filings/gross_profit.py)):

- It is the gross profit that the company files, where there is one.
- Otherwise it is revenue less the full cost: the largest total that the filing tags, or goods plus services, plus the benefits that an insurer pays.
- A year has no value when its cost is only a part. That is so when the costs that the filing leaves unexplained are more than the cost of sales itself. FedEx tags only its bought transport as a cost of sales, so it has no value.

The field `gross_profit_complete` is 0 for a year without a value. The rule holds only a company whose newest year has one. Without this gate, the rule would set Starbucks' gross profit of 2016 against its assets of 2025.

## The exact rule

- Universe: the 140 tickers of the basket `sp100`. A ticker can be held only while it is a member of the S&P 100 as known then.
- Score: `filed(gross_profit)` over `filed(assets)`, each the latest as filed by then.
- Gate: `filed(gross_profit_complete)` above 0.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`, as in the first strategy.

## The result

`uv run python scripts/backtest.py gross-profitability-sp100-full-cost`, from 2009-10-02 to 2026-12-25 (4,335 periods): **`candidate`**. The deflated Sharpe ratio is 0.998 over the family's 2 trials, against the level of 0.95. This was the only run.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| gross-profitability-sp100-full-cost, net | +11.6% | +0.72 | −31.1% |
| 1/N of the universe | +13.8% | +0.81 | −38.1% |
| buy and hold | +17.8% | +0.98 | −36.2% |

- **The claim fails.** The Sharpe ratio is below 1/N's and buy-and-hold's. The `excess after costs and tax` check fails: the monthly Sharpe ratio trails the benchmark's by 0.07. StepM doesn't reject a zero alpha.
- **After the source.** To the end of 2013, the year of publication, the Sharpe ratio was +1.06 against the benchmark's +1.30. After it, the ratio was +0.75 against +1.01. The strategy trails in both parts.
- **Why the verdict is `candidate` anyway.** The verdict gates on the deflated Sharpe ratio of the excess over bills, which is high over a long, rising market. It doesn't need a lead over 1/N, so the label isn't an endorsement (#598).
- **Costs and exposure.** The costs over the whole test are 4.5% of the starting capital. The turnover is 0.55% a period, the mean gross exposure is 98%, and the strategy is in the market 99% of the time. The capital efficiency is 0.111 a year for each unit of exposure.

## Against the first strategy

On the 4,263 days that the two records share, this one makes 11.5% a year and the first one 13.2%. The Sharpe ratios over bills are +0.63 and +0.72. The difference in the mean return is −1.5% a year, with a Newey-West t-statistic of −0.9. So the data can't tell the two apart, and the correct measure is no better.

The names differ more than the returns. A count from the cached filings, at the start of each of 68 quarters, gives a mean of 6.5 names in common out of 10.

| ticker | quarters held, first strategy | quarters held, this one |
| --- | --- | --- |
| UNH | 67 | 0 |
| HAL | 31 | 0 |
| FDX | 29 | 0 |
| SBUX | 59 | 27 |
| TGT | 16 | 47 |
| LOW | 39 | 60 |
| WMT | 64 | 67 |
| HD | 55 | 67 |

So part of the first strategy's tie with 1/N may come from names that it held by an error, UNH above all.

## What it means

The gross profitability premium doesn't show among the largest US companies since 2009, and this no longer depends on a data fault. The book is mostly retailers and consumer brands. Its loading on the profitability factor (RMW) is +0.39, so it does hold profitable companies. Its alpha to the five factors and momentum is −1.2% a year, with a standard error of 1.9%.

A broad universe of small and mid-size stocks with filings could change this result. The source found the premium across the whole market, and the registry has no such universe.

## Limits

- The universe is survivor-biased (#830): some members that were delisted aren't in it.
- Some companies have a cost and no `revenue`, because they tag it with another concept: MRK, PFE and CPB in their early years, and TJX in all of them (#4661). They have no score for those years unless they file a gross profit.
- The test for a partial cost needs an operating income, total costs or income before tax. Without them, the cost counts as whole.
- Companies draw the line between cost of sales and overhead in different places. Starbucks' store wages are below the line, for example.

## Sources

- Novy-Marx (2013), "The other side of value: The gross profitability premium", *Journal of Financial Economics* 108(1), 1–28. The first strategy's write-up says what was read of it.
