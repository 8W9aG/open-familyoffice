# Crypto 90-day time-series momentum on BTC and ETH, half the book a coin

Draw `draw-1204031326`: a revise draw for `crypto-momentum-90d` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, with `crypto-momentum-90d`, `crypto-momentum-180d` and `bitcoin-momentum-180d`, which stay published unchanged. This thesis was written before any test.

## What failed in `crypto-momentum-90d`

It holds BTC-USD and ETH-USD each week where the coin's 90-day return is above zero, in equal shares, and bills otherwise. On Coinbase's prices it is rejected: Sharpe +0.72 against 1/N's, a DSR of 0.80 over its family's trials, and the `trading speed` check failed. Its write-up found that costs took 67% of its Sharpe ratio before costs.

A part of that cost comes from the sizing, not the signal. With `weights: equal`, the book is always fully in the coins that qualify. When one coin's 90-day return turns negative, the rule sells that coin's 50% and also buys 50% more of the other coin, which didn't change its signal. When the coin qualifies again, the rule undoes both trades. So each flip of one coin trades the whole book, not half of it, and for some weeks the book holds 100% of one coin, the most volatile state.

`crypto-momentum-180d` cut the flips with a longer lookback. This trial keeps the 90-day lookback and cuts the trade on each flip.

## The claim

Give each coin a fixed slot of half the book. A coin with a positive 90-day return fills its slot, and a coin with a negative one leaves its slot in bills. Then each flip trades half the book, not all of it, and the book never holds more than 50% in one coin. So the costs fall, and the Sharpe ratio after costs rises above `crypto-momentum-90d`'s.

## The mechanism

The signal is the same as in `crypto-momentum-90d`: crypto returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). The change is in sizing. A fixed slot per asset is the usual form of time-series momentum (Moskowitz, Ooi and Pedersen 2012 size each asset on its own signal, not on the others'). A coin's position then depends only on its own trend, so a flip of ETH doesn't move the BTC position. Who loses: as before, the holders through long crypto bear markets. The capped rule also gives up some return in weeks when only one coin trends up, since half the book then sits in bills.

## The sources

- Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency*, *The Review of Financial Studies* 34(6), 2689–2727, as `crypto-momentum-90d` cites it. #1158 holds its review. Its sample end is not stated in the parts read, so the spec gives only the year it was published.
- Moskowitz, Ooi and Pedersen (2012), *Time series momentum*, *Journal of Financial Economics* 104(2), 228–250, for sizing each asset on its own signal.
- Carver (2015), *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`, for the limit that costs take less than a third of the Sharpe ratio.
- `crypto-momentum-90d`'s run and write-up.

## The exact rule

`crypto-momentum-90d`'s rule with one field added to `sizing`: `cap: 0.5`.

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange.
- Horizon: weekly, at the start of each ISO week.
- Parameters: `lookback: 90`, `zero: 0`.
- Condition: `return(price, lookback) > zero`.
- Sizing: `weights: equal`, `side: long`, `cap: 0.5`. Both coins qualify: 50% each. One coin qualifies: 50% in it and 50% in bills. None: 100% bills.
- Benchmark: 1/N of BTC-USD and ETH-USD, bought and held.
- `family: crypto-momentum`.

## The result expected, and what refutes it

Expected: turnover under `crypto-momentum-90d`'s 2.5% a period, lower costs, lower volatility, a shallower drawdown, and a Sharpe ratio after costs above `crypto-momentum-90d`'s +0.72.

Refuted if the Sharpe ratio after costs is not above +0.72, or if turnover doesn't fall. The DSR now counts five trials in the family, so a pass of the DSR is a high bar. Beating 1/N on return is not expected: the rule holds bills about a third of the time while two survivor coins compounded.
