# Does Simple Pairs Trading Still Work?

**Citation.** Binh Do (Monash University) and Robert Faff (University of Queensland). "Does Simple Pairs Trading Still Work?" *Financial Analysts Journal* 66(4), July/August 2010, pp. 83–95. [doi.org/10.2469/faj.v66.n4.1](https://doi.org/10.2469/faj.v66.n4.1). No code. The data are CRSP daily returns, Compustat report dates and I/B/E/S estimate dates. The article states no funding. A sequel on trading costs, Do and Faff (2012), *Journal of Financial Research* 35(2), is not reviewed here.

**Status.** **Planned.** #425's pairs strategy comes from Gatev, Goetzmann and Rouwenhorst (`pairs-trading.md`, #403). This article extends their rule to June 2009, and says what that strategy should fix in advance. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the publisher's PDF, 13 pages, which the maintainer supplied on the issue. I read the whole text, Table 1 and the notes with `pdftotext`. The text layer scrambles Tables 2–7, so I took their numbers only where the text states them. The copy is not in the repo.

## Summary

**Claim.** The simple distance rule for pairs of stocks kept earning after 1997, but less and less. Its profits came back in the bear markets of 2000–2002 and 2007–2009. Most of the decline is pairs that diverge and never converge, not faster arbitrage. Matching pairs within an industry, and preferring pairs whose spread crossed zero often, improves the profit.

**Method.**

- **The rule (GGR's).** For each CRSP ordinary share, find the partner with the smallest sum of squared differences between their normalised total-return prices over 12 months. Trade the top 20 pairs for the next 6 months. Open $1 long and $1 short when the spread exceeds two standard deviations of its formation spread, and close at the next crossing. A new cohort starts each month, so six run at once.
- **Trades.** On the day of the signal, or one day after, to remove the bid–ask bounce.
- **Data.** CRSP daily, July 1962 to June 2009. Stocks with any day of missing data are dropped, and pairs of share classes of one firm are excluded.
- **Returns.** On all the pairs' capital, or on the capital of the pairs that traded, monthly, in excess of the risk-free rate. The t-statistics use Newey–West errors with six lags.
- **Diagnosis.** Pairs fall into four groups: never traded, opened but never converged, one round trip, several round trips. A decomposition splits the change in return between groups into an "arbitrage risk" part and a "market efficiency" part.

**Findings, as the source reports them.** Top 20 pairs, one day's delay, return on the capital of pairs that traded, monthly excess return (Table 1).

| Period | Mean | t | Share of months below 0 |
| --- | --- | --- | --- |
| 1962–1988 | 0.86% | 8.51 | 11% |
| 1989–2002 | 0.37% | 2.99 | 32% |
| 2003–2009 | 0.24% | 2.73 | 47% |
| 1962–2009 | 0.62% | 8.31 | 22% |

| Setting | Number | Value |
| --- | --- | --- |
| Bear market, 2000–2002 | mean a month | 0.92% |
| Bear market, July 2007 to June 2009 | mean a month | 0.71% |
| 2003–2007, between them | mean a month | 0.02% |
| Pairs that open and never converge | share, 1962–1988 then 1989–2002 | 26%, then 39% |
| The decline from 1962–1988 to 1989–2002 | share due to arbitrage risk | 71% (36 of 51 bp) |
| Days to close a single round trip | 1962–1988, 1989–2002, 2003–2009 | 34, 36.75, 38.35 |
| Within an industry, full sample | mean a month: utilities, financials, transport, industrials | 0.64%, 0.75%, 0.50%, 0.46% |
| Utilities, financials, most zero crossings among the 50 closest pairs | mean a month | 0.70%, 0.78% |
| Banks, the same refinement | mean a month | 0.84%, against 0.62% for the plain rule |

The distance measure itself did not separate pairs that converged from pairs that did not. Its average was about 0.14–0.16 in every group.

## Where the claims go beyond the evidence

**No trading costs.** Every return here is before costs. A strategy that opens and closes pairs within weeks, at 0.24% a month after 2002, may earn nothing after costs. The authors leave costs to their 2012 sequel.

**The refinements are chosen on the same sample.** Industry matching, the top 50 by distance, the 20 with most zero crossings and the bank subset are all tested over 1962–2009. Several results are "unreported". Each is one more trial on the data it is judged on. The paper does not hold any period out to test them.

**The bear-market results rest on two episodes.** Two periods of strong returns support the claim that pairs trading does well in turmoil. The authors also report higher volatility in those periods.

**The decomposition's split is an assumption.** It treats all of group 2's change as arbitrage risk, and assumes that risk affects the other groups evenly. The 71% follows from that choice.

**Survivorship in the rule's data.** Stocks with any missing day are dropped at formation. Delisted stocks are closed on delisting, which keeps their losses in.

## Use in this repo

**Fix the rule before the test.** #425's pairs strategy should state its rule before any backtest. That is the formation and trading windows (12 and 6 months), the number of pairs (20) and the trigger (two standard deviations). It is also the one-day delay, and whether pairs must share an industry. Each of the article's refinements is a separate trial in the ledger (#7). None is a free improvement.

**Expect little after 2002, and measure it after costs.** The plain rule's mean fell to 0.24% a month, before costs, with 47% of months negative. Costs (#9) decide whether anything is left. The verdict should be read as a test of whether the edge survived publication (`strategy-decay.md`, #65).

**Report divergence, not only returns.** The share of pairs that open and never converge explains the decline. A tearsheet line for that share, by period, would show whether a live version is failing the same way.

**The data must keep the losers.** CRSP keeps delisted stocks. Yahoo Finance mostly does not, and a pair whose stock delisted is a likely loss. #425's universe must keep delisted names, or the backtest overstates the rule.

**Industry data.** Matching within an industry needs a point-in-time industry code. SEC EDGAR gives each filer's SIC code as now, not as it was. That limit should be stated if #425 uses industry matching.
