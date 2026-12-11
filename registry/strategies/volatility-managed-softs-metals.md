# A volatility-managed basket of softs and metals futures

Draw `draw-1211005553`: an explore draw in futures at the monthly horizon. It is a new unit with no family.

## Thesis

**The claim.** Each month, scale a long basket of six commodity futures by the inverse of its variance over the past month. Here the six are cotton, coffee, cocoa, sugar, platinum and micro gold. Scaled this way, the basket earns a higher Sharpe ratio than the same basket held at a fixed weight. The basket's variance persists from one month to the next, but its return in the next month does not rise with it. So less exposure in volatile months and more in calm months improves the ratio of return to risk.

**The mechanism.** Moreira and Muir (2017) find this for equity factors and for currency carry. A high-variance month predicts a high variance next month, but not a higher return. So the price of risk is low after a shock. In softs and metals, a shock comes from weather, crop reports, a strike at a mine or a change in a country's export rules. Such a shock raises the volatility for weeks, and the front-month price jumps both up and down. The investor who loses to the rule holds a fixed exposure through the shock: an index fund or a producer's hedge. The rule takes less of the risk in these months, and it adds risk when the market is calm, when the premium for each unit of risk is higher.

**The sources.**

- Moreira and Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4) ([review](../../docs/literature/volatility-managed-portfolios.md)). Its sample ends in 2015, and the working paper came out in 2016 (NBER w22208), as the review states. The spec gives `sample_end: 2015` and `published: 2016`, so the harness splits the run at the end of 2015. The paper tests equity factors and FX carry, not commodities. So this unit tests whether the result carries over to a market that the paper did not test.
- Cederburg, O'Doherty, Wang and Yan (2020) are the critique. The review says that they find that a constant chosen on the whole sample drives much of the paper's alpha. This rule fixes its constant here, before the test, and it does not pick it on the sample.
- Gorton and Rouwenhorst's facts on commodity futures ([review](../../docs/literature/commodity-futures-facts.md)) give the basket's own premium. It is small after 2004, so a long basket may earn little before scaling.

**What the dependency graph says.** `docs/tickers/` has no report on CT, KC, CC, SB, PL or MGC. So this run reads no edges into them, and the rule rests on no edge.

**The exact rule.** At the start of each month:

1. Hold CT, KC, CC, SB, PL and MGC long in equal weights, with each ticker that has a price. MGC lists later than the others, and the basket takes it in when it lists.
2. Compute the basket's annualised variance over its last 21 daily returns.
3. Scale the whole basket by `c` over that variance, with a gross of at most 2. The rest earns the bill rate.

The parameters:

- `window: 21`, about one month of trading days, as in the paper.
- `target: 0.0225`, which is a volatility of 15% a year, squared. The six markets each move about 25% to 35% a year, and their correlations are low, so an equal basket moves about 13% to 18% a year. So 15% gives a gross near 1 in an average month. It is set here, before the test, and not fitted to the sample.
- `leverage: 2`, the largest gross. The paper levers up in calm months with no cap. Futures need little cash, so a gross of 2 is possible, and it keeps a very calm month from making a very large position.

These three values are set before the test, and no other value is tried in this trial.

**The benchmark.** The default: buy and hold of the same six tickers in equal shares, with MGC added when it lists. That is the unmanaged basket, which the paper compares its rule with.

**The result expected.** A Sharpe ratio above the benchmark's, with a smaller largest drawdown. In the paper the gain in the Sharpe ratio is about a third or more for the market. Here it may be smaller, because a commodity's volatility shocks are often up moves in price, such as cocoa in 2023 and 2024. The rule cuts exposure in those months too.

**What would refute it.** A Sharpe ratio at or below the benchmark's, or a mean excess over the benchmark at or below 0 after costs. Also a mean excess at or below 0 after the end of 2015, the paper's sample end.
