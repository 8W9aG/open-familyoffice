# The four calmest of the 14 Coinbase coins that still trade $1 million a day, monthly

## The claim

`crypto-low-volatility-monthly` holds the four calmest of 14 Coinbase coins each month. A coin that is dying gets calm before its end: its price stops moving because few people trade it. Such a coin can then enter the book. A liquidity floor removes it first. So the four calmest coins among those whose median day over the last 90 days traded at least $1 million on Coinbase earn more for their risk than the four calmest of all 14 coins.

## The mechanism

- **Dying coins look calm.** Ammann, Burdorf, Liebi and Stöckl find that about a third of the coins traded from 2014 to 2021 were delisted, most at a total loss ([crypto-survivorship-bias](../../docs/literature/crypto-survivorship-bias.md)). Before a coin dies, its volume falls for years. XTZ-USD is an example in this universe: its median day traded about $6.3 million on Coinbase in 2020, and about $227,000 in the year to 2026-12-16 (`docs/tickers/XTZ-USD.md`). A coin with little trade has fewer large days, so a volatility rank can mistake a slow death for calm.
- **Who loses to it.** The holder of a dying coin. A low-volatility book that buys a coin because it stopped moving is such a holder. The floor moves that slot to the next calm coin that the market still trades.
- **Costs.** A thin coin has wider spreads. The harness estimates each coin's spread from its daily range, so a thin coin's cost is in the test only as far as its range shows it.

## The sources

- **The idea:** the research report on XTZ-USD, `docs/tickers/XTZ-USD.md`, with `data_through: 2026-12-16`. It proposed this floor as a new member of the family of `crypto-low-volatility-monthly`. The report read XTZ-USD's whole history to that date, so this idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-16`, and the trial counts in the family.
- **Dead coins:** Ammann, Burdorf, Liebi and Stöckl (2022), working paper of 28 November 2022, with data to 28 December 2021 ([crypto-survivorship-bias](../../docs/literature/crypto-survivorship-bias.md)). It measures the loss at delisting. It tests no liquidity floor.
- **The parent's source:** Kaya and Mostowfi (2022), low-volatility portfolios of highly liquid coins ([kaya-mostowfi-low-volatility-crypto](../../docs/literature/kaya-mostowfi-low-volatility-crypto.md)). Its universe is liquid coins only. The parent's universe is liquid in 2019, not at each month. The floor makes the universe liquid at each month, which is closer to the paper.

## What the dependency graph says

The latest build has no usable edge into or out of XTZ-USD (`docs/tickers/XTZ-USD.md`, section 4). The rule reads only each coin's own price and volume, and uses no edge.

## The exact rule

- **Universe:** the 14 coins of the `crypto-coinbase` basket, as in the parent: ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XTZ and ZRX.
- **Liquidity:** a coin's dollar volume on a day is its Coinbase close times its Coinbase volume in coins. Its liquidity is the median of its dollar volume over its last 90 daily bars.
- **Floor:** a coin is a candidate at a month's start only when its liquidity is at least $1,000,000. The report proposed a share of the universe's median. The grammar can't read a median across the coins, so the floor is a fixed amount. $1 million is a round number, chosen before the test: XTZ-USD is below it in 2026 and far above it in 2020. One floor and one window are tried.
- **Book:** at the start of each month, hold in equal shares the four candidates with the lowest standard deviation of daily changes over the last 180 daily bars, long only. Until more than four coins are candidates, hold every candidate. When none is, hold bills. These are the parent's window and count, not changed.
- **Not bills in place.** The report proposed bills in place of a dropped coin. The parent picks four of the candidates, so a dropped coin's slot goes to the next calm candidate. Bills come only when fewer than four coins pass.
- **Costs and benchmark:** Coinbase Advanced's fees and the harness's spread estimate. The benchmark is 1/N of the 14 coins, as listed, the parent's benchmark.
- **Family:** `crypto-low-volatility-monthly`. This is its fourth trial.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above the parent's over the whole run, and a smaller drawdown, from fewer months in coins that later fell to near zero.
- **Refuted:** the Sharpe ratio is at or below the parent's, or the floor changes no holding: the parent's four calmest are always above $1 million a day. The report's own test is the span after 2026-12-16, which the run doesn't have yet. So the run can't show that after-source test now, and the verdict rests on the whole run, which includes the years that gave the idea.
