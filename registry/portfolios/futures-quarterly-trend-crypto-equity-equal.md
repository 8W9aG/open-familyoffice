# Commodity futures trend, sized crypto and equity timing, quarterly, with equal weights

Draw `draw-1228034701`: a revise draw for a quarterly portfolio in the futures market. It drew `futures-monthly-trend-crypto-equity-invvol`. This unit is a new trial in that unit's family, which starts at `fx-daily-cross-asset-invvol`. A portfolio spec has no `family` field, so the description names the family. The old units and their results stay published. This thesis was written before any test of this unit.

## In brief

- **Claim:** Equal weights on commodity trend, volatility-sized crypto and equity timing beat each of the three sleeves.
- **Rule:** Each quarter, give a third of the capital to each of the three rules, and hold what a rule doesn't use in bills.
- **Result:** Sharpe +0.81 against buy and hold's +0.60 from 1993 to 2026, with a drawdown of 31% against 86%; candidate.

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

## The result

The harness says **candidate**, and the claim held. The run covers 1993-02-01 to 2026-12-27, 9,847 daily periods. Before a sleeve's data start, its third is in bills. The futures sleeve trades from October 2001, the equity sleeve from July 2003 and the crypto sleeve from January 2016. All figures here are net of costs and before UK tax, and the Sharpe ratios are over bills.

| Metric | Portfolio, net | Buy and hold |
| --- | --- | --- |
| A year | +12.1% | +18.1% |
| Volatility | 12.3% | 36.2% |
| Sharpe ratio | +0.81 | +0.60 |
| Max drawdown | −30.9% | −86.2% |

None of the three refutations is true:

| Test | Limit | Result |
| --- | --- | --- |
| Sharpe ratio, full run | above the best sleeve's +0.65 | +0.81 |
| Sharpe ratio, from January 2016 | above the best sleeve's +1.15 | +1.29 |
| Deflated Sharpe ratio | at least 0.95 | 1.000, over 1 trial |
| Share of the Sharpe ratio that costs take | at most a third | 6% |

The harness counts one trial, because a portfolio has no `family` field. The family has four units, and the count doesn't include the records that I read to choose the sleeves.

**Why it isn't "paper trade".** Two checks fail. The monthly Sharpe ratio beats that of buy and hold by only 0.004 after UK tax, with a one-sided p of 0.46. And no period ends after the day when I chose the sleeves by their results.

## The sleeves

The Sharpe ratios come from the record's member series, with the harness's own `labels.summary`. The fixed mix has equal weights every day and no costs of its own:

| From | Portfolio, net | Fixed equal mix | `commodity-momentum-tsmom` | `crypto-vol-managed` | `equity-premium-timing` |
| --- | --- | --- | --- | --- | --- |
| 1993-02 | +0.81 | +0.81 | +0.44 | +0.65 | +0.50 |
| 2001-10 | +0.94 | +0.94 | +0.51 | +0.76 | +0.59 |
| 2016-01 | +1.29 | +1.28 | +0.54 | +1.15 | +0.77 |

- **The gain over the crypto sleeve is small where all three trade.** I drew 4,000 bootstrap samples of the paired returns, in blocks of 63 periods. From 2016, the gap has a 95% interval from −0.07 to +0.36, and 9% of the samples have a gap of zero or less. For the full run, the interval is +0.01 to +0.31. But most of that run is before crypto's data, when the crypto sleeve earns only bills. So the full run isn't a fair race for the crypto sleeve. The bootstrap doesn't correct for the choice of sleeves.
- **All of that gain came after June 2021.** With a plain annual scale, the portfolio and the crypto sleeve both have a Sharpe ratio of 1.77 from January 2016 to June 2021. After that, the portfolio has 0.57 and the crypto sleeve 0.26. I chose this split after the test, at about the middle of the span.
- **The futures sleeve is now separate from equity.** From 2016, its daily correlation with `equity-premium-timing` is +0.18, against +0.57 for the parent's futures sleeve over the same span. The thesis expected a value under +0.3.
- **Most of the risk is crypto's, as the thesis warned.** From 2016, crypto gives 78% of the portfolio's variance, equity 16% and the futures 6%.

## Which change helped

From January 2016, the parent's net Sharpe ratio is +0.83 and this unit's is +1.29. The weights explain that gap, not the new sleeves. A fixed equal mix of the parent's own three sleeves has +1.30 over the same span, before the costs of its own trades. This unit's fixed mix has +1.28. So the lower correlation of the new futures sleeve bought almost nothing, because that sleeve gives only 6% of the risk.

The price of equal weights is a deeper fall. The maximum drawdown is 31%, against the parent's 17%. The portfolio earned more mostly because it held more crypto, in years when crypto rose. The same weights would lose more in a long fall of crypto.

## What it did without

- A portfolio spec has no `family` and no `source` field. So the harness doesn't count the family's trials, and gives no split at the sources' dates.
- The futures series roll unadjusted (#464), so the futures sleeve's returns hold the roll jumps of corn, wheat, soybeans and live cattle. Contract prices from Databento, under `wanted`, would remove them.
- Crypto has 11 years of data, with few independent quarters.

## Literature

No new issue. `docs/literature/` has a review of each source that this thesis cites.
