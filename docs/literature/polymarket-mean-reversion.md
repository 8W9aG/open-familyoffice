# Exploiting Mean-Reversion in Decentralized Prediction Markets: Evidence from Polymarket Binary Contracts

**Citation.** Cyril Dujava (Quant Analyst, Quantpedia). "Exploiting mean-reversion in decentralized prediction markets: evidence from Polymarket binary contracts". Quantpedia blog, 17 April 2026, tagged "own-research". [quantpedia.com](https://quantpedia.com/exploiting-mean-reversion-in-decentralized-prediction-markets-evidence-from-polymarket-binary-contracts/). A post, with no venue and no peer review. The issue (#424) took it for a summary of a paper. It isn't one: it is Quantpedia's own study, and I found no separate paper behind it. The prices come from Polymarket's APIs, collected by Quantpedia's team. No code or data is shared.

**Status.** **Planned.** #540 reviews sources of Kalshi and Polymarket history, which a test of this rule would need. The fee model already has Polymarket's fees (`open_familyoffice/costs/costs.py`). No code in the repo uses the post.

**Read.** Read on 2026-11-29. A `web-fetch` subagent read the whole page and copied its tables. I then read the page myself, and compared the author, the date, the method and the key numbers with its own text. I didn't see the figures.

## Summary

**Claim.** A mean-reversion rule on three Polymarket contracts earns well above buy-and-hold when it trades at no cost, as with passive limit orders. At 0.1% a trade, which the post takes as market orders, most of that gain goes.

**Method.**

- **Contracts.** The "No" side of three questions for 2025: "Will Jesus Christ return in 2025?", "Will China invade Taiwan in 2025?" and "Will the US confirm that aliens exist in 2025?". The post calls the first quasi-risk-free and the other two high-yield.
- **Data.** Prices every 10 minutes for 0.78 to 1.00 years, to 1 January 2026. Outliers found by "visual inspection", mainly in November 2025, are replaced with the last valid price.
- **The rule.** Buy when the price is at or below its X-day rolling minimum, and sell after exactly Y days. Full capital each time, with no overlap. X is 5, 10 or 20 days, and Y is 1, 2, 3 or 5 days, which gives 12 variants for each contract.
- **Costs.** Two cases: zero, described as "passive limit-order execution", and 0.1% a trade, described as approximating "aggressive market-order execution".
- **Spread.** Estimated as the 4-hour rolling (high − low) / low.

**Findings, as the source reports them.** Annualised, over each contract's period.

| Setting | Number | Value |
| --- | --- | --- |
| Buy and hold: Jesus, China, Alien (Table 2) | compound annual return | 5.98%, 12.69%, 8.63% |
| Buy and hold, the same | Sharpe ratio | 1.02, 0.26, 0.20 |
| Jesus, no cost, X5_Y1 (Table 3) | Sharpe ratio, annual return | 2.97, 7.95% |
| Jesus, 0.1% a trade, X5_Y1 (Table 4) | Sharpe ratio, annual return | −2.60, −7.83% |
| Jesus, 0.1% a trade | variants with a positive return | 1 of 12 |
| China, 0.1% a trade, X20_Y5 (Table 6) | Sharpe ratio, annual return | 1.96, 18.91% |
| Alien, 0.1% a trade, X10_Y5 (Table 8) | Sharpe ratio, annual return | 1.23, 22.09% |
| Estimated spread, 99th percentile: Jesus, China, Alien (Table 9) | 4-hour range | 0.36%, 1.18%, 1.65% |

## Where the claims go beyond the evidence

**Three contracts, and all three paid out on the "No" side.** The post buys the "No" side of three unlikely events, and none of the events happened. So buy-and-hold made money, and any rule that is long most of the time shares in that. A year in which one of them resolved Yes would have lost most of the stake. Three contracts can't show whether the rule works. The post itself says that diversification over "ideally up to 100" contracts is a must.

**Twelve variants, chosen after the fact.** Each contract has 12 variants, and the post reports the best one for each. The best variant differs across the three contracts and between the two cost cases. With costs, the best rule for Jesus is the only one of 12 with a positive return.

**The outliers were removed by eye.** Prices judged faulty on "visual inspection" were replaced with the last price. That choice was made with the whole sample in view, and it may remove exactly the dips the rule buys.

**The "spread" is a range, not a spread.** A 4-hour (high − low) / low measures how far the price moved, not the cost of crossing the book. It can't show what a market order costs.

**A limit order doesn't trade at zero cost.** A resting buy order fills when a seller hits it, often just before the price falls further. `kalshi-makers-takers.md` finds that makers on Kalshi still lost 12% on average after fees. A zero-cost backtest at the traded price assumes fills that a maker may not get.

**The text and tables disagree.** For Jesus at no cost, the text says "all twelve variants exceed the benchmark Sharpe ratio". But Table 3 shows two below the benchmark's 1.02 (0.65 and 0.68). Buy-and-hold's return also differs between Table 2 and the cost tables, for example 5.98% and 5.84%.

**Credit.** The post reports the cost case that ruins its best rule, and says high-turnover strategies "may be economically unviable in practice". It states the need for many more contracts.

## Use in this repo

**Execution is the strategy (point 1).** At 0.1% a trade the fast variants fail, and only the slow ones, with a 5-day hold, keep a positive return. That agrees with the repo's other prediction-market reviews: the edge, if any, goes to the side that rests on the book. Polymarket charges makers nothing and takers a rate times $p(1-p)$, which `costs.py` already models (`polymarket`). A backtest here must use the maker fee only for fills it can show would have rested, and assume some missed fills.

**Against Kalshi's makers and takers and calibration (point 2).** `kalshi-makers-takers.md` and `prediction-market-calibration.md` both find a favourite–longshot bias: cheap contracts win too rarely. The "No" side of an unlikely event is a favourite. So the post's buy-and-hold return is, in part, that bias, and its rule adds timing on top. A fair test would separate the two: the rule against buy-and-hold of the same "No" contracts, across many events.

**A point-in-time dataset (point 3, #540).** A test needs the full order book or at least the trades, each with its time, and each market's resolution and its date. It also needs every market, including those that resolved Yes, so the sample isn't chosen by its outcome. #540 holds the review of those sources.

**Proper scoring (point 4, #109).** The rule makes no forecast of its own, so a scoring rule doesn't apply to it. It can apply to the market's price, as a forecast of each event. But three events can't measure calibration. The many-market sample of point 3 would.

**Trials and benchmark (#7, #261).** A test here would fix one variant in advance, such as X20_Y5, the slowest. The other 11 count as trials. The benchmark is buy-and-hold of the same contracts, held to resolution.
