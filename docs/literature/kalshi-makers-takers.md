# Makers and Takers: The Economics of the Kalshi Prediction Market

**Citation.** Constantin Bürgi, Wanying Deng and Karl Whelan (University College Dublin). "Makers and Takers: The Economics of the Kalshi Prediction Market." UCD Centre for Economic Research Working Paper WP25/19, cover dated July 2025, text dated September 2025 ([ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf)). Also CEPR Discussion Paper 20631. A working paper, not peer reviewed. The data come from Kalshi's public API. The paper releases no code or data and states no funding.

**Status.** **Planned.** #9 builds the cost models, and this paper gives Kalshi's fee schedule and the gap between a maker's and a taker's fill. The repo lists prediction markets as a market. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the September 2025 PDF, 49 pages, which the maintainer supplied. UCD and CEPR refused automated fetches. I read all of it in the authors' own words, with Tables 1 to 10. I saw Figures 3 to 13 as charts, and read no numbers from them. I checked the tables' sums, the fee examples, the model's worked examples and its Taker loss formula.

## Summary

**Claim.** Kalshi's prices predict outcomes, and their accuracy rises near the close. They also show a favourite–longshot bias: cheap contracts win too rarely, and dear ones slightly too often. Kalshi's fees and its maker–taker order book explain the pattern. Takers lose much more than Makers.

**Method.**

- **The data.** Contracts from Kalshi's start in 2021 to April 2025 with at least $1,000 of volume and a final spread of 20c or less. The paper drops markets open for less than 24 hours. That leaves 46,282 Yes contracts in 12,403 events. For each contract, the paper takes the last trade on the closing day. It also takes the last trade at each 24-hour interval up to 10 days before. That gives 156,986 Yes prices, and 313,972 with the matching No side.
- **Fees.** Kalshi charges 0.07·p(1 − p) dollars per contract to both sides, rounded up to the cent. The paper computes fees on a 100-contract order.
- **Returns.** Pre-fee return (y − p)/p and post-fee return (y − p − c)/(p + c), averaged across contract prices in 10c bands.
- **The test.** A Mincer–Zarnowitz regression of profit, y − p, on price, with an F-test of zero intercept and slope. The standard errors cluster by event and by contract. Splits are by contract type, days to close, volume, trade size, category and year.
- **Makers and takers.** Kalshi's API records which side of each trade was the Taker's. A Maker posts a limit offer, and a Taker accepts one.
- **A model.** Makers require a subjective return γ on their stake after fees, and the marginal Maker over-estimates their own chance by δ. With γ = 0.04 and δ = 0.005, the authors match the shape of the data by eye.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| All contracts | average return before and after fees | −20% and −22% |
| Contracts priced 10c or less | average loss | over 60% |
| Contracts bought by Takers and by Makers | average post-fee return | −31.46% and −11.99% |
| Makers buying at 50c and over | return before and after fees | 2.6% and 1.9% |
| The same | standard deviation of return | 33% |
| Table 4: profit on price, all 156,986 Yes prices | slope and intercept (cents) | 0.034 and −1.736 |
| Table 9: the same, 2025 | slope (p < 0.1) | 0.021 |
| Table 10 | Makers' share of contracts priced 1c–10c and 90c–99c | 43.5% and 56.5% |
| Table 3: top volume decile | average final volume | $526,245 |
| All transactions | mean and median size | $100 and $35 |

The tables' sums check out: Table 1 sums to 46,282, Table 2 to 313,972, and Table 10's Makers to 156,986, half the total. Table 4's fitted profit is zero at a price of 51c. The fee on 100 contracts at 5c is 34c, 6.8% of $5, as stated.

## Where the claims go beyond the evidence

**The averages weight a 1c contract like a 99c one.** The −20%, −31% and −12% are means of returns across contract prices, not losses per dollar staked. Before fees, the money that changes hands sums to zero, as the authors state. A third of the observations cost 10c or less, and they dominate the averages. A Taker's loss per dollar is far smaller than 31%.

**The observations are daily snapshots, not trades.** Each contract enters up to 11 times, once a day, at that day's last trade. The Maker and Taker labels describe only that last trade. The 10-day sample is only 6,754 contracts that traded every day.

**No participant data.** The API has no trader identifiers. So the paper can't say whether Makers and Takers are different people, and it can't test its behavioural explanations. The authors state this.

**The authors fit the model by eye.** γ = 0.04 and δ = 0.005 are chosen to look like Figure 11. The paper doesn't estimate them or give an error, and other pairs might fit as well.

**The filters shape the sample.** Dropping contracts with under $1,000 of volume or a spread over 20c, and hourly markets, removes the thinnest markets. The bias there could be larger or smaller.

**Inconsistencies in the text.**

- The fee on the $95 counterparty side is "0.03% of the pre-fee cost". 34c on $95 is 0.36%.
- The fee at 50c is "3.54% of the price" after rounding. On 100 contracts at 50c the fee is exactly $1.75, or 3.5%.
- Section 4.1 gives a Taker's return as −c/(π + 2c). With price π + c and investment π + 2c, the return is −2c/(π + 2c). The paper's own example, about 13% at π = 1c, matches −2c/(π + 2c) = 12.2%, not −c/(π + 2c) = 6.1%.
- The same example calls the Taker's investment "approximately $1.14". It is 1.14c.
- Section 4.2's over-optimism example believes 0.015 when the truth is 0.02, and offers at 1.5c. Then the buyer of the 1.5c contract earns +33%, and the Maker holding the other side at 98.5c loses 0.5%. The text gives +25% for the Taker and −33% for the Maker.
- Table 2's bands "41c–50c" and "50c–59c" both include 50c.

**Credit.** The authors use Kalshi's own Taker flag rather than a trade-classification rule. They cluster errors for the dependence between snapshots and within events. They show that the bias holds across volume, trade size, category and year, and that it weakens in 2025. They state the lack of trader data.

## Use in this repo

**#9 can use Kalshi's fee exactly.** The fee is 0.07·p(1 − p) per contract, rounded up to the cent per order, paid by both sides. As a share of the stake it is largest for cheap contracts: 6.8% at 5c on 100 contracts. A prediction-market backtest should charge it per order, with the rounding.

**The fill assumption decides the result.** A backtest that fills at the last traded price assumes neither side. A taker strategy should fill at the best offer and pay the fee. A maker strategy should fill at its own limit, with a probability of no fill. Taker fills lost far more than Maker fills here. #9 should make the fill type an explicit setting.

**Report returns per dollar, not per contract.** Per-contract averages overstate losses on cheap contracts and hide them on dear ones. #8's betting metrics should report profit per dollar staked, with its standard error. The Walsh and Joshi (`calibration-sports-betting.md`) and Angelini and De Angelis (`football-betting-efficiency.md`) reviews make the same point.

**The calibration regression carries over.** The Mincer–Zarnowitz test of profit on price is the same test as Angelini and De Angelis's. A prediction-market strategy should run it on its market and period first.

**Capacity is small.** The best offer in the paper's example held $33.60, and the top decile of markets averaged $526,245 of volume over their lives. A strategy's size must fit the order book, which #9's cost model should also limit.

**Nothing on overfitting or paper trading.** The paper describes one market's prices over 2021 to 2025. It tests no strategy forward, and says nothing on trials.

**A question for the maintainer.** Should the repo's prediction-market backtests default to taker fills at the best offer plus fee, the cautious case?
