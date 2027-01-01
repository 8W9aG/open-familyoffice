# Hold the ten S&P 100 stocks with the lowest accruals

Draw `draw-1209135541`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks whose earnings come mostly from cash, not accruals, beat the whole universe.
- **Rule:** Each quarter, hold in equal shares the ten S&P 100 members with the highest annual cash from operations less net income, over total assets, as filed by then.
- **Result:** Sharpe +1.05 against buy-and-hold's +0.96 from 2009 to 2026, with a drawdown of 36% against 36%; candidate.

## The claim

Companies whose earnings come mostly from cash, not from accruals, earn more afterwards than companies whose earnings come mostly from accruals. Each quarter, hold in equal shares the ten S&P 100 members with the lowest accruals over total assets, as filed by then. The Sharpe ratio of this book is above that of 1/N of the universe, and it keeps that lead after the main source was published.

## The mechanism

Earnings are cash from operations plus accruals. Accruals, such as a rise in receivables or inventory, are estimates, and they reverse. So earnings that come from accruals persist less than earnings that come from cash. Investors who price on the earnings number alone treat both parts the same. They pay too much for firms with high accruals and too little for firms with low accruals, and they are surprised when the accruals reverse in later earnings. The losers are the investors who buy on reported earnings without reading the cash flow statement.

There is a reason to expect a weak result. The S&P 100 is the most followed set of stocks, and its analysts read cash flow statements. The anomaly has been public since 1996, and later work reports that it weakened after that.

## The sources

- Sloan (1996), "Do Stock Prices Fully Reflect Information in Accruals and Cash Flows about Future Earnings?", *The Accounting Review* 71(3) (DOI 10.2308/tar-9608042309). This is the main source. Published: July 1996, the date that Crossref gives. The paper's text wasn't read: JSTOR refused the automated read, and no open copy was found. So its sample end isn't given here.
- Because the paper wasn't read, the measure below is the cash-flow form of accruals, net income less cash from operations. Its scaling by total assets at the latest filing, and its timing, are this unit's own.
- `piotroski-f-score-sp100` uses one accrual test, cash from operations above net income, as one of its nine signals. This unit uses that measure alone, as a rank and not as a pass or fail.

## The exact rule

- Universe: the 140 tickers of `asset-growth-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Score: the latest annual cash from operations (`filed(operating_cash_flow)`) less the latest annual net income (`filed(net_income)`), over total assets (`filed(assets)`), each as filed by then. A high score is low accruals.
- A ticker with any of the three fields missing has no score and isn't held.
- Hold the 10 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 10`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio a little above 1/N's and a verdict better than `rejected`. The edge may be small, because the anomaly is old and the universe is the largest stocks.

Refuted: a Sharpe ratio at or below 1/N's, or a verdict of `rejected`. Low accruals in this universe can also mean heavy depreciation, as in telecoms, utilities and energy. The write-up will say which names it held most, so that a sector lead isn't read as the accrual effect.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. BKNG's net income ended in 2015, and TGT and TMO gave none for several years. The rule held them on the old number, and now it doesn't. At the same date, the Sharpe ratio is +1.048, against +1.014 before. The return a year is +22.6%, against +21.9%, and the largest fall is 35.6%, against 34.4%. The DSR is 1.000, against 1.000. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py accruals-sp100`, from 2009-10-02 to 2026-12-08 (4,322 periods): **`paper trade`**. The deflated Sharpe ratio is 1.000 over 1 trial, against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%.

| | a year | Sharpe | max drawdown |
| --- | --- | --- | --- |
| accruals-sp100, net | +22.3% | +0.99 | −32.3% |
| buy and hold of the universe | +17.6% | +0.86 | −30.8% |
| 1/N of the universe | +13.9% | +0.74 | −38.1% |

- **The thesis held, but weakly.** The Sharpe ratio was +0.99, against 1/N's +0.74 and buy-and-hold's +0.86. The mean excess over the benchmark after costs and tax was positive, so that check passed. But the lead in the daily Sharpe ratio was 0.008, with a standard error of 0.011. So the lead is less than one standard error, and it can be chance.
- **After the source.** The whole test is after Sloan's publication in July 1996, because XBRL filings start in 2009. So the `after the source` check has no period before the split. After it, the Sharpe ratio was +1.06 against the benchmark's +0.94 on the in-market periods. This test can't say whether the effect weakened after publication. It can say only that some of it was there from 2009 to 2026.
- **The factors.** Against Fama and French's five factors and momentum, the alpha was +8.5% a year, with a standard error of 3.0%. The loadings were 0.97 on the market, −0.12 on size, −0.17 on momentum, and near zero on profitability (+0.01) and investment (+0.05). The negative momentum loading means the book often held stocks that had fallen, so the alpha isn't momentum.
- **The reading.** The book was invested all the time, with a beta of 0.83 to the benchmark. It turned over 0.8% a period. Its drawdown was about that of buy-and-hold, and 6 points smaller than 1/N's.
- **The names it held.** A count from the cached filings and memberships, on the first days of the 69 quarters, gives these names most often: AMZN in 57 books, COP in 35, META in 33, INTC in 28, OXY in 27, VZ in 24, BKNG in 23 and UPS in 22. These are two groups. Energy and telecom firms (COP, OXY, VZ, DVN) have large depreciation and depletion, which the thesis expected. Large technology firms (AMZN, META) have large depreciation and stock-based pay, which are non-cash charges, so their cash from operations is far above their net income. So a part of the lead may come from these firms' run since 2010, not from the accrual effect. A score that leaves out depreciation would test this.
- **The first quarters.** On 2009-10-02, only 1 member had all three fields filed, and on 2010-01-04 only 5. From 2010-04 the book held its full 10 names.
- **Two share classes.** GOOG and GOOGL are both in the universe, so the book can hold Alphabet twice. A count shows that this happened in some quarters, such as 2018-01. It is a small fault of the universe, not of this rule.

## What it did without

- The paper's own text. JSTOR refused the automated read and no open copy was found, so the exact measure, its scaling and the sample end aren't the paper's (#2390). The rule uses the cash-flow form of accruals: net income less cash from operations, over total assets.
- Working-capital accruals. The registry's XBRL fields have no change in receivables, inventory or payables, so the score includes depreciation and stock-based pay. A revision that adds back depreciation (`filed(depreciation)`) would come closer to working-capital accruals. It would be a new trial in this family.
- History before 2009. XBRL filing began in about 2009, so the test has no period before the source.
- The universe is survivor-biased (#830): members that were delisted or whose symbol now names another company aren't in it. The `wanted` entry names the data for this gap.
- Small companies. The registry has no broad universe of small US stocks with filings, so the effect was tested only among the largest.

## Literature issues

- Sloan (1996), in #2390.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio trails its benchmark's by 0.0016 a period, and its mean excess is +0.000079 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "paper trade" to "candidate".

## Note, 2026-12-15: protocol version 12

Protocol 12 (#3123) changes only the position check of discrete event runs, so it does not change this rule. On its rerun under protocol 12, the rule's Sharpe ratio after tax beats its benchmark's by 0.0013 a period, against a gap of -0.0016 in the record of 13 December. Its mean excess is 0.000105 a period. Its returns are the same as before up to 9 December. The verdict moves from "candidate" to "paper trade". #3174 checks why the gap changed sign.
