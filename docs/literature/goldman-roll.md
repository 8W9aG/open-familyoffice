# Limits to Arbitrage and Commodity Index Investment: Front-Running the Goldman Roll

**Citation.** Yiqun Mou. "Limits to Arbitrage and Commodity Index Investment: Front-Running the Goldman Roll". Working paper, Columbia University, [SSRN 1716841](https://papers.ssrn.com/abstract=1716841), dated 19 November 2010 and revised 17 July 2011. The same paper is Chapter 1 of Mou's PhD thesis, *Limits to Arbitrage and Commodity Index Investment* (Columbia University, 2011, advisor Michael S. Johannes), open on [Columbia Academic Commons](https://academiccommons.columbia.edu/doi/10.7916/D8H41ZDD).

**Status.** **Planned.** The futures data (#221) and the registry's `roll` field need a rule for rolling a continuous series. The paper shows that the main index window, business days 5 to 9 of each month, moved calendar spreads in 2000–2010. A backtest that rolls inside that window pays the spread move, and one that rolls before it may earn some of it. Either way, it must charge the spread's cost at each roll.

**Read.** Read on 2026-11-28. SSRN refused a plain request (HTTP 403). So I read the thesis PDF from Columbia Academic Commons with `pdftotext`, 136 pages, of which the paper is Chapter 1, about 50 pages. I read its abstract, introduction and the Goldman roll (Section 3.1). I also read the strategies and their results (Section 4.2, Tables 4.2 and 4.3) and the cost estimates (Section 4.4). I read the limits to arbitrage (Section 4.3) only in outline. The SSRN version may differ.

## Summary

**Claim.** "The price impact due to this rolling activity is both statistically and economically significant." Two strategies that trade ahead of the roll "yielded excess returns with positive skewness". Their annual Sharpe ratios were "as high as 4.4 in the period January 2000 to March 2010". Index investors "forwent on average 3.6% annual return".

**Method.**

- **The roll.** "The SP-GSCI starts on the fifth business day of the month, and ends on the ninth business day", rolling 20% of its positions each day. The DJ-UBSCI rolls from the sixth to the tenth. Energy rolls every month in the SP-GSCI, agriculture "4 or 5 times a year", livestock 6 to 8 times, and gold and silver 5 times.
- **The trade.** A calendar spread: short the contract the index holds, and long the one it rolls into, then unwind during the index's own roll. Strategy 1 builds the spread 10 to 6 business days before the roll, and Strategy 2 builds it 5 to 1 days before. Each builds and unwinds 20% a day.
- **The return.** The change in the spread, divided by the average of the two prices, "fully collateralized", so with no added exposure. Months with no roll for a commodity earn zero.
- **Data.** Daily futures prices of 19 index commodities from the Commodity Research Bureau (CRB), January 1980 to March 2010. The portfolios are equal-weighted by sector: agriculture, energy, livestock and metals, and the total.

**Findings, as the source reports them.**

| Portfolio, Strategy 1 | Mean monthly excess return, 1980–1999 | 2000–2010 | Monthly Sharpe ratio, 2000–2010 |
| --- | --- | --- | --- |
| Agriculture | 0.13% | 0.23% | 0.32 |
| Energy | −0.006% | 0.37% | 0.64 |
| Livestock | 0.12% | 0.42% | 0.48 |
| Metals | −0.03% | 0.033% | 0.55 |
| Total | 0.06% | 0.31% | 0.79 |

Table 4.3 annualises the 2000–2010 returns in two ways. Annualised by month, Strategy 1 earns 3.71% a year on the total portfolio, with a Sharpe ratio of 2.75. Annualised by trading days, the Sharpe ratios run from 1.16 to 4.39. The estimated loss to index investors was "$26 billion over the period 2000 to 2009". The paper compares it with management fees of "about $5 billion".

## Where the claims go beyond the evidence

**The 4.4 is a choice of scale.** The abstract's "as high as 4.4" is Strategy 2 on metals, annualised over the days the strategy holds a position (Panel B of Table 4.3). That portfolio earned 1.29% a year. Annualised by calendar month, the same strategies' Sharpe ratios run from 0.46 to 2.75. A strategy that sits in cash most of the month can't earn its in-trade Sharpe ratio on capital that is idle.

**No costs.** The paper says: "The CRB data set does not have data on the bid-ask-spreads". So its returns include no transaction costs. The thesis argues that costs are "only a few bps", and "often just 1 bp" for crude oil. But each strategy trades four legs a month: two to open the spread and two to close it. At a few basis points a leg, costs take a large share of the total portfolio's 0.31% a month. They take more of the metals portfolio's 0.033%.

**Settlement prices aren't fills.** CRB gives daily prices, so each day's 20% fills at that day's price, with no queue and no impact. The strategies trade in the same days and the same contracts as the index flow they front-run.

**The horizons were checked on the same data.** The 15-day window is set by a rule: the ten business days before the roll, then the roll's five days. That is fair. But the paper chose to trade 10 and 5 days ahead after it looked at an earlier window in the same sample. Its footnote says that moving earlier "would not help the performance a lot". So the 2000–2010 results have no period that was held out.

**The sample ends in March 2010.** The profit depended on the index's size relative to the market and on scarce arbitrage capital. Both change once a paper like this is read. The thesis has no data after 2010, so it can't say whether the effect survived (`post-publication-decay.md`).

**Credit.** The paper compares 1980–1999, when index investment was small, with 2000–2010. That is the right control, and the effect appears only in the second period. It reports both annualisations, and it states that costs were left out and why.

## Use in this repo

**A continuous series needs its roll stated, and the roll costs money.** The registry describes each future's `roll` in words (`registry/README.md`). This paper shows that the choice isn't neutral. A series that rolls on business days 5 to 9 rolls with the index flow, at the prices that flow pushes. A backtest of a long futures strategy should:

1. **State the roll day and the contracts.** One example is "roll from the front to the next listed month on business day 3". Another is "roll when the next contract's open interest passes the front's". Use the same rule in the backtest and in paper trading.
2. **Charge the roll.** Each roll is a calendar spread: two legs, each paying half the spread and the venue's fee (`open_familyoffice/costs/costs.py`, #9). The cost model has no futures venue yet, so this waits for #221 and #133.
3. **Adjust by ratio for returns.** A back-adjusted series built by adding the price gap at each roll can turn negative over decades. A ratio-adjusted series keeps each period's percentage return. Either way, the return of holding the future includes the roll yield, ln(F₁) − ln(F₂), which the spot price doesn't.

**Front-running the roll is a strategy, and a trial.** The idea is simple to test once the project has every contract, which Norgate Futures gives (`registry/datasets/norgate-futures.yaml`). It needs data after 2010, real costs per leg, and a window fixed before the test. Each window and each commodity set is a trial (#7). It is a short-horizon trade with capacity limits, so its result should be reported by calendar month, not by trading day.

**Index roll windows are known in advance.** The index rules fix the roll days, as the paper's own description shows. A strategy's report could mark those days, as the stress report marks crisis windows (`open_familyoffice/evaluation/stats/stress.py`, #219).
