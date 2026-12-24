# Quarterly 12-month absolute momentum across the 14 coins Coinbase listed by 2019

## In brief

- **Claim:** Among 14 Coinbase coins, holding only the coins with a positive 365-day return beats 1/N of the listed coins over the next quarter, with a smaller drawdown.
- **Rule:** At the start of each quarter, hold in equal shares every coin whose 365-day return is above zero, long only, and bills when none is.
- **Result:** Sharpe +0.41 against the quarterly 1/N's +0.75 from 2016 to 2026, with a drawdown of 95% against 93%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-absolute-momentum-quarterly`, on Coinbase Exchange's daily bars of the 14 coins. The first 365-day signal comes in October 2016, so the run is 2016-10-02 to 2026-12-16 (3,728 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +1.1% | +31.5% | +17.2% |
| Sharpe ratio | +0.41 | +0.75 | +0.61 |
| Largest drawdown | 95% | 93% | 94% |

**The verdict is rejected, and the thesis is refuted on both halves.** The Sharpe ratio is below 1/N's, the mean excess over the benchmark after costs and tax is −0.072% a period, and the drawdown is larger, not smaller. The DSR is 0.905 over one trial, against the level of 0.95. StepM doesn't reject a zero alpha. The drawdown is over the harness's cap of 50%.

- **Where it lost.** The book's value peaked on 2017-12-18 and never came back: the largest drawdown runs from that day to the last bar. The calendar years, net:

  | Year | Return |
  | --- | ---: |
  | 2017 | +1,049% |
  | 2018 | −81% |
  | 2019 | −46% |
  | 2020 | +101% |
  | 2021 | +161% |
  | 2022 | −73% |
  | 2023 | +21% |
  | 2024 | +39% |
  | 2025 | −42% |
  | 2026 | −56% |

- **The filter was late, both ways.** The book held all of 2018's crash, because a coin's 365-day return stayed above zero for months after the peak of December 2017. It went to bills only from 2019-01-01. It came back on 2019-07-02, after the spring's rise, and then held the second half's fall, so 2019 lost 46%. It held the first half of 2022 again, and went to bills from 2022-07-02 to 2023-07-02, so it missed most of 2023's recovery. A 12-month look-back checked once a quarter acts too late in a market whose cycles turn within a year. This is the whipsaw that the thesis named as the way it would fail.
- **The slow deaths.** The filter did not save the book from the coins that fell in steps after 2024. In 2025 and 2026 the book lost more than 1/N. A coin that falls for a year leaves the book, but coins that rally for a quarter re-enter, and the rule buys them after the rally.
- **After the source.** The source's sample ends in 2009, so every period is after it. The Sharpe ratio there is +0.44 against the benchmark's +0.78, and the mean excess is −0.077% a period. So the edge didn't hold after the source.
- **Time in market.** It held coins on 85% of the periods. Its excess over buy and hold of the same exposure is below zero, and a random timing with the same exposure beats it 87% of the time (null percentile 0.13).
- **Beta.** Its beta to the benchmark is 0.82, and to BTC-USD 1.05: 1.23 in falls and 0.86 in rises. That is the shape of a late trend rule, not of a protective one.
- **Factors.** Against Fama and French's five factors and momentum, its loading on the market is 1.08 and on stock momentum +0.16, with an R² of 8%.
- **Costs.** It turns over 0.7% of itself a day. Costs are small against its losses.
- **Tails.** The lower tail exponent is 3.08 ± 0.23, below 4, so errors that rest on kurtosis, such as the DSR's, may not hold.
- **Against the related units.** `crypto-frog-in-the-pan-quarterly`, which used the same 12-month sign as a gate and then ranked by continuity, was also rejected (+0.48). So in this universe a positive past year, checked quarterly, adds nothing over holding every listed coin.

## What it had to do without

- **A wider universe.** Fourteen coins, fixed by what Coinbase listed by 2019. A universe chosen each year by market value would hold more coins that died, which is where the filter should help most. `wanted` lists such data.
- **The paper's own form.** The paper scales each asset to a fixed volatility, can short, and rebalances monthly. The draw's quarterly horizon and the lack of a regulated short in most coins rule out the last two. `time-series-momentum-crypto` tests the monthly form on BTC-USD and ETH-USD.

## Literature

The thesis cites only `docs/literature/time-series-momentum.md`, which already reviews the source. So no literature issue was opened. This unattended run searched no new sources.
