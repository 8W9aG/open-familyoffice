# Momentum between sellers and buyers of S&P 500 options

Draw `draw-1224092136`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## The claim

Four Cboe indices hold the S&P 500 and add one option trade each month. Two sell calls: `CBOE-BXM` (at the money) and `CBOE-BXMD` (30-delta). Two buy protection: `CBOE-PPUT` (a 95% put) and `CBOE-VXTH` (30-delta VIX calls). Each month, hold the two with the highest 12-month return, with the last month left out. This earns more, after costs, than the four held in equal shares, and with a higher Sharpe ratio.

## The mechanism

All four hold the same stocks. So most of the gap between their returns is the pay of the option trade, and a rank of their returns is a rank of the option trades.

That pay should persist for months, for two reasons.

- **The size of moves persists.** When the index makes large moves, up or down, the option buyer gains and the seller loses. When it drifts, the seller keeps the premium. Volatility clusters, so one state tends to follow itself.
- **Premiums adjust late.** Funds that sell calls or buy puts on a fixed schedule do so whatever the price. A run of large moves raises the premium only after the sellers have lost. The losers are these funds, which pay for the option trade that the state doesn't reward.

The case against it is strong too. Option premiums are set each day by dealers who watch volatility, so past pay may already be in the price. After a crash the buyers lead the rank, and that is when protection costs most and volatility falls back.

## The sources

- Asness, C., Moskowitz, T. and Pedersen, L. (2013). Value and Momentum Everywhere. *Journal of Finance* 68(3). Its review is `docs/literature/value-momentum-everywhere.md`. The sample ends in July 2011. It gives the signal: the past 12 months' return without the most recent month. It finds momentum within eight markets and asset classes. It tests no option strategy, so the step to option overlays is this thesis's own.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. Sellers of index variance earned a premium on average from 1996 to 2003. So the sellers should lead more often than the buyers.

**Hindsight.** I know that stocks rose strongly in most years from 2009, which hurts a seller of calls, and that VIX calls paid in March 2020. I have also read the write-ups of the repo's five other tests on Cboe indices, all from this week. One of them, `sell-calls-uptrend-buy-puts-downtrend`, moves between `CBOE-BXMD` and `CBOE-PPUT` on the trend of `SPY`. This rule ranks the option trades on their own returns, and it doesn't read `SPY`. I have not computed any return of the four indices for this thesis.

## What the dependency graph says

None of the four tickers has a report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXM`, `CBOE-BXMD`, `CBOE-PPUT` and `CBOE-VXTH`.
- Rebalance: monthly, on daily bars.
- Score: the return over 231 bars, read 21 bars back. That is 12 months without the last one.
- Holding: the two highest scores, half the book each. The book is always fully invested.
- Benchmark: the harness's default, which is the four held in equal shares.
- Parameters: `lookback: 231` and `skip: 21` are the source's. `holdings: 2` is half of the universe. None is tuned, and this draw will try no other value.

`CBOE-CLL` is left out for two reasons. It both buys and sells, so it has no side. Its history also starts in October 2009, and it has moves that its rule doesn't explain (`registry/datasets/cboe-indices.yaml`). `CBOE-PUT` is left out because put-call parity makes it nearly the same trade as `CBOE-BXM`.

## The result expected, and what refutes it

Expected: a small gain over the equal shares, because all four move with the same stocks. `CBOE-VXTH` starts in March 2006, so the test has about 19 years. That is short for a small gap, and a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the four in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.
