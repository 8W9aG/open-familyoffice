# Crypto 180-day momentum on BTC and ETH, sized by each coin's surplus over half its high

Draw `draw-1223180429`: a revise draw for `crypto-momentum-180d-correction-capped` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## What failed in `crypto-momentum-180d-correction-capped`

- **Its drawdown is 65.8%,** over the harness's cap of 50%. The fall ran from 2018-01-13 to 2020-04-21. In the first quarter of 2018 both coins were held, so the cap of half the book a coin didn't bind, and the rule lost 30%.
- **The halving in a correction has only two steps.** A coin whose 30-day return is just below zero and a coin that has lost half its price from its high both hold a quarter of the book, until the 180-day return turns negative.
- **Its excess over the benchmark fails.** Its monthly Sharpe ratio over the bills doesn't beat buy and hold's, and StepM doesn't reject a zero alpha.
- **Two volatility scales didn't fix it.** `crypto-momentum-180d-correction-capped-vol-target` cut the drawdown to 41%, but it cut the rallies more, and its Sharpe ratio fell. `crypto-momentum-180d-correction-capped-vol-spike` acted late in the falls and cut the rallies too. In these two coins volatility is as high in a rise as in a fall, so volatility can't tell them apart.

## The claim

Sizing each coin by its surplus over a floor at half its 180-day high, in place of the halving on a 30-day fall, cuts the drawdown of `crypto-momentum-180d-correction-capped` under 50%, and keeps its Sharpe ratio after costs.

## The mechanism

Grossman and Zhou (1993) solve the problem of an investor who must keep wealth above a fraction α of its running maximum. The best holding of the risky asset is in proportion to the surplus over that moving floor. As a share of wealth it is k(1 − α/u), where u is wealth over its running maximum. It is largest at a new high, falls as the drawdown grows, and is zero at the floor.

Here each coin gets that scale on its own price. Two properties answer what failed above:

- **It doesn't cut a rally.** At a new high the share is whole, whatever the volatility. This is where the two volatility scales lost their Sharpe ratio.
- **It acts in proportion to the fall.** A coin 20% under its high keeps 75% of its share, one 30% under keeps 57%, and one 50% under holds nothing. The 180-day return can still be above zero then, after a long rise such as that of 2017.

Who loses to it: holders who keep a full share through the first leg of a crash because the slow trend is still up.

**The evidence against it.**

- **The paper has no data.** It assumes one asset with a known drift, continuous trading and no costs. Its limit lowers the growth rate; it doesn't raise the Sharpe ratio. In a random walk, selling after falls and buying after rises earns nothing and pays costs. The rule gains only if a coin that has fallen from its high is more likely to keep falling, which is momentum again.
- **Falls in a bull market.** Bitcoin and Ether often fall 20% to 30% and then make new highs. The rule sells some in each fall, and buys it back higher.
- **More trades.** The scale moves with each week's price, so turnover may rise over the parent's.
- **The floor is on the coin, not on the book.** The book can lose more than half over several falls in a row, as each new entry starts from a new 180-day high. The price can also jump past the floor between two weekly rebalances.
- **Not independent.** The rule was chosen after the results of the family were read, and the falls of 2018, 2020 and 2022 were known. So the whole test is in sample for the choice.

## The sources

- Grossman and Zhou (1993), "Optimal investment strategies for controlling drawdowns", *Mathematical Finance* 3(3), 241–276, reviewed in `docs/literature/grossman-zhou-drawdowns.md`. It was published in July 1993. It has no data, so it has no sample end.
- Baur and Dimpfl (2018), for the absence of a leverage effect in Bitcoin and Ether (`docs/literature/asymmetric-volatility-cryptocurrencies.md`).
- Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction-capped` and its two volatility revisions, read before this rule was chosen.

## What the dependency graph says

No research report exists yet for BTC-USD or ETH-USD in `docs/tickers/`. The rule uses no edge of the dependency graph.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. This is unchanged.
- **Surplus:** the share is multiplied by (1 − α·H/P) / (1 − α), where P is the coin's close, H its highest close of the last 180 daily bars, and α = 0.5. It is 1 at a new high and 0 at half the high or lower. This replaces the halving on a 30-day fall.
- The rest is in three-month bills.

The floor α = 0.5 is one less the harness's cap on drawdown, 50%. The window of the high is the lookback of the slow signal, so it adds no parameter. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as the parent's.

## The result expected, and what refutes it

Expected: a drawdown under 50%, and a Sharpe ratio after costs not below that of `crypto-momentum-180d-correction-capped` on the same data.

Refuted if the drawdown is 50% or more, or if the Sharpe ratio after costs is below the parent's on the same data. The deflated Sharpe ratio will count 16 trials, and the parent passes its level by 0.001, so a label of rejected is possible even if the thesis holds.
