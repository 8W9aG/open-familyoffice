# One-month momentum between sellers and buyers of S&P 500 options

Draw `draw-1227084515`: a revision of `option-overlay-momentum`, as a new trial in its family. This thesis is committed before any test.

## The claim

Four Cboe indices hold the S&P 500 and add one option trade each month. `CBOE-BXM` and `CBOE-BXMD` sell calls. `CBOE-PPUT` buys puts, and `CBOE-VXTH` buys VIX calls. Each month, hold the two with the highest return over the last month. This earns more, after costs, than the four held in equal shares, and with a higher Sharpe ratio.

## What failed, and what changes

`option-overlay-momentum` ranks the same four on their 12-month return without the most recent month. It lost to the equal shares, and its write-up says why: the rule arrived late. In October 2008 it held both call sellers, and they lost 18 points to the two buyers. It still held them in November, and lost 9 more. It moved in December.

The skipped month held the news. So this revision ranks on the most recent month alone. Nothing else changes: the tickers, the two holdings, the monthly rebalance and the benchmark stay the same.

## The mechanism

All four hold the same stocks, so a rank of their returns is mostly a rank of the option trades. The option buyer gains when the index moves far, and the seller gains when it drifts.

- **Large moves cluster by the month.** Moreira and Muir (2017) find that last month's volatility predicts this month's well. Twelve months is too long a window for a state that lasts for weeks.
- **There is no reason to skip a month.** The source of the first rule skips the last month because single stocks tend to reverse over it. Here the rank compares option trades on one index, not single stocks.
- **Who loses.** Funds that sell calls or buy puts on a fixed schedule trade the same side in every state. They pay the side that the state rewards.

The case against it has three parts.

- The VIX rises at once in a crash, so protection is dear just when this rule buys it. Moreira and Muir also find that volatility barely predicts the return. An option buyer gains only if the moves are larger than the price allowed for.
- The rule can't hold the buyers in the first month of a crash that follows a calm month. That month decided most of the first rule's loss in March 2020.
- A one-month rank changes often, so it pays more in spreads and tax.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance* 72(4). Its review is `docs/literature/volatility-managed-portfolios.md`. The sample ends in 2015. It scales factors by last month's variance. It ranks nothing and tests no option strategy, so the step to a rank of option trades is this thesis's own.
- Asness, C., Moskowitz, T. and Pedersen, L. (2013). Value and Momentum Everywhere. *Journal of Finance* 68(3). Its review is `docs/literature/value-momentum-everywhere.md`. It gives the first rule's signal, which this revision leaves.

**Hindsight.** This revision comes from the first rule's result, so its test is not a clean one. I know from that write-up that the two buyers led by 6 points in both December 2008 and April 2020, the months after the two crashes. A one-month rank probably holds the buyers in both. So a gain that rests on those two months is weak evidence. I have not computed any return of this rule.

## What the dependency graph says

None of the four tickers has a report in `docs/tickers/`. The thesis uses no edge from the graph.

## The exact rule

- Tickers: `CBOE-BXM`, `CBOE-BXMD`, `CBOE-PPUT` and `CBOE-VXTH`.
- Rebalance: monthly, on daily bars.
- Score: the return over the last 21 bars, with no skip.
- Holding: the two highest scores, half the book each. The book is always fully invested.
- Benchmark: the harness's default, which is the four held in equal shares.
- Parameters: `lookback: 21` is one month of trading days. `holdings: 2` is the first rule's. This draw will try no other value.

The harness starts when two tickers have a score. So there is no choice to make until `CBOE-BXM` joins in 2002, and the full choice of four starts in 2006 with `CBOE-VXTH`. The write-up will show that last span on its own.

## The result expected, and what refutes it

Expected: a small gain over the equal shares, most of it in 2008 and 2020, and a smaller drawdown than the first rule's 49%.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the four in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.
