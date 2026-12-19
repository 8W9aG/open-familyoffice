# Quarterly 1/N of the 14 Coinbase coins, less the coins 80% below their one-year high

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, a coin that closes more than 80% below its highest close of the last 365 days is more likely to keep falling to its death than to recover. So a book that holds, each quarter, every listed coin in equal shares except those coins beats 1/N of the listed coins after costs, with a smaller drawdown.

## The mechanism

Most coins that leave the market leave at a total loss. Ammann, Burdorf, Liebi and Stöckl find that 1,222 of 3,904 coins traded from 2014 to 2021 were delisted, and 76.3% of the delisted coins at −100%. In their logistic model of who delists, a coin's lagged return is one of the predictors, with its age, size and volume. A coin does not die in one day. It loses its users and its market makers over months, and its price falls in steps. An equal-weighted book of the survivors and the dying holds each dying coin at full weight until its last day, and rebalances into it each quarter as it falls. The rule stops buying a coin once its fall is deep enough to mark it as one that may be dying.

Who loses to it: the holders who rebalance into a dying coin, and those who buy it as "cheap" after an 80% fall.

What would make it fail: in this universe, the coins are large and listed on a regulated venue, so few of them die. Crypto's bear markets take most coins 80% down at once (2018, 2022), and the rule then sells the whole market near its low and misses the rebound. The quarterly check acts up to three months late.

## The sources

- **Main source:** Manuel Ammann, Tom Burdorf, Luca J. Liebi and Sebastian Stöckl, "Survivorship and Delisting Bias in Cryptocurrency Markets", working paper of 28 November 2022 (`docs/literature/crypto-survivorship-bias.md`). Its data run from 7 January 2014 to 28 December 2021. So the spec gives `sample_end: 2021-12-28` and `published: 2022-11-28`, and the harness's span after 2022-11-28 is out of sample. The paper gives no trading rule: it measures the bias and models who delists. The 80% floor and the 365-day window are mine, not the paper's.
- **What this rule takes from it, and what not.** It takes the finding that dying coins fall before they leave and leave at a total loss. It does not take the paper's universe of 3,904 coins from CoinMarketCap, its weekly horizon or its volume and size predictors: the draw's horizon is quarterly, and the grammar has no volume input.
- **What I read before the test.** `docs/tickers/XTZ-USD.md` (data through 2026-12-16) describes XTZ-USD's fall of 98% from 2021 in steps, and proposes a floor on dollar volume for this universe. This rule is a floor on price, in place of the volume, which the grammar can't read. I read the report and the results of the related units below before I wrote this thesis, so the choice of a floor carries some hindsight, and I note it here.
- **Related units in this universe.** `crypto-absolute-momentum-quarterly` holds only the coins with a positive 365-day return. It was rejected (Sharpe +0.41 against 1/N's +0.75), as it sold too many coins in bear markets. This rule is much more lenient: it sells only a coin that fell more than 80% from its one-year high. `crypto-52-week-high-monthly` ranks the coins by the same ratio, the close over the 365-day high, and holds the best four each month. This rule ranks nothing, and keeps every coin above the floor.

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin. `docs/tickers/XTZ-USD.md` section 4 says that the latest build has no usable edge into or out of XTZ-USD. So the graph says nothing about this rule. The thesis uses no edge and sets no `edges`.

## The exact rule

- **Universe:** the basket `crypto-coinbase`: BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT against USD on Coinbase Exchange, delisted ones too, less stablecoins and XRP.
- **Signal:** each coin's close over its highest close of the last 365 daily bars (`ratio(price, max(price, 365))`).
- **Book:** at the start of each quarter, hold every coin whose signal is at or above 0.2, in equal shares, long only. When no coin qualifies, hold bills.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins, as for the other units on this universe.
- One window and one floor are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above the quarterly 1/N's and a smaller maximum drawdown, over the full span and in the span after 2022-11-28.
- **Refuted** if the Sharpe ratio over the full span is not above the quarterly 1/N's, or if the drawdown is not smaller. It is also refuted if the floor almost never binds, so that the book is 1/N.
