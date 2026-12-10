# BTC and ETH except in a flight to quality

Draw `draw-1210122514`: a revise draw (`strategies`, `crypto`, `monthly`) of `crypto-junk-rally`. This thesis is committed before any test. It is a new trial in the family `crypto-junk-rally`, and that unit's result stays published.

## The claim

Hold `BTC-USD` and `ETH-USD` in equal shares in every month except in a flight to quality, and hold three-month Treasury bills in a flight to quality. A month is in a flight to quality when the sum of the last three monthly returns of AQR's US Quality Minus Junk factor (`aqr-data-library` `qmj.USA`), as known then, is more than one standard deviation above its mean over the 60 three-month sums before it. The claim is that this rule beats `1/N` buy-and-hold of the two coins after costs and tax on the Sharpe ratio, with a smaller maximum drawdown.

## What failed in `crypto-junk-rally`

`crypto-junk-rally` held the coins only when the three-month QMJ sum was below zero. Its Sharpe ratio was +0.76 against +0.98 for `1/N`, so its thesis did not hold. The sign of its gate was right: the coins earned +9.3% a month when the gate was open and +5.6% a month when it was shut. But the gate was shut in 57% of months, so the rule missed most of 2016 and 2019, when QMJ was only a little above zero and the coins rose. Its gain came from 2018 and 2022, two bear markets in which quality beat junk by a large amount.

This revision makes one change to address that. The coins are the default, and the rule leaves them only when quality beats junk by an unusual amount, not by any amount. A sum a little above zero, as in most months of 2016 and 2019, no longer shuts the gate.

This revision is chosen after `crypto-junk-rally`'s result was seen, and that result is what suggests it. So it carries hindsight. That is why it is a trial in the same family, and the deflated Sharpe ratio counts both trials.

## The mechanism

Asness, Frazzini and Pedersen find that QMJ has a negative market beta and earns its highest returns in a crisis, when investors sell junk and buy quality. Crypto has no earnings, high volatility and a retail holder base, so it is a junk asset in the widest sense. In an unusual flight to quality, the same investors who sell junk stocks sell crypto too. In other months, QMJ's sign is mostly noise to crypto, and crypto's own drift dominates.

The losers are buyers who hold crypto into a flight to quality. The rule gains when it holds bills in those months and crypto falls.

## The sources

- Asness, C. S., Frazzini, A. and Pedersen, L. H. (2019). Quality minus junk. *Review of Accounting Studies* 24(1), 34–112 (`docs/literature/quality-minus-junk.md`). Its sample ends in December 2016, and it was published online on 5 November 2018. It tests no crypto rule, so the spec gets no `source`, and the backtest is not split at its date.
- Liu, Tsyvinski and Wu (2022), "Common risk factors in cryptocurrency" (`docs/literature/crypto-risk-factors.md`), for crypto as its own asset class, with returns that the stock factors do not explain. That is the case against this thesis.
- `crypto-junk-rally`'s write-up, for the failure that this revision addresses.

## What the dependency graph says

The graph of 2026-12-08 (`registry/graphs/all.json`) has `BTC-USD` and `ETH-USD` as members, but not the QMJ series. So no edge in the graph links QMJ to either coin, and this thesis uses no edge. No ticker report exists for `BTC-USD` or `ETH-USD` in `docs/tickers/`.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`.
- Dataset: `aqr-data-library` / `qmj.USA`, read at each bar as its last values visible then, through the dataset's back-fill delay. The window and the history count QMJ's own monthly values.
- Horizon: `monthly`.
- Parameters: `window: 3` (as in `crypto-junk-rally`), `history: 60` (five years of monthly values), `flight: 1` (one standard deviation).
- When: `zscore(sum(qmj.USA, window), history) <= flight`.
- Score: `price`, so every coin with a price is held when the gate is open.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- The three parameters are fixed before the test, with no sweep.

## The result expected, and what refutes it

- **Expected:** the gate is open in about 80% to 90% of months. A Sharpe ratio above `1/N` buy-and-hold of the two coins, and a smaller maximum drawdown, because the gate shuts in the sharpest flights to quality, such as 2022.
- **Refuted:** a Sharpe ratio at or below `1/N` after costs and tax, or a verdict of `rejected`. If the gate shuts only in one episode, that is one episode, not a rule, and the write-up reports it.
