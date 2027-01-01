# Hold the third of the S&P 100 that shrank its diluted share count the most

Draw `draw-1214050907`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 members whose diluted share count fell the most over their last fiscal year beat 1/N of the universe.
- **Rule:** Each quarter, hold in equal shares the 33 S&P 100 members with the largest one-year fall in filed diluted shares.
- **Result:** Sharpe +0.84 against buy-and-hold's +0.95 from 2010 to 2026, with a drawdown of 39% against 36%; candidate.

## The claim

S&P 100 members whose diluted share count fell the most over their last fiscal year earn more afterwards than the whole universe. Each quarter, hold in equal shares the 33 members (about a third) with the largest fall in diluted shares, as filed by then. The Sharpe ratio of this book is above that of 1/N of the same universe, after costs and tax.

## The mechanism

A company that buys back its own shares tells the market that its managers think the shares are cheap, and it hands cash back that it would otherwise spend on projects with poor returns. Ikenberry, Lakonishok and Vermaelen (1995) report that the market underreacts to buyback announcements, so the price drifts up for years after them. A fall in the diluted share count is the result of buybacks net of new issues, such as stock pay and the shares of an acquisition. So it measures the buybacks that really happened, not only the ones announced. The other side is the firm that issues shares: it sells stock when its managers think the price is high. The investors who lose are those who buy the issuers' new shares, and those who sell to the firms that buy back.

## The sources

- The research report on AAPL, `docs/tickers/AAPL.md`, section 8, with `data_through: 2026-12-09`. This idea comes from that report. The report read AAPL's whole history, which includes a fall of 6.9% in its diluted shares from fiscal 2023 to fiscal 2026 (section 5). So the idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-09`, and the span after that day is the after-source check. That span is at most a few days, so this check will say little.
- Ikenberry, Lakonishok and Vermaelen (1995), "Market underreaction to open market share repurchases", *Journal of Financial Economics* 39(2–3), 181–208. Open literature issue #1368. The paper was not read for this thesis (an unattended run reads no web pages), so its sample end and its exact rule are not given here.
- No page in `docs/literature/` covers buybacks or net share issuance.

## What the dependency graph says

AAPL's report says that the latest build of the dependency graph has no usable edge for AAPL (section 4). The rule ranks members on their own filings, so it uses no edge of the graph, and none of the edges that the draw suggests (short-term rates to SMH, EFA and VNQ) bears on it.

## The exact rule

- Universe: the 140 tickers of `gross-profitability-sp100` (graham-defensive's members, with 17 departed members on Alpha Vantage's prices). A ticker can be held only while it is a member of the S&P 100 as known then.
- Share count: `filed(shares_diluted)`, the weighted-average diluted shares of the latest fiscal year in `sec-xbrl`, as filed by then. `Data.filed` puts each count on the closes' share basis, so a stock split does not look like an issue of shares.
- Score: 0 less the latest count over the count one fiscal year before (`lag` of 1 bar). So a fall of 5% scores above a fall of 1%, and a rise scores below zero.
- A member with fewer than two fiscal years of filed counts has no score and isn't held.
- Hold the 33 highest scores, long, in equal shares. Rebalance each quarter.
- Parameters: `holdings: 33`, `values_a_year: 1`.

## The result expected, and what refutes it

Expected: a fully invested book with a Sharpe ratio above 1/N's and a verdict better than `rejected`.

Refuted: a Sharpe ratio at or below 1/N's after costs and tax, or a verdict of `rejected`, or a fail of StepM. A risk: the firms that buy back the most among the largest companies include banks, oil majors and old consumer brands, while the big technology names that drove the index since 2010 also bought back. The write-up will say which names the book held most.

## The result

**Note, 2027-01-01 (#5136): rerun without the values that a company stopped filing, still a candidate.** The rule input `filed` gives no value once a field is more than 456 days older than the company's newest balance sheet. PM gave no diluted share count for some years before 2018. The rule held it on the old number. At the same date, the Sharpe ratio is +0.844, against +0.838 before. The return a year is +14.2%, against +14.1%, and the largest fall is 38.5%, against 38.4%. The DSR is 1.000, against 1.000. The numbers below are from the earlier runs.

The harness ran the spec from 2010-01-05 to 2026-12-11 (4,261 days), on one trial (`backtests/share-count-shrink-sp100.json`). The verdict is `candidate`.

| | A year | Sharpe | Max drawdown |
|---|---|---|---|
| This book, net | +13.5% | +0.81 | −39.1% |
| 1/N of the universe | +13.0% | +0.76 | −38.1% |
| Buy-and-hold | +17.1% | +0.94 | −36.2% |

- **Checks:** the look-ahead oracle was caught, and the deflated Sharpe ratio is 1.000 over one trial. StepM, at a family-wise error of 10%, does not reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.016% a day, so that check fails too. Costs were small: turnover is 0.5% a day.
- **Factors:** on the Fama–French five factors and momentum, the alpha is +0.9% a year with a standard error of 1.2%, so it is not told apart from zero. The book loads on value (HML +0.27) and profitability (RMW +0.15), with a market beta of 0.93. So most of what the fall in shares picks among the largest companies is value and profitable firms, which the factors already price.
- **After the source:** the report's `data_through` is 2026-12-09, which leaves only 2 days after it. That is under the 36 the check needs, so it says nothing.

**Did the thesis hold?** Only in part. The Sharpe ratio is above 1/N's (+0.81 against +0.76), as the thesis expected, and the verdict is better than `rejected`. But the thesis also named a fail of StepM as a refutation, and StepM fails: the lead over 1/N is small, and the book trails buy-and-hold by 3.6 points a year. So the thesis is refuted by its own test. Among the S&P 100 since 2010, the net fall in shares does not add a return that the market, value and profitability do not explain.

## What it had to do without

- **Buybacks themselves.** The fall in diluted shares is buybacks net of stock pay, acquisitions paid in shares, and the conversion of options. A firm that buys back much and pays much in stock ranks low. The source's event is the announcement of a buyback program, which `sec-xbrl` does not hold. Both are recorded under `wanted`.
- **Annual counts.** `shares_diluted` is the fiscal-year weighted average, so each member's score changes once a year, a few weeks after its 10-K. The draw's idea asked for the change over the last four quarters, which the dataset holds only as annual values.
- **The holdings.** The backtest record does not list the names held, so this write-up cannot say which members the book held most.
- **Survivorship.** The universe has 17 departed members on Alpha Vantage's prices, but not every past member, so a little survivorship bias remains in both this book and 1/N.

## Literature

Ikenberry, Lakonishok and Vermaelen (1995) already has the open literature issue #1368, so no new issue was opened. This run was unattended and read no web pages.
