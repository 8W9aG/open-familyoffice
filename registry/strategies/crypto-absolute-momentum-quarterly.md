# Quarterly 12-month absolute momentum across the 14 coins Coinbase listed by 2019

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, a coin whose own return over the last 365 days is above zero earns more over the next quarter than one whose return is below zero. So a book that holds, each quarter, only the coins that rose over the last year, in equal shares, and bills when none rose, beats 1/N of the listed coins after costs, with a smaller drawdown.

## The mechanism

Time-series momentum says that an asset's own past year's return predicts its next return with the same sign. Investors under-react to news at first and then chase it, so a trend lasts. In crypto there is a second reason, specific to this universe: coins that die do not die at once. They fall in steps over years, as `XTZ-USD` fell 98% from 2021 in steps (`docs/tickers/XTZ-USD.md`, section 4). A one-year trend filter takes a coin out of the book after its first year of loss. So the rule should miss most of the slow deaths that 1/N holds to the end, and miss the coin market's long bear years. The ones who lose to it are the holders who keep a falling coin, and the buyers late in a rise who sell after the fall.

What would make it fail: a coin market whose years turn sharply, so that the filter sells after the fall and buys after the rise (whipsaw), and quarterly checks that act up to three months late.

## The sources

- **Main source:** Tobias J. Moskowitz, Yao Hua Ooi and Lasse Heje Pedersen, "Time series momentum", *Journal of Financial Economics* 104(2), 2012, pp. 228–250 (`docs/literature/time-series-momentum.md`). In 58 futures, the past 12 months' excess return predicts the next month's, with persistence up to 12 months. Its sample runs to 2009 and it was published in 2012, so the spec gives `sample_end: 2009` and `published: 2012`. The paper holds no coin, so the whole span of this test is out of its sample.
- **What this rule takes from it, and what not.** It takes the 12-month look-back and the sign rule. It does not take the paper's monthly rebalance, its short side or its volatility scaling: the draw's horizon is quarterly, a regulated venue doesn't lend most of these coins, and the rule keeps equal shares, so that it differs from 1/N only in which coins it holds.
- **What I read before the test.** `docs/tickers/XTZ-USD.md` (data through 2026-12-16) describes one coin's slow fall, which I cite in the mechanism. The rule does not come from it, and its parameters are the paper's, not the report's. But I read the report, so I note it here.
- **Related units in this universe.** `crypto-frog-in-the-pan-quarterly` gates on a positive 12-1 month return and then ranks by the continuity of the rise; it was rejected. `crypto-beat-bitcoin-quarterly` holds coins whose 91-day return beat bitcoin's; it is a candidate below 1/N. `time-series-momentum-crypto` applies the paper to BTC-USD and ETH-USD only. This unit is the plain sign rule on the whole universe, with no ranking and no cut to a count.

## What the dependency graph says

The graph's latest build has BTC-USD, ETH-USD and BITO among its members, and no other coin. `registry/graphs/suggested-edges.json` has no edge onto a coin, and `docs/tickers/XTZ-USD.md` section 4 says the latest build has no usable edge into or out of XTZ-USD. So the graph says nothing about this rule. The thesis uses no edge and sets no `edges`.

## The exact rule

- **Universe:** the 14 coins of `crypto-reversal-quarterly` and `crypto-low-skewness-quarterly`: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP (904 days of frozen prices in 2021 to 2023). They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT.
- **Signal:** each coin's return over its last 365 daily bars (`return(price, 365)`). A coin with fewer than 366 bars has no signal and isn't held.
- **Book:** at the start of each quarter, hold every coin whose signal is above 0, in equal shares, long only. When no coin qualifies, hold bills.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins, as the other units on this universe.
- One look-back and one threshold are tried; no other is.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs, a largest drawdown smaller than 1/N's, and a mean excess over 1/N above zero.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess at or below zero. A drawdown no smaller than 1/N's refutes the second half of the claim even when the Sharpe ratio is higher.
