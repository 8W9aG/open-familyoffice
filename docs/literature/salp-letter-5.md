# Situational Awareness LP, Letter 5, Q3 2026

## Citation

Leopold Aschenbrenner and team, [Situational Awareness LP](https://situationalawarenesslp.com/), San Francisco, 24 November 2026.
The manager wrote this investor letter about its own fund. The public sources below provide no executable model or daily portfolio ledger.
The earlier essay, [Situational Awareness: The Decade Ahead](https://situational-awareness.ai/), dates from June 2024.

## Status

**planned**. #780 covers the wider series. #1089 asks when a margin constraint would force a portfolio to sell.

## Read

On 31 December 2026, models read the text of the 167-page letter, including the appendices and disclosures.
They checked the performance table and selected charts directly. Some chart labels did not survive text extraction.
This review uses public sources for factual details and keeps the letter private.
The press accounts describe the manager's figures. They provide no independent audit.

## Summary

Aschenbrenner argues that faster AI development will require more computing capacity, power and infrastructure.
The 2024 essay gives a public starting date for that view.
Letter 5 combines a technology forecast, investment cases and a retrospective on portfolio risk.
The manager describes how a reversal in AI stocks coincided with reduced liquidity and a reduction in leverage.

| Period | Public evidence |
| --- | --- |
| July 2026 | [Reuters](https://www.investing.com/news/stock-market-news/situational-awareness-portfolio-sinks-67-in-july-on-ai-stock-rout-letter-shows-4828944) reports a 67% decline and the removal of leverage. |
| Third quarter and first nine months of 2026 | [Bloomberg via Mint](https://www.livemint.com/market/situational-awareness-lost-65-in-wild-third-quarter-report-says-11795656909412.html) reports a 65% quarterly loss and an 88.5% gain through September, both after fees. |
| 30 September 2026 | The [SEC report](https://www.sec.gov/Archives/edgar/data/2045724/000093583626000610/xslForm13F_X02/primary_doc.xml) lists 23 entries worth $1,577,454,028 in total. It bears a 16 November signature. |

## Where the claims go beyond the evidence

**A forecast needs several tests.** Faster research can improve a product without raising revenue if competitors cut prices.
Revenue can rise while cash flow falls if suppliers demand commitments in advance.
Even a profitable business can disappoint investors who paid for faster growth.
I find the argument for testing these links separately stronger than any inference from a single fund return.

**The dates change the arithmetic.** My calculation uses the rounded net figures above.
A dollar grew to about $5.39 by June because $1.885 divided by 0.35 equals about $5.39.
That implies a first-half gain near 439%. A 65% loss then left $1.885 in September.
The July fall sits inside the quarter. Applying it again would count the loss twice.
A 67% fall requires a gain of about 203% from the low to regain the peak.

**Selection favors a memorable case.** The essay predates the results, but a researcher who chooses the manager today knows the outcome.
The essay supplies neither historical portfolio weights nor a trading rule.
A retrospective comparison cannot establish skill or isolate the effect of financing.

## Use in this repo

**Test the funding constraint.** The [LTCM case](when-genius-failed.md) shows how shrinking liquidity can force sales.
The [Kelly review](kelly-criterion.md) shows why long-run growth can coexist with large short-run losses.
A growth calculation assumes the investor can continue. A lender can end the trade early.
The leverage warning in `open_familyoffice/evaluation/harness_checks.py` reports the cap and financing cost.
For #1089, compare identical starting positions under a fixed exposure cap and a maintenance margin rule.
Let longs fall, shorts rise and volume shrink together. Record the first forced sale, price impact and remaining cash.

**Measure the path.** Use `max_drawdown` and `cvar` in `open_familyoffice/evaluation/stats/metrics.py` on daily returns.
Quarterly observations miss losses within a quarter. At 5%, eight quarters contribute just one observation to expected shortfall.
The function `capital_efficiency` also needs margin history. A holdings total cannot supply it.

**Treat a filing as a delayed signal.** The signature comes 47 calendar days after quarter end.
Use the actual filing date and the next-day availability rule in `registry/datasets/sec-13f-filer-sizes.yaml`.
The dataset records changes in reported weights. It cannot reconstruct the whole book.
The [SEC guidance](https://www.sec.gov/divisions/investment/13ffaq.htm) explains why shorts are absent.
Reportable options omit the terms needed to calculate exposure. Private assets and financing further separate the copy from the fund.
Compare a long-only copy with peers chosen before the test and a passive semiconductor fund. Include turnover, costs and delistings.

**Separate the forecasts.** For #5051, compare capability growth with a fixed historical pace and revenue growth with an unchanged annualized rate.
Record publication dates and use consistent definitions across firms.
The [Citrini review](outlook-2027-citrini.md) suggests a separate check on orders and cash generation.
Neither a faster benchmark nor a larger spending budget settles who earns the return.
