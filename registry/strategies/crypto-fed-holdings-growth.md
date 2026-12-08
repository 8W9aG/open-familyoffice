# BTC and ETH while the Federal Reserve's Treasury holdings grow, checked weekly

Draw `draw-1208192916`: explore, for a weekly strategy in the crypto market. This thesis was written before any test.

## The claim

Bitcoin and ether earn their return for risk mostly while the Federal Reserve adds to its holdings of Treasury securities, and little while it lets them run off. At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while the holdings are larger than 13 weekly values earlier, and three-month bills otherwise. Its Sharpe ratio is then higher than 1/N's, and its drawdown smaller.

## The mechanism

When the Fed buys Treasuries, it pays with new reserves and takes duration out of the market. Investors who sold the bonds move to riskier assets, and leveraged traders fund their positions more easily. When the holdings run off, the public must fund the Treasury in place of the Fed, and risk appetite falls. Crypto has no cash flows to anchor its price and depends on that appetite. Purchase and runoff programmes last for months or years, so a weekly check of a slow series can follow them and seldom trades. That matters here, because a taker's fee on Coinbase is large. The losers are the holders who keep a full position through a tightening and sell late.

The case against it is also strong. The programmes are announced before they start, so a price that looks ahead has moved by the time the holdings do. And purchases of bills to keep reserves ample, as from October 2019, add to the holdings with no change in the stance of policy.

## The sources

- Che, N., Copestake, A., Furceri, D. and Terracciano, T. (2023). The crypto cycle and US monetary policy. *IMF Working Paper* WP/23/163, published on 4 August 2023. One factor explains about 80% of the variance of crypto prices, and "US Fed tightening reduces the crypto factor through the risk-taking channel". It measures policy with the shadow federal funds rate, to take in balance sheet policy. I read the IMF's abstract page and the authors' summary on Duke's FinReg Blog. The paper's PDF refused the request, so its sample end isn't known here and the spec gives only the publication date. The paper doesn't test this rule.
- Karau, S. (2021). Monetary policy and Bitcoin. *Deutsche Bundesbank Discussion Paper* 41/2021 (#1735). The contrary view: a Fed tightening raises bitcoin's price.
- `tlt-fed-purchase-flow` reads the same series for long Treasuries, over 4 weeks and with a 1% threshold. `crypto-m2-liquidity` and `crypto-m2-liquidity-3m` gate the coins on the money stock. M2 also moves with bank lending and fiscal payments, so it isn't the Fed's own action.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars from Coinbase.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `TREAST`, the Wednesday level of the Fed's Treasury holdings in the H.4.1 release, as known then through ALFRED's vintages.
- Signal: hold both coins while `return(series(fred.TREAST), weeks) > $zero`, with `weeks: 13`, one quarter, and `zero: 0`.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

The quarter's window and the zero threshold are fixed here, with no search. The broad dates of the Fed's programmes and of the coins' bull and bear markets are public knowledge, and I knew them when I wrote this. So the thesis isn't free of hindsight, and only the span after the source's publication is close to a fair test.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's, a smaller maximum drawdown, about half of the time in the market, and few switches. The gate should be shut through most of 2018 and from the second half of 2022, and open from late 2019 to early 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. A mean excess over the benchmark at or below 0 after the source's publication also counts against it: the long runoff after 2022 is where a rule that mistakes the past for a cause would miss the recovery.
