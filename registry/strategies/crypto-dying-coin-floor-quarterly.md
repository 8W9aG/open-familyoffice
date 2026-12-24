# Quarterly 1/N of the 14 Coinbase coins, less the coins 80% below their one-year high

## In brief

- **Claim:** Among 14 Coinbase coins, dropping each coin that closes more than 80% below its one-year high beats 1/N of the listed coins, with a smaller drawdown.
- **Rule:** At the start of each quarter, hold in equal shares every coin whose close is at least 20% of its 365-day high, long only, and bills when none is.
- **Result:** Sharpe +0.63 against the quarterly 1/N's +0.76 from 2016 to 2026, with a drawdown of 91% against 93%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-dying-coin-floor-quarterly`, on Coinbase Exchange's daily bars of the 14 coins. The first 365-day signal comes in October 2016, so the run is 2016-10-02 to 2026-12-18 (3,730 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

| | The strategy, net | 1/N, reset each quarter | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | +19.2% | +32.1% | +17.9% |
| Sharpe ratio | +0.63 | +0.76 | +0.62 |
| Largest drawdown | 91.2% | 92.6% | 93.6% |

**The harness's verdict is candidate, but the thesis is refuted.** The Sharpe ratio is below that of the benchmark, 1/N reset each quarter, and the mean excess over it after costs and tax is −0.030% a period. The drawdown is smaller, but only by 1.4 points. The DSR is 0.978 over one trial, above the level of 0.95. StepM doesn't reject a zero alpha. The drawdown is over the harness's cap of 50%. The book is just above 1/N reset each day (+0.63 against +0.62), which is not the benchmark.

- **Most of the gap is the warm-up, not the floor.** The benchmark holds each coin from its listing. The rule holds a coin only after 365 daily bars, as its signal needs them. In 2017 the rule held BTC, ETH and LTC, and the benchmark also held the coins listed that year. The calendar years, net, against the benchmark:

  | Year | The strategy | 1/N, reset each quarter |
  | --- | ---: | ---: |
  | 2016 (from October) | +56.5% | +9.0% |
  | 2017 | +1,049% | +5,479% |
  | 2018 | −80.2% | −85.7% |
  | 2019 | +23.8% | −0.0% |
  | 2020 | +152.0% | +153.5% |
  | 2021 | +161.6% | +162.0% |
  | 2022 | −76.9% | −72.0% |
  | 2023 | +77.2% | +79.9% |
  | 2024 | +52.6% | +51.9% |
  | 2025 | −39.0% | −35.4% |
  | 2026 | −45.6% | −39.7% |

- **When the floor bound.** From the shared cache's closes, I count 11 of 41 quarter starts at which the floor dropped at least one coin (my count, from the close before each quarter's first day, not the harness's own log). Seven of them are at the bottoms of the two bear markets: ETH, LTC and BCH from October 2018 to April 2019, and five to nine coins from July 2022 to January 2023. So most of the time the floor sold coins after their fall and near their low. That helped in 2018 and 2019, when the dropped coins kept falling or stayed flat, and it hurt from July 2022, when the dropped coins rebounded in 2023. This is the failure the thesis named.
- **The floor missed the deaths.** Of the coins that Coinbase stopped quoting in this universe, REP-USD's last bar is 2023-03-29 and EOS-USD's is 2025-12-10. The floor did not hold either out in its last quarters. EOS was dropped only in 2022, and REP never. OXT-USD, the coin that the floor dropped most (7 quarters, all of 2026), still trades. So a price floor did not find the coins that died here. It found the market's crashes.
- **After the source.** The harness splits at the source's sample end, 2021-12-28. Before it, the Sharpe ratio is +1.27 against the benchmark's +1.36. After it (1,816 periods), it is −0.15 against −0.07, with a mean excess of −0.015% a period. So the edge didn't hold after the source.
- **Time in market.** It held coins on every period. Its excess over buy and hold of the same exposure is below zero.
- **Beta.** Its beta to the benchmark is 0.92, and to BTC-USD 1.20: 1.30 in falls and 1.08 in rises.
- **Factors.** Against Fama and French's five factors and momentum, its loading on the market is 1.17 and on profitability −0.67, with an R² of 10%.
- **Costs.** It turns over 0.4% of itself a day. Costs are small against its losses.
- **Tails.** The lower tail exponent is 2.97 ± 0.22, below 4, so errors that rest on kurtosis, such as the DSR's, may not hold.
- **Against the related units.** `crypto-absolute-momentum-quarterly` (rejected, +0.41) dropped every coin with a negative year. This floor drops far fewer coins and does better, but neither beats holding every listed coin each quarter. In this universe a filter on a coin's own past price, checked quarterly, has not beaten 1/N.

## What it had to do without

- **Volume and market value.** Ammann and others model who delists with volume, size and age as well as the lagged return. The grammar has no volume input, and the registry has no market values for these coins (`wanted`: `crypto-market-values`). So the floor uses the price alone, which also falls in a market crash.
- **A small universe with few deaths.** Fourteen coins from a regulated venue, of which two stopped trading in the sample. The paper's 1,222 delisted coins were mostly small coins that a regulated venue never listed. So this test has little of the risk that the source measures.
- **Coinbase's last price, not a delisting return.** When Coinbase stops quoting a coin, the store keeps its last close. It does not record a −100% loss, so the benchmark is not charged for the deaths that the floor would avoid.

## Literature

The thesis cites only `docs/literature/crypto-survivorship-bias.md`, which is already reviewed. I read no other source (an unattended run, with no web search), so I opened no literature issue.
