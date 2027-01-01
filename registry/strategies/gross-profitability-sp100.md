# Hold the ten S&P 100 stocks with the highest gross profits over assets

Draw `draw-1204040255`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks with the highest gross profits over total assets beat the whole universe.
- **Rule:** Each quarter, hold in equal shares the ten S&P 100 members with the highest annual revenue less cost of goods sold, over total assets, as filed by then.
- **Result:** Sharpe +0.76 against buy-and-hold's +0.93 from 2010 to 2026, with a drawdown of 29% against 36%; candidate.

## The claim

Companies with high gross profits over total assets earn more afterwards than companies with low ones. Each quarter, hold in equal shares the ten S&P 100 members with the highest gross profitability, as filed by then. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source was published.

## The mechanism

Gross profit is revenue less the cost of goods sold. It is the cleanest measure of a firm's economic profit, because it comes before the items that accounting charges as costs but that are really investments: selling, general and administrative costs, research and development, and advertising. Net income subtracts these, so a firm that invests heavily in its future looks less profitable than it is. Investors who price on earnings or on book value pay too little for these firms. Profitable firms also tend to look expensive on book-to-market, so a value investor sells them to the investor who buys on gross profitability. The losers are the investors who hold low-margin firms because they look cheap.

## The sources

- Novy-Marx (2013), "The other side of value: The gross profitability premium", *Journal of Financial Economics* 108(1), 1–28. This is the main source. Its NBER abstract says that "profitability, as measured by gross profits-to-assets, has roughly the same power as book-to-market" in predicting the cross-section of average returns. Published: 2013, the year that NBER and the author's page give for the journal. It first appeared as NBER Working Paper 15940, dated April 2010. Its sample end wasn't read, so none is given here.
- The paper's text wasn't read either: the author's page links only to the publisher's paywalled copy. So the measure below, gross profits over total assets, is the measure that the abstract names, and its exact timing is this unit's own.
- Asness, Frazzini and Pedersen's "Quality minus junk" (`docs/literature/quality-minus-junk.md`) uses gross profits over assets as one of its profitability measures.

## The exact rule

- Universe: the 140 tickers of `asset-growth-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Gross profitability: the latest annual revenue (`filed(revenue)`) less the latest annual cost of goods sold (`filed(cogs)`), over total assets (`filed(assets)`), each as filed by then.
- A ticker that files no cost of goods sold, as most banks and insurers do, has no score and isn't held.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio above 1/N's and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. Among the largest companies, the high gross-profit firms are often large technology and consumer brands. Their run since 2010 may give the book a lead that comes from the sector, not from profitability. The write-up will say which names it held most.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. BKNG, FDX, INTU, SBUX and SLB last gave the cost of sales that this rule reads for years from 2017 to 2019. The rule still held them on that number, and the first four were in the last book. AAPL, HD, LOW and MO take their places there. At the same date, the Sharpe ratio is +0.763, against +0.781 before. The return a year is +12.6%, against +13.2%, and the largest fall is 29.2%, against 31.1%. The DSR is 0.999, against 0.999. The numbers below are from the earlier runs.

**Note, 2026-12-28 (#1886): the fault in the measure has a revision.** [`gross-profitability-sp100-full-cost`](gross-profitability-sp100-full-cost.md) ranks on the gross profit after the full cost of sales. It never holds UNH, HAL or FDX. Its Sharpe ratio is +0.72, below 1/N's +0.81. This strategy keeps its first measure, because the live portfolio `eight-sources-equal-risk` holds it. The maintainer decided on 2026-12-28 to keep it there and let the paper trade run on (#4663).

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 3.8% of the starting capital, against 31.4% before. The Sharpe ratio is +0.76, against +0.75, and the return a year is 14.0%, against 13.8%. Buy-and-hold has a Sharpe ratio of +0.83. The DSR is 0.999 over 1 trial, against 0.999. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py gross-profitability-sp100`, from 2010-01-05 to 2026-12-03 (4,255 periods): **`candidate`**. The deflated Sharpe ratio is 0.999 over 1 trial, against the level of 0.95.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| gross-profitability-sp100, net | +13.8% | +0.75 | −31.1% |
| 1/N of the universe | +12.3% | +0.74 | −38.2% |
| buy and hold | +16.8% | +0.84 | −30.6% |

- **The thesis didn't hold.** Its Sharpe ratio was 0.748 against 1/N's 0.745. That difference is far too small to be a lead. The mean excess over the benchmark after costs and tax was −0.014% a period, so the `excess after costs and tax` check failed. StepM doesn't reject a zero alpha at a family-wise error of 10%. The `competitor` warning says that it also trailed SPY.
- **After the source.** The harness split the record at 2013-12-31, the end of the year of publication. Before the split, the Sharpe ratio was +1.09 against the benchmark's +1.04 (1,005 periods). After it, the Sharpe ratio was +0.77 against the benchmark's +0.89 (3,250 periods), so the `after the source` check failed. The small lead was all before publication, and it was gone after.
- **Why the verdict is `candidate` anyway.** The verdict gates on the deflated Sharpe ratio of the unit's excess over bills. That ratio is high over a long, rising market, and it doesn't need a lead over 1/N. So the label passes a unit whose claim is refuted. The label isn't an endorsement (#598).
- **The reading.** The book was invested all the time, with a beta of 0.77 to the benchmark. It turned over 0.5% a period, and costs took 11% of its Sharpe ratio. It had a drawdown 7 points smaller than 1/N's, for about the same Sharpe ratio.
- **The names it held.** A count from the cached filings, on the first trading days of the 68 quarters, gives these names most often: UNH in 67 books, WMT in 66, SBUX in 59, HD in 58, NKE in 54, LOW in 45 and PM in 43. These are mostly retailers and consumer brands, not technology companies, so the sector risk in the thesis didn't happen. In the first quarters of 2010, only 5 members had all three fields filed, so the book held 5 names.
- **A fault in the measure.** For some service companies, the `cogs` field is only a part of their costs, because the first XBRL concept that they file covers only that part. UNH's `cogs` was its cost of products sold, 33.7B against revenue of 324.2B, so its score was 1.03 when its true gross margin is small. FDX and HAL had the same fault. So UNH, the name it held most, was held because of a data error. This is #1886. A revision should wait for that fix.

## What it did without

- The paper's own text. Only the NBER abstract was read, so the exact measure, its timing and the sample end aren't the paper's (#1885). The rule is revenue less cost of goods sold, over total assets.
- A correct cost of goods sold for service companies (#1886).
- History before 2010. XBRL filing began in about 2009, and the first books held only 5 names.
- The universe is survivor-biased (#830): members that were delisted or whose symbol now names another company aren't in it. The `wanted` entry names the data for this gap.
- Small companies. The registry has no broad universe of small US stocks with filings, so the effect was tested only among the largest.

## Literature issues

- Novy-Marx (2013), in #1885.
