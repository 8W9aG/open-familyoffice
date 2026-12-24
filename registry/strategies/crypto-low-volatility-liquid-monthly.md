# The four calmest of the 14 Coinbase coins that still trade $1 million a day, monthly

## In brief

- **Claim:** Among 14 Coinbase coins, dropping coins whose median day traded under $1 million before the low-volatility rank beats the rank on all 14.
- **Rule:** At the start of each month, hold in equal shares the four calmest (180-day volatility) of the coins with a 90-day median dollar volume of at least $1 million.
- **Result:** Sharpe +1.03 against 1/N's +0.64 and the unfloored parent's +1.21 from 2016 to 2026, with a drawdown of 91% against 94%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-low-volatility-liquid-monthly`, on Coinbase Exchange's daily bars of the 14 coins from 2016-02-02 to 2026-12-19 (3,974 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. The grammar had no input for volume, so #3749 added `volume`, with `units: quote` for the value at the close, before this test. The family was then rerun to the same end with `--family`, so each of its four records counts four trials.

| | This unit, net | The parent, `crypto-low-volatility-monthly` | BTC-USD bought and held | 1/N of the listed coins |
| --- | --- | --- | --- | --- |
| A year | +64.6% | +87.0% | +32.6% | +20.7% |
| Sharpe ratio | +1.03 | +1.21 | +0.76 | +0.64 |
| Largest drawdown | 91.1% | 91.2% | 92.2% | 93.6% |

**The verdict is candidate.** The deflated Sharpe ratio is 0.969 over 4 trials, against the level of 0.95. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over 1/N after costs and tax is +0.047% a period. Only the drawdown check fails: 91.1% against the cap of 50%. The other three members keep their verdicts in the rerun: the parent is a candidate, and `crypto-low-volatility-12m` (+0.75) and `crypto-low-volatility-12m-stop` (+0.18) are rejected.

**The thesis is refuted.** The floor changed the book, but it made the result worse, not better. The Sharpe ratio is 0.18 below the parent's, and the drawdown is the same.

- **The floor changed the book in 54 of 131 months** (a replay of both rankings from the cached bars, not the harness's own record). It dropped REP-USD in 77 months, ZRX-USD in 59, OXT-USD in 54, DASH-USD in 50, XTZ-USD in 37, EOS-USD in 34 and ETC-USD in 30. Each slot went mostly to ETH-USD, LTC-USD, BCH-USD or LINK-USD, the next calm coins that still traded. The floor never left the book in bills.
- **Why it lost.** The thin coins that the parent held were calm in the six months before, and did not die in the month after. Their slots went to larger coins that fell as much as the market. The parent's edge over the floored book is about 22 points a year, so some of the parent's return comes from thin, calm coins. That return may not be possible to earn at size. The harness charges a thin coin only the spread that its daily range shows.
- **After the source.** The idea's source is the report on XTZ-USD, with data to 2026-12-16. The run has only 3 periods after that date, too few for the check (the minimum is 36). So the after-source test, which the report asked for, can't be made yet. The whole run includes the years that gave the idea, so the result carries hindsight.
- **Warnings.** The survivorship warning applies: the 14 coins were chosen in 2019, after the run's start. A floor on volume is a step towards a universe that changes in time, but it doesn't remove the coins that Coinbase never listed. The lower tail exponent is 2.83, so the kurtosis-based errors may not hold. Costs take 7% of the Sharpe ratio before costs.

## What it had to do without

- **A floor relative to the universe.** The report proposed a share of the universe's median dollar volume. The grammar can't read a median across the coins, so the floor is a fixed $1 million. Crypto's volume grew over the run, so a fixed floor is stricter in early years than in late ones.
- **Volume on Coinbase only.** A coin's volume here is its Coinbase volume. Its volume on all venues is larger, and a coin can be thin on Coinbase and liquid elsewhere (`wanted`).
- **Bills in place of a dropped coin.** The report proposed bills. The top-four rank gives the slot to the next candidate.
- **Quoted spreads.** Each coin's spread is the harness's estimate from daily ranges.

## Literature issues opened

None. The sources, [crypto-survivorship-bias](../../docs/literature/crypto-survivorship-bias.md) and [kaya-mostowfi-low-volatility-crypto](../../docs/literature/kaya-mostowfi-low-volatility-crypto.md), have pages in `docs/literature/`, and this run read no other source.
