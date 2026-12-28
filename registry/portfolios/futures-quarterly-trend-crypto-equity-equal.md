# Commodity futures trend, sized crypto and equity timing, quarterly, with equal weights

Draw `draw-1228034701`: a revise draw for a quarterly portfolio in the futures market. It drew `futures-monthly-trend-crypto-equity-invvol`. This unit is a new trial in that unit's family, which starts at `fx-daily-cross-asset-invvol`. A portfolio spec has no `family` field, so the description names the family. The old units and their results stay published. This thesis was written before any test of this unit.

## What failed in the parent

`futures-monthly-trend-crypto-equity-invvol` is a candidate, but its claim was refuted. Its net Sharpe ratio was below that of its best sleeve, `crypto-vix-calm`, on each span. Its write-up gives three reasons:

1. **Inverse volatility starved the best sleeve.** Crypto got 9% of the weight at the end, and the futures trend sleeve got 64%.
2. **The futures sleeve was partly an equity sleeve.** `time-series-momentum-futures-long` holds the index futures `ES` and `NQ`. From August 2015, its daily correlation with `equity-premium-timing` was +0.58.
3. **The moving weights cost about 0.08 of Sharpe ratio** against a mix with fixed weights.

## The claim

A quarterly mix with equal weights has a net Sharpe ratio above that of each of its three sleeves. The sleeves are `commodity-momentum-tsmom`, `crypto-vol-managed` and `equity-premium-timing`.

## The mechanism

Each change answers one of the three reasons:

1. **Equal weights in place of inverse volatility.** Each sleeve gets a third of the capital, whatever its volatility. The crypto sleeve limits its own risk, because it scales its coins down to a 40% annual volatility. The commodity sleeve does the same at 10%. So no sleeve needs a second scaling by the portfolio, which would only move capital to the calmest one.
2. **A futures sleeve with no index future.** `commodity-momentum-tsmom` holds gold, silver, copper, corn, wheat, soybeans and live cattle, each while its own 252-day return is above zero. Its gains come from supply that adjusts slowly and from producers who pay to lay off price risk. Neither is the equity premium, so its correlation with SPY should be lower than +0.58.
3. **Weights that need no estimate.** DeMiguel, Garlappi and Uppal find that weights estimated from past returns rarely beat 1/N out of sample, because the error in the estimate costs more than the gain. With three sleeves and one decision a quarter, there is little to trade.

Who loses: commodity producers who pay to hedge, investors who hold crypto at full size through its most volatile quarters, and investors who sell shares when the term spread is steep.

**The weak point.** With equal capital, risk isn't equal. The crypto sleeve is three to five times as volatile as the other two, so most of the portfolio's risk is crypto's. The mix then gains little from the other sleeves: it is close to a crypto sleeve at a third of its size. Before crypto's data start, a third of the capital is in bills.

## The sources

- DeMiguel, Garlappi and Uppal (2009), "Optimal Versus Naive Diversification", reviewed in `docs/literature/optimal-versus-naive-diversification.md`. The review read the draft of 1 December 2005, whose data end in November 2004.
- Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum", reviewed in `docs/literature/time-series-momentum.md`, for the futures sleeve.
- Moreira and Muir (2017), "Volatility-Managed Portfolios", reviewed in `docs/literature/volatility-managed-portfolios.md`, for the crypto sleeve's sizing. The reply by Cederburg and others (2020), reviewed in `docs/literature/volatility-managed-portfolios-reply.md`, finds that such scaling helps about as often as it hurts.
- Welch and Goyal (2008), reviewed in `docs/literature/welch-goyal-equity-premium.md`, for the equity sleeve.

A portfolio spec has no `source` field, so the harness gives no split at a source's date.

**The choice of sleeves carries hindsight.** I read the records of the registry's quarterly futures, crypto and equity strategies before I chose. The three sleeves had Sharpe ratios over bills of +0.49, +1.13 and +0.59 in their own records. Each is near the top of its group. I also knew that equal weights beat inverse volatility in the parent, in the first unit and in its sibling. So the result is biased upward. The spec sets `chosen_by_results`, and the portfolio can't earn "paper trade" until the returns after that date pass on their own.

## What the dependency graph says

Of the ten tickers, only `ZC` has a research report. Its section 4 says that the latest build has no usable edge for `ZC`. The portfolio rests on no edge of the graph.

## The exact rule

- `commodity-momentum-tsmom`, unchanged: long each of GC, SI, HG, ZC, ZW, ZS and LE whose return over 252 days is above zero. The weights are in inverse proportion to 252-day volatility, at most 20% each, and scaled down to a 10% annual volatility. The rest is in bills.
- `crypto-vol-managed`, unchanged: BTC-USD and ETH-USD in inverse proportion to their 90-day volatility, scaled down to a 40% annual volatility. The rest is in bills.
- `equity-premium-timing`, unchanged: SPY when a regression on the term spread forecasts a return above bills for the next quarter, and bills otherwise.
- Weighting: `equal`, a third each. All three sleeves act once a quarter, so the portfolio does too. Orders are netted across sleeves before costs. There is no buffer.
- Benchmark: the portfolio harness's default.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above the best sleeve's, a daily correlation between the futures and equity sleeves under +0.3, and costs under a third of the Sharpe ratio before costs.

I compare the portfolio with its sleeves over two spans: the full run, and the span from the crypto sleeve's first position, when all three can trade.

Refuted if one of these is true:

- The net Sharpe ratio is at or below the best sleeve's on either span.
- The deflated Sharpe ratio is below the harness's level.
- Costs take more than a third of the Sharpe ratio before costs.
