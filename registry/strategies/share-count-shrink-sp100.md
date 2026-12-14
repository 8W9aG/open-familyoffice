# Hold the third of the S&P 100 that shrank its diluted share count the most

Draw `draw-1214050907`: an explore draw for a quarterly strategy in the equities market. This thesis was written before any test.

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
