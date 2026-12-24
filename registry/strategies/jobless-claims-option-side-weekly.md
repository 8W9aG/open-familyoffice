# Buy puts while jobless claims rise, sell calls while they fall

Draw `draw-1224183308`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## The claim

Two Cboe indices hold the S&P 500 and add one option trade each month. `CBOE-BXMD` sells a one-month 30-delta call. `CBOE-PPUT` buys a one-month 95% put. At the start of each week, hold `CBOE-PPUT` when the mean of the last 4 weekly initial claims for unemployment insurance is above the mean of the last 26, and `CBOE-BXMD` otherwise. This earns more, after costs, than the two held in equal shares, and with a higher Sharpe ratio.

## The mechanism

- **Selling options pays on average.** The buyers of index options pay for insurance, so a seller earns a premium in normal times. The seller loses when stocks move far.
- **Large moves cluster in recessions, and claims show a recession early.** The Department of Labor publishes each week's lay-offs on the Thursday after it. A recession lasts months, and lay-offs trend up through it. So a rising trend should mark the months when long falls are likely, and the put should then pay more than it costs.
- **Who loses to it.** Funds that sell calls or buy puts on a fixed schedule do so whatever the economy does. They hold the wrong side of the option trade when the economy turns.

The case against it is strong. Claims are public and closely watched, so the price of a put may already hold the news. Stocks also tend to turn before the economy. Then the rule buys puts after most of the fall, when they cost most. A fall that starts outside the economy, as in October 1987, gives no warning in claims.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. The sample ends in February 2003. It finds that sellers of S&P 500 variance earned a large premium on average. It supports the default side, which sells. It doesn't test claims or any other timing signal.
- The claims signal, with its 4 and 26 weeks, is that of the repo's own `ief-jobless-claims-trend`, which timed Treasuries and was rejected. No source here says that claims time option trades: that step is this thesis's own.

**Hindsight.** I know the dates of the recessions and crashes since 1987, and that claims jumped in late March 2020, after most of that fall in stocks. I have read the write-up of `sell-calls-uptrend-buy-puts-downtrend`, which moves between the same two indices each quarter on the 12-month trend of `SPY`. It is a candidate, and its whole advantage over `SPY` came before 2010. I have also read `option-overlay-momentum`, which was refuted because it bought protection late. This rule reads neither index's return and no stock price, so it is its own family. I have computed no return for this thesis.

## What the dependency graph says

`CBOE-BXMD`, `CBOE-PPUT` and `ICSA` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 name no `CBOE-` ticker. So the thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-PPUT`, copied with listed options. The harness charges their rolls.
- Rebalance: weekly, on daily bars.
- Signal: FRED's `ICSA`, seasonally adjusted, as known at each bar. Before its first ALFRED vintage, the harness estimates each release's date, and the values are revised ones.
- Holding: 100% in `CBOE-PPUT` when `mean(ICSA, 4) > mean(ICSA, 26)`, else 100% in `CBOE-BXMD`. The book is always fully invested, so claims choose only the side of the option trade.
- Benchmark: the harness's default, which is the two held in equal shares.
- Parameters: `short: 4` and `long: 26`, both taken from `ief-jobless-claims-trend`. None is tuned, and this draw will try no other value.

`CBOE-CLL` and `CBOE-VXTH`, which the draw suggests, are left out. `CBOE-CLL` starts in October 2009, so it sees one recession. `CBOE-VXTH` starts in 2006, and its roll cost is an estimate.

## The result expected, and what refutes it

Expected: a small gain in the Sharpe ratio and a smaller drawdown, mostly from 2001 and 2008. The two indices hold the same stocks, so a failed check on the excess return is likely even if the thesis is true.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The mean excess return over the equal shares is zero or below, after costs and tax.
- The rule does no better than random choices with the same exposure.
