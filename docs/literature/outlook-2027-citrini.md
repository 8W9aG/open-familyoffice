# 27 Trades for 2027

## Citation

Citrini, Citrini Research, [27 Trades for 2027 — New Trades for a New Year](https://www.citriniresearch.com/p/27-trades-for-2027), 20 December 2026.
The fourth annual note links to Citrindex baskets. The public text gives no code, complete historical holdings or funding statement.

## Status

**planned**. #5051 can compare the first theme with a passive portfolio and track a separate cost forecast for 2028.

## Read

On 31 December 2026, a model read the supplied PDF and checked the public article against it.
This page draws only on the public introduction, retrospective, macro outlook, AI discussion and first trade.
The model read those sections directly. It did not obtain the underlying basket history or check proprietary estimates.

## Summary

Citrini expects cheaper computing to help firms that already reach customers.
Builders can still spend heavily on existing projects while fewer new projects reduce orders for chip suppliers.
The note compares company disclosures, spending estimates and past basket returns.
It asks who captures the savings when creators can produce more games and advertising for the same budget.
Unity supplies tools and Roblox distributes games. Both could benefit if creators keep using their platforms.

| Setting | What Citrini reports |
| --- | --- |
| US nonfinancial companies since the end of 2019 | Value added rose 57%, pay rose 45% and pretax profit rose 130%. |
| Amazon, Alphabet, Meta, Microsoft and Oracle in 2028 | Spending estimates imply annual depreciation near $400 billion in total. |
| Illustrative day for a computing cluster | Customers use eight hours and research uses sixteen. The cost split can obscure the cost of meeting peak demand. |
| Skai advertisers in 2026 | Paid search impressions fell 6% in Q2 and 3% in Q3. |
| Previous annual list | Citrini counts 33 ideas and reports that the median beat the index. Two event baskets peaked near their events. |

## Where the claims go beyond the evidence

**More output may bring lower prices.** A creator can publish more games while spending less per game on tools.
A fall in search impressions cannot tell us where advertisers spent the money.
Compare platform revenue per user and margins alongside the volume of content.

**The cost forecast needs a common definition.** Useful lives and the date equipment enters service affect depreciation.
A rise in depreciation alone cannot show that an investment lost money.
Compare growth in operating cash flow with the cash cost of expansion.

**Timing affects the result.** Citrini acknowledges both an early exit from chip shares and a period of weak relative returns.
An investor cannot select each event's peak in advance.
The median across overlapping baskets gives neither a portfolio return nor an estimate of uncertainty.
The comparison lacks a random basket baseline and a correction for testing many ideas.

## Use in this repo

**Separate adoption from performance.** For #5051, freeze the public examples and the comparison group before measuring 2027 returns.
As a transparent proxy, give Unity and Roblox equal initial weights.
Compare their dollar total return with a passive gaming fund and random pairs from its initial holdings.
Use the final 2026 close through the final 2027 close. Include costs and delistings.
Report each contribution and any missing history. This proxy cannot reproduce the publisher's basket.

**Keep the later forecast separate.** Use annual depreciation, capital spending and operating cash flow in `registry/datasets/sec-xbrl.yaml`.
Read each filing from the next day. Check fiscal periods and separate amortization before summing the five firms.
Flag any missing split. Compare the 2028 sum with both the forecast and the last available annual sum at publication.
Project starts require separate dated records. Annual spending cannot stand in for them.

**Score only what the author specifies.** The note gives no event probability for the rotation.
Keep that view out of `open_familyoffice/scoring.py`. The comparison leaves the decision rule unchanged.
